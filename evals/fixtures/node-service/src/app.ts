/**
 * Builds the Express application: body parsing, trace IDs, routes and the single error
 * handler that maps typed errors to HTTP responses.
 */
import { randomUUID } from 'node:crypto';
import express, { type Express, type NextFunction, type Request, type Response } from 'express';
import { type CustomerRouteDependencies, customerRoutes } from './routes/customers.js';
import { loanRoutes } from './routes/loans.js';
import { statementRoutes } from './routes/statements.js';
import type { LoanService } from './services/loan-service.js';
import type { ReportService } from './services/report-service.js';
import { NotFoundError, ValidationError } from './shared/errors.js';
import { requestLogger } from './shared/logger.js';

/** Every service the routes need, created once in main.ts. */
export interface AppDependencies extends CustomerRouteDependencies {
  readonly loanService: LoanService;
  readonly reportService: ReportService;
}

/** Creates the configured Express application. */
export function createApp(deps: AppDependencies): Express {
  const app = express();
  app.use(express.json({ limit: '32kb' }));
  app.use((req: Request, res: Response, next: NextFunction) => {
    res.locals['traceId'] = req.header('traceparent') ?? randomUUID();
    next();
  });
  app.use('/customers', customerRoutes(deps));
  app.use('/loans', loanRoutes(deps.loanService));
  app.use('/accounts', statementRoutes(deps.reportService));
  app.use(handleError);
  return app;
}

function handleError(error: unknown, _req: Request, res: Response, _next: NextFunction): void {
  if (error instanceof ValidationError) {
    res.status(400).json({ error: 'INVALID_INPUT', issues: error.issues });
    return;
  }
  if (error instanceof NotFoundError) {
    res.status(404).json({ error: error.code });
    return;
  }
  requestLogger(String(res.locals['traceId'])).error({ err: error }, 'request failed');
  res.status(500).json({ error: 'INTERNAL' });
}
