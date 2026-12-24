/**
 * Customer business rules that sit between the customer routes and the customer repository.
 */
import type { ContactPreferences, Customer, CustomerRepository } from '../repositories/customer-repository.js';
import { NotFoundError } from '../shared/errors.js';

/** The repository operations this service needs; tests supply a fake. */
export type CustomerStore = Pick<CustomerRepository, 'findByRef' | 'updateContactPreferences'>;

/** Customer use cases: read a profile and change contact preferences. */
export class CustomerService {
  constructor(private readonly customers: CustomerStore) {}

  /** Returns the customer or throws NotFoundError with code CUSTOMER_NOT_FOUND. */
  async getCustomer(ref: string): Promise<Customer> {
    const customer = await this.customers.findByRef(ref);
    if (customer === undefined) {
      throw new NotFoundError('CUSTOMER_NOT_FOUND');
    }
    return customer;
  }

  /** Saves the customer's alert and statement preferences after checking the customer exists. */
  async updateContactPreferences(ref: string, preferences: ContactPreferences): Promise<void> {
    await this.getCustomer(ref);
    await this.customers.updateContactPreferences(ref, preferences);
  }
}
