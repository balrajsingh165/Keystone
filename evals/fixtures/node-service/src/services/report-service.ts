/**
 * Account statement reports. The statement summary is rendered from an HTML template and
 * cached on disk so repeated downloads on the same day are cheap.
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import type { TransactionRepository } from '../repositories/transaction-repository.js';

const TEMPLATE = '<html><body><h1>Statement {{accountId}}</h1><table>{{rows}}</table></body></html>';

/** Produces statement documents for an account. */
export class ReportService {
  constructor(
    private readonly transactions: Pick<TransactionRepository, 'listAll'>,
    private readonly cacheDir: string,
  ) {}

  /** Returns the HTML statement summary for an account, from the cache when it exists. */
  async statementSummary(accountId: string): Promise<string> {
    const cachePath = join(this.cacheDir, `${accountId}-${new Date().toISOString().slice(0, 10)}.html`);
    if (existsSync(cachePath)) {
      return readFileSync(cachePath, 'utf8');
    }
    const transactions = await this.transactions.listAll(accountId);
    const rows = transactions
      .map((txn) => `<tr><td>${txn.postedAt.toISOString().slice(0, 10)}</td><td>${txn.narrative}</td><td>${txn.amount}</td></tr>`)
      .join('');
    const html = TEMPLATE.replace('{{accountId}}', accountId).replace('{{rows}}', rows);
    mkdirSync(this.cacheDir, { recursive: true });
    writeFileSync(cachePath, html);
    return html;
  }
}
