/**
 * Loan application persistence. Requested amounts are stored as numeric and returned as
 * decimal strings.
 */
import type { Db } from '../shared/db.js';
import type { Currency } from '../shared/money.js';

/** Where an application is in its life cycle. */
export type LoanStatus = 'RECEIVED' | 'REVIEWED' | 'APPROVED' | 'DECLINED';

/** A loan application as stored. */
export interface LoanApplication {
  readonly id: string;
  readonly customerRef: string;
  readonly amount: string;
  readonly currency: Currency;
  readonly tenureMonths: number;
  readonly status: LoanStatus;
}

/** The fields a customer supplies when applying. */
export type NewLoanApplication = Omit<LoanApplication, 'id' | 'status'>;

const COLUMNS = `id, customer_ref AS "customerRef", amount::text AS amount, currency,
  tenure_months AS "tenureMonths", status`;

/** Reads and writes loan applications through the shared Db. */
export class LoanRepository {
  constructor(private readonly db: Db) {}

  /** Inserts a new application with status RECEIVED and returns it. */
  async save(application: NewLoanApplication): Promise<LoanApplication> {
    const rows = await this.db.query<LoanApplication>(
      `INSERT INTO loan_applications (customer_ref, amount, currency, tenure_months, status)
       VALUES ($1, $2, $3, $4, 'RECEIVED') RETURNING ${COLUMNS}`,
      [application.customerRef, application.amount, application.currency, application.tenureMonths],
    );
    const saved = rows[0];
    if (saved === undefined) {
      throw new Error('insert returned no row');
    }
    return saved;
  }

  /** Returns up to `limit` applications still in RECEIVED, oldest first. */
  async findPending(limit: number): Promise<LoanApplication[]> {
    return this.db.query<LoanApplication>(
      `SELECT ${COLUMNS} FROM loan_applications WHERE status = 'RECEIVED' ORDER BY created_at LIMIT $1`,
      [limit],
    );
  }

  /** Moves one application to REVIEWED. */
  async markReviewed(id: string): Promise<void> {
    await this.db.query("UPDATE loan_applications SET status = 'REVIEWED' WHERE id = $1", [id]);
  }
}
