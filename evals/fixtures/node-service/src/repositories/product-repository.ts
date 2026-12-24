/**
 * Product catalogue persistence: the account products on sale, their minimum balance and
 * the monthly fee charged below it.
 */
import type { Db } from '../shared/db.js';
import type { Currency } from '../shared/money.js';

/** An account product. Synthetic sample row: SAV-REGULAR, minimum 10000.00 INR, fee 1.5 %. */
export interface Product {
  readonly code: string;
  readonly name: string;
  readonly currency: Currency;
  readonly minimumBalance: number;
  readonly monthlyFeePercent: number;
}

interface ProductRow {
  readonly code: string;
  readonly name: string;
  readonly currency: Currency;
  readonly minimum_balance: string;
  readonly monthly_fee_percent: string;
}

/** Reads the product catalogue through the shared Db. */
export class ProductRepository {
  constructor(private readonly db: Db) {}

  /** Returns every product on sale; the catalogue has fewer than 20 rows. */
  async listProducts(): Promise<Product[]> {
    const rows = await this.db.query<ProductRow>(
      'SELECT code, name, currency, minimum_balance, monthly_fee_percent FROM products WHERE on_sale ORDER BY code LIMIT 20',
      [],
    );
    return rows.map((row) => ({
      code: row.code,
      name: row.name,
      currency: row.currency,
      minimumBalance: Number(row.minimum_balance),
      monthlyFeePercent: Number(row.monthly_fee_percent),
    }));
  }
}
