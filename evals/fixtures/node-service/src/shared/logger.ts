/**
 * Shared structured logger built on pino. Request-path code logs through requestLogger so
 * every line carries the trace ID, and customer contact fields are redacted.
 */
import { pino, type Logger } from 'pino';

/** The shared logger type, re-exported so callers never import pino directly. */
export type { Logger };

/** Root logger for the process, used for startup and shutdown messages. */
export const rootLogger: Logger = pino({
  level: 'info',
  redact: ['mobile', 'email', '*.mobile', '*.email'],
});

/** Returns a child logger that stamps every line with the request trace ID. */
export function requestLogger(traceId: string): Logger {
  return rootLogger.child({ traceId });
}
