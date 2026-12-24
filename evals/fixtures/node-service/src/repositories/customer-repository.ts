/**
 * Customer persistence: profiles, postal address, contact preferences and the accounts a
 * customer holds. Customers are keyed by customerRef, never by a government identifier.
 */
import type { Db } from '../shared/db.js';
import type { Currency } from '../shared/money.js';

/** A customer profile. `mobile` must never be logged; fixture data holds "MOBILE-REDACTED". */
export interface Customer {
  readonly ref: string;
  readonly name: string;
  readonly segment: 'RETAIL' | 'PRIVATE' | 'NRI';
  readonly mobile: string;
  readonly addressLine1: string;
  readonly addressLine2: string;
  readonly city: string;
  readonly pinCode: string;
}

/** An account held by a customer; balance is a decimal string in the account currency. */
export interface Account {
  readonly id: string;
  readonly customerRef: string;
  readonly productCode: string;
  readonly balance: string;
  readonly currency: Currency;
}

/** Alert and statement delivery choices a customer can change. */
export interface ContactPreferences {
  readonly smsAlerts: boolean;
  readonly emailStatements: boolean;
}

const CUSTOMER_COLUMNS = `customer_ref AS "ref", full_name AS "name", segment, mobile,
  address_line1 AS "addressLine1", address_line2 AS "addressLine2", city, pin_code AS "pinCode"`;

/** Reads and writes customers with bound parameters through the shared Db. */
export class CustomerRepository {
  constructor(private readonly db: Db) {}

  /** Returns the customer with the given reference, or undefined. */
  async findByRef(ref: string): Promise<Customer | undefined> {
    const rows = await this.db.query<Customer>(`SELECT ${CUSTOMER_COLUMNS} FROM customers WHERE customer_ref = $1`, [ref]);
    return rows[0];
  }

  /** Returns the customer's accounts, at most 50, oldest first. */
  async findAccounts(ref: string): Promise<Account[]> {
    return this.db.query<Account>(
      `SELECT id, customer_ref AS "customerRef", product_code AS "productCode", balance::text AS balance, currency
         FROM accounts WHERE customer_ref = $1 ORDER BY opened_at LIMIT 50`,
      [ref],
    );
  }

  /** Stores the customer's alert and statement preferences. */
  async updateContactPreferences(ref: string, preferences: ContactPreferences): Promise<void> {
    await this.db.query(
      'UPDATE customers SET sms_alerts = $2, email_statements = $3, updated_at = now() WHERE customer_ref = $1',
      [ref, preferences.smsAlerts, preferences.emailStatements],
    );
  }
}
