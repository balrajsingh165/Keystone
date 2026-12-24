/**
 * Shared outbound HTTP client. It exists so every call to another system has a timeout,
 * a bounded number of retries and a typed error. It is the only module allowed to call fetch.
 */
import { setTimeout as delay } from 'node:timers/promises';

/** Raised when an upstream call fails after the allowed attempts or returns a client error. */
export class UpstreamError extends Error {
  constructor(
    message: string,
    readonly status: number | undefined,
  ) {
    super(message);
    this.name = 'UpstreamError';
  }
}

/** Timeout and retry limits for one upstream dependency. */
export interface HttpClientOptions {
  readonly timeoutMs: number;
  readonly maxAttempts: number;
  readonly backoffMs: number;
}

/** Wrapper over fetch that applies HttpClientOptions to every request. */
export class HttpClient {
  constructor(private readonly options: HttpClientOptions) {
    if (options.timeoutMs <= 0 || options.maxAttempts < 1 || options.maxAttempts > 5) {
      throw new RangeError('timeoutMs must be positive and maxAttempts between 1 and 5');
    }
  }

  /** Sends a JSON POST and returns the parsed JSON reply; 5xx replies are retried. */
  async postJson(url: string, body: unknown): Promise<unknown> {
    return this.send(url, 'POST', JSON.stringify(body));
  }

  /** Sends a GET and returns the parsed JSON reply; 5xx replies are retried. */
  async getJson(url: string): Promise<unknown> {
    return this.send(url, 'GET', undefined);
  }

  private async send(url: string, method: string, body: string | undefined): Promise<unknown> {
    let lastError: unknown;
    for (let attempt = 1; attempt <= this.options.maxAttempts; attempt += 1) {
      try {
        const response = await fetch(url, {
          method,
          headers: { 'content-type': 'application/json' },
          signal: AbortSignal.timeout(this.options.timeoutMs),
          ...(body === undefined ? {} : { body }),
        });
        if (response.ok) {
          return (await response.json()) as unknown;
        }
        if (response.status < 500) {
          throw new UpstreamError(`upstream returned ${response.status}`, response.status);
        }
        lastError = new UpstreamError(`upstream returned ${response.status}`, response.status);
      } catch (error) {
        if (error instanceof UpstreamError) {
          throw error;
        }
        lastError = error;
      }
      if (attempt < this.options.maxAttempts) {
        await delay(this.options.backoffMs);
      }
    }
    throw new UpstreamError(`upstream failed after ${this.options.maxAttempts} attempts: ${String(lastError)}`, undefined);
  }
}
