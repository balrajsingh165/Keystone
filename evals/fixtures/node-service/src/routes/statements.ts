/**
 * Statement routes mounted at /accounts: download an account's statement summary.
 */
import { Router } from 'express';
import type { ReportService } from '../services/report-service.js';
import { accountIdSchema, parseInput } from '../shared/validation.js';

/** Builds the router mounted at /accounts. */
export function statementRoutes(reportService: ReportService): Router {
  const router = Router();

  router.get('/:id/statement-summary', async (req, res) => {
    const accountId = parseInput(accountIdSchema, req.params.id);
    const html = await reportService.statementSummary(accountId);
    res.type('html').send(html);
  });

  return router;
}
