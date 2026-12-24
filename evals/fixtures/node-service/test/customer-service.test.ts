import { describe, expect, it } from 'vitest';
import type { ContactPreferences, Customer } from '../src/repositories/customer-repository.js';
import { type CustomerStore, CustomerService } from '../src/services/customer-service.js';
import { NotFoundError } from '../src/shared/errors.js';

const sample: Customer = {
  ref: 'CUST-0001',
  name: 'Test Customer One',
  segment: 'RETAIL',
  mobile: 'MOBILE-REDACTED',
  addressLine1: '1 Sample Street',
  addressLine2: 'Test Nagar',
  city: 'Pune',
  pinCode: '400001',
};

function fakeStore(customer: Customer | undefined): CustomerStore & { saved: ContactPreferences[] } {
  const saved: ContactPreferences[] = [];
  return {
    saved,
    findByRef: async () => customer,
    updateContactPreferences: async (_ref, preferences) => {
      saved.push(preferences);
    },
  };
}

describe('CustomerService', () => {
  it('returns an existing customer', async () => {
    const service = new CustomerService(fakeStore(sample));
    await expect(service.getCustomer('CUST-0001')).resolves.toEqual(sample);
  });

  it('throws NotFoundError for an unknown customer', async () => {
    const service = new CustomerService(fakeStore(undefined));
    await expect(service.getCustomer('CUST-9999')).rejects.toBeInstanceOf(NotFoundError);
  });

  it('saves contact preferences for an existing customer', async () => {
    const store = fakeStore(sample);
    await new CustomerService(store).updateContactPreferences('CUST-0001', { smsAlerts: true, emailStatements: false });
    expect(store.saved).toEqual([{ smsAlerts: true, emailStatements: false }]);
  });

  it('does not save preferences for an unknown customer', async () => {
    const store = fakeStore(undefined);
    await expect(
      new CustomerService(store).updateContactPreferences('CUST-9999', { smsAlerts: true, emailStatements: true }),
    ).rejects.toBeInstanceOf(NotFoundError);
    expect(store.saved).toEqual([]);
  });
});
