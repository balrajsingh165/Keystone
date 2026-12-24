/**
 * Typed errors shared by routes and services. The single error handler in app.ts maps each
 * one to an HTTP status, so no route builds error responses for these cases itself.
 */

/** Raised when external input fails its schema; mapped to HTTP 400. */
export class ValidationError extends Error {
  constructor(readonly issues: readonly string[]) {
    super('invalid input');
    this.name = 'ValidationError';
  }
}

/** Raised when a requested resource does not exist; mapped to HTTP 404 with its code. */
export class NotFoundError extends Error {
  constructor(readonly code: string) {
    super(code);
    this.name = 'NotFoundError';
  }
}
