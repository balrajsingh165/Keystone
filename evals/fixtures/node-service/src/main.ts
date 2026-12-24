/**
 * Process entry point: loads configuration, wires repositories and services, and starts
 * the HTTP server.
 */
import { createApp } from './app.js';
import { CustomerRepository } from './repositories/customer-repository.js';
import { LoanRepository } from './repositories/loan-repository.js';
import { ProductRepository } from './repositories/product-repository.js';
import { TransactionRepository } from './repositories/transaction-repository.js';
import { CustomerService } from './services/customer-service.js';
import { DashboardService } from './services/dashboard-service.js';
import { LoanService } from './services/loan-service.js';
import { ReportService } from './services/report-service.js';
import { loadConfig } from './shared/config.js';
import { createDb } from './shared/db.js';
import { HttpClient } from './shared/http-client.js';
import { rootLogger } from './shared/logger.js';

const config = loadConfig();
const db = createDb(config.DATABASE_URL);
const httpClient = new HttpClient({ timeoutMs: 3000, maxAttempts: 3, backoffMs: 200 });
const customerRepository = new CustomerRepository(db);
const transactionRepository = new TransactionRepository(db);

const app = createApp({
  customerRepository,
  customerService: new CustomerService(customerRepository),
  dashboardService: new DashboardService({
    customers: customerRepository,
    products: new ProductRepository(db),
    transactions: transactionRepository,
  }),
  loanService: new LoanService(new LoanRepository(db), httpClient, config.BRANCH_NOTIFY_URL),
  reportService: new ReportService(transactionRepository, config.STATEMENT_CACHE_DIR),
});

app.listen(config.PORT, () => {
  rootLogger.info({ port: config.PORT }, 'node-service listening');
});
