/**
 * Customer routes: profile, contact preferences and dashboard.
 */
import { Router } from 'express';
import type { ContactPreferences, CustomerRepository } from '../repositories/customer-repository.js';
import type { CustomerService } from '../services/customer-service.js';
import type { DashboardService } from '../services/dashboard-service.js';
import { customerRefSchema, parseInput } from '../shared/validation.js';

/** What the customer routes need from the rest of the application. */
export interface CustomerRouteDependencies {
  readonly customerService: CustomerService;
  readonly customerRepository: CustomerRepository;
  readonly dashboardService: DashboardService;
}

/** Builds the router mounted at /customers. */
export function customerRoutes(deps: CustomerRouteDependencies): Router {
  const router = Router();

  router.get('/:ref/profile', async (req, res) => {
    const customer = await deps.customerRepository.findByRef(req.params.ref);
    if (customer === undefined) {
      res.status(404).json({ error: 'CUSTOMER_NOT_FOUND' });
      return;
    }
    const accounts = await deps.customerRepository.findAccounts(customer.ref);
    const tier = customer.segment === 'PRIVATE' || accounts.length >= 3 ? 'PREMIUM' : 'STANDARD';
    res.json({
      customerRef: customer.ref,
      name: customer.name,
      city: customer.city,
      tier,
      accountCount: accounts.length,
    });
  });

  router.patch('/:ref/contact-preferences', async (req, res) => {
    const preferences = req.body as ContactPreferences;
    await deps.customerService.updateContactPreferences(req.params.ref, preferences);
    res.status(204).end();
  });

  router.get('/:ref/dashboard', async (req, res) => {
    const ref = parseInput(customerRefSchema, req.params.ref);
    res.json(await deps.dashboardService.dashboard(ref));
  });

  return router;
}
