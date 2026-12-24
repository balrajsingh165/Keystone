// Demonstrates: NODE-003, NODE-004, CORE-023
// File: src/kyc/kyc.client.ts
/** @file Client for the KYC system; every call goes through the shared HTTP client with a timeout. */
import { config } from "@/config";
import { createHttpClient, type HttpClient, OutboundCallError } from "@/shared/http";
import { logger } from "@/shared/logger";
import { z } from "@/shared/schema";

const kycStatusSchema = z.object({
  customerRef: z.string(),
  status: z.enum(["VERIFIED", "PENDING", "REJECTED"]),
});

/** The KYC system's answer, validated before anything else uses it. */
export type KycStatus = z.infer<typeof kycStatusSchema>;

/** Raised when the KYC system cannot answer in time, so callers get a typed 503. */
export class KycUnavailableError extends Error {
  /** Keeps the outbound failure as the cause, so the trace shows where the call broke. */
  constructor(customerRef: string, options: { cause: unknown }) {
    super(`KYC check unavailable for customerRef=${customerRef}`, options);
    this.name = "KycUnavailableError";
  }
}

/** Asks the KYC system for a customer's status before a high-value change is allowed. */
export class KycClient {
  /** Receives the shared HTTP client, so nothing here calls fetch or axios directly. */
  constructor(private readonly http: HttpClient) {}

  /** Awaits the call, so no promise floats, and turns every outbound failure into a typed error. */
  async fetchStatus(customerRef: string, signal?: AbortSignal): Promise<KycStatus> {
    if (customerRef.trim() === "") {
      throw new TypeError("customerRef must not be empty");
    }
    try {
      const body = await this.http.get(`/v1/kyc/${encodeURIComponent(customerRef)}`, { signal });
      return kycStatusSchema.parse(body);
    } catch (error) {
      if (error instanceof OutboundCallError) {
        logger.warn("kyc call failed", { customerRef, status: error.status, attempts: error.attempts });
        throw new KycUnavailableError(customerRef, { cause: error });
      }
      throw error;
    }
  }

  /** Releases pooled connections on shutdown; returns the promise so the caller can await it. */
  close(): Promise<void> {
    return this.http.close();
  }
}

/** Builds the client from validated config: a timeout on every call and a fixed retry limit. */
export function createKycClient(): KycClient {
  return new KycClient(
    createHttpClient({
      baseUrl: config.kyc.baseUrl,
      timeoutMs: config.kyc.timeoutMs,
      maxRetries: config.kyc.maxRetries,
    }),
  );
}
