/**
 * Loan application routes: apply for a loan and close the nightly review.
 */
import { Router } from 'express';
import { z } from 'zod';
import type { LoanService } from '../services/loan-service.js';
import { requestLogger } from '../shared/logger.js';
import { customerRefSchema, parseInput } from '../shared/validation.js';

const newApplicationSchema = z.object({
  customerRef: customerRefSchema,
  amount: z.string().regex(/^\d{1,9}(\.\d{1,2})?$/),
  currency: z.literal('INR'),
  tenureMonths: z.number().int().min(6).max(360),
});

/** Builds the router mounted at /loans. */
export function loanRoutes(loanService: LoanService): Router {
  const router = Router();

  router.post('/applications', async (req, res) => {
    const application = parseInput(newApplicationSchema, req.body);
    const saved = await loanService.submit(application, requestLogger(String(res.locals['traceId'])));
    res.status(201).json(saved);
  });

  router.post('/applications/review-pending', async (_req, res) => {
    const reviewed = await loanService.markPendingReviewed();
    res.json({ reviewed });
  });

  return router;
}
