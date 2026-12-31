// Demonstrates: NODE-005, CORE-010, CORE-029
// File: src/payments/payment.repository.ts
/** @file Payment reads for statements: bound parameters only, and never more than one page. */
import type { Database } from "@/shared/db";
import { Money } from "@/shared/money";

/** The most rows one statement page may return, so no read loads an unbounded result. */
export const MAX_PAGE_SIZE = 100;

/** One statement line; the amount is a Money value with its currency, never a number. */
export type StatementLine = Readonly<{ paymentRef: string; amount: Money; createdAt: Date }>;

/** Where a page ended; the reference breaks ties between payments created at the same instant. */
export type StatementCursor = Readonly<{ createdAt: Date; paymentRef: string }>;

/** Asks for up to pageSize payments older than before; pass nextBefore back for the next page. */
export type StatementPageRequest = Readonly<{ customerRef: string; before: StatementCursor; pageSize: number }>;

/** One page of lines plus the cursor for the next page, or null when this was the last one. */
export type StatementPage = Readonly<{ lines: readonly StatementLine[]; nextBefore: StatementCursor | null }>;

/** Raised before any query runs when a page request is out of range. */
export class InvalidPageRequestError extends Error {
  /** Names the rule that was broken, never the values the caller sent. */
  constructor(rule: string) {
    super(`Invalid statement page request: ${rule}`);
    this.name = "InvalidPageRequestError";
  }
}

/** Owns every payment query, so callers never write SQL. */
export class PaymentRepository {
  /** Receives the shared database handle, which sets the statement timeout for every query. */
  constructor(private readonly database: Database) {}

  /** Returns one page newest first, keyset-paged on createdAt then paymentRef, so no row is skipped. */
  async statementPage(request: StatementPageRequest): Promise<StatementPage> {
    assertValidRequest(request);
    const { createdAt, paymentRef } = request.before;
    const rows = await this.database
      .selectFrom("payments")
      .select(["payment_ref", "amount_minor", "currency", "created_at"])
      .where("customer_ref", "=", request.customerRef)
      .where((eb) => eb.or([
        eb("created_at", "<", createdAt),
        eb.and([eb("created_at", "=", createdAt), eb("payment_ref", "<", paymentRef)]),
      ]))
      .orderBy("created_at", "desc")
      .orderBy("payment_ref", "desc")
      .limit(request.pageSize)
      .execute();
    const lines = rows.map((row) => ({
      paymentRef: row.payment_ref,
      amount: Money.fromMinorUnits(row.amount_minor, row.currency),
      createdAt: row.created_at,
    }));
    const last = lines.at(-1);
    const isFullPage = lines.length === request.pageSize;
    const next = last === undefined ? null : { createdAt: last.createdAt, paymentRef: last.paymentRef };
    return { lines, nextBefore: isFullPage ? next : null };
  }
}

/** Fails fast on a request the query must never see. */
function assertValidRequest(request: StatementPageRequest): void {
  if (request.customerRef.trim() === "") {
    throw new InvalidPageRequestError("customerRef is required");
  }
  if (!Number.isInteger(request.pageSize) || request.pageSize < 1 || request.pageSize > MAX_PAGE_SIZE) {
    throw new InvalidPageRequestError(`pageSize must be an integer from 1 to ${MAX_PAGE_SIZE}`);
  }
}
