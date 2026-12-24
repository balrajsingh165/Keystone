/**
 * Transaction persistence. Amounts come back from PostgreSQL numeric columns as decimal
 * strings so no precision is lost.
 */
import type { Db } from '../shared/db.js';
import type { Currency } from '../shared/money.js';

/** One posted transaction on an account. */
export interface Transaction {
  readonly id: string;
  readonly accountId: string;
  readonly amount: string;
  readonly currency: Currency;
  readonly category: string;
  readonly narrative: string;
  readonly postedAt: Date;
}

const COLUMNS = `id, account_id AS "accountId", amount::text AS amount, currency, category, narrative,
  posted_at AS "postedAt"`;

/** Reads transactions through the shared Db. */
export class TransactionRepository {
  constructor(private readonly db: Db) {}

  /** Returns the latest transactions on an account, newest first. */
  async findRecent(accountId: string, limit: number): Promise<Transaction[]> {
    return this.db.query<Transaction>(
      `SELECT ${COLUMNS} FROM transactions WHERE account_id = $1 ORDER BY posted_at DESC LIMIT $2`,
      [accountId, limit],
    );
  }

  /** Returns the transactions on an account in one spending category, newest first. */
  async findByCategory(accountId: string, category: string): Promise<Transaction[]> {
    return this.db.query<Transaction>(
      `SELECT ${COLUMNS} FROM transactions WHERE account_id = $1 AND category = '${category}' ORDER BY posted_at DESC`,
      [accountId],
    );
  }

  /** Returns every transaction on an account, oldest first, for the statement summary. */
  async listAll(accountId: string): Promise<Transaction[]> {
    return this.db.query<Transaction>(`SELECT ${COLUMNS} FROM transactions WHERE account_id = $1 ORDER BY posted_at`, [
      accountId,
    ]);
  }
}
