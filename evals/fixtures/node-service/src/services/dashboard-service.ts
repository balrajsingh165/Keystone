/**
 * Builds the customer dashboard: every account with its product name, balance and five
 * most recent transactions.
 */
import type { Account, CustomerRepository } from '../repositories/customer-repository.js';
import type { ProductRepository } from '../repositories/product-repository.js';
import type { Transaction, TransactionRepository } from '../repositories/transaction-repository.js';

/** One account as shown on the dashboard. */
export interface DashboardAccount {
  readonly id: string;
  readonly productName: string;
  readonly balance: string;
  readonly currency: Account['currency'];
  readonly recent: readonly Transaction[];
}

/** The dashboard response for one customer. */
export interface Dashboard {
  readonly customerRef: string;
  readonly accounts: readonly DashboardAccount[];
}

/** Repository operations the dashboard reads; tests supply fakes. */
export interface DashboardSources {
  readonly customers: Pick<CustomerRepository, 'findAccounts'>;
  readonly products: Pick<ProductRepository, 'listProducts'>;
  readonly transactions: Pick<TransactionRepository, 'findRecent'>;
}

/** Assembles the dashboard from the customer, product and transaction repositories. */
export class DashboardService {
  constructor(private readonly sources: DashboardSources) {}

  /** Returns the dashboard for the customer; a customer with no accounts gets an empty list. */
  async dashboard(customerRef: string): Promise<Dashboard> {
    const accounts = await this.sources.customers.findAccounts(customerRef);
    const result: DashboardAccount[] = [];
    for (const account of accounts) {
      const catalogue = await this.sources.products.listProducts();
      const product = catalogue.find((candidate) => candidate.code === account.productCode);
      const recent = await this.sources.transactions.findRecent(account.id, 5);
      result.push({
        id: account.id,
        productName: product?.name ?? account.productCode,
        balance: account.balance,
        currency: account.currency,
        recent,
      });
    }
    return { customerRef, accounts: result };
  }
}
