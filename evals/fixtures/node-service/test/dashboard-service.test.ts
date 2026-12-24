import { describe, expect, it } from 'vitest';
import type { Account } from '../src/repositories/customer-repository.js';
import type { Product } from '../src/repositories/product-repository.js';
import type { Transaction } from '../src/repositories/transaction-repository.js';
import { DashboardService } from '../src/services/dashboard-service.js';

const accounts: Account[] = [
  { id: 'ACC-0001', customerRef: 'CUST-0001', productCode: 'SAV-REGULAR', balance: '25000.00', currency: 'INR' },
  { id: 'ACC-0002', customerRef: 'CUST-0001', productCode: 'SAV-PLUS', balance: '1200.50', currency: 'INR' },
];

const products: Product[] = [
  { code: 'SAV-REGULAR', name: 'Regular Savings', currency: 'INR', minimumBalance: 10000, monthlyFeePercent: 1.5 },
];

const transaction: Transaction = {
  id: 'TXN-0001',
  accountId: 'ACC-0001',
  amount: '-450.00',
  currency: 'INR',
  category: 'GROCERIES',
  narrative: 'Sample merchant',
  postedAt: new Date('2026-01-10T10:00:00Z'),
};

function service(customerAccounts: Account[]): DashboardService {
  return new DashboardService({
    customers: { findAccounts: async () => customerAccounts },
    products: { listProducts: async () => products },
    transactions: { findRecent: async (accountId) => (accountId === 'ACC-0001' ? [transaction] : []) },
  });
}

describe('DashboardService', () => {
  it('lists every account with product name and recent transactions', async () => {
    const dashboard = await service(accounts).dashboard('CUST-0001');
    expect(dashboard.accounts).toHaveLength(2);
    expect(dashboard.accounts[0]).toMatchObject({ id: 'ACC-0001', productName: 'Regular Savings', recent: [transaction] });
  });

  it('falls back to the product code when the product is not in the catalogue', async () => {
    const dashboard = await service(accounts).dashboard('CUST-0001');
    expect(dashboard.accounts[1]?.productName).toBe('SAV-PLUS');
  });

  it('returns an empty list for a customer with no accounts', async () => {
    const dashboard = await service([]).dashboard('CUST-0002');
    expect(dashboard).toEqual({ customerRef: 'CUST-0002', accounts: [] });
  });
});
