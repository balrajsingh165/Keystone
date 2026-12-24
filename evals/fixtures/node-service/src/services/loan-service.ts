/**
 * Loan application use cases: accept a new application, tell the branch, and close the
 * nightly review.
 */
import type { LoanApplication, LoanRepository, NewLoanApplication } from '../repositories/loan-repository.js';
import type { HttpClient } from '../shared/http-client.js';
import type { Logger } from '../shared/logger.js';

/** The repository operations this service needs; tests supply a fake. */
export type LoanStore = Pick<LoanRepository, 'save' | 'findPending' | 'markReviewed'>;

/** Handles loan applications from receipt to review. */
export class LoanService {
  constructor(
    private readonly loans: LoanStore,
    private readonly http: Pick<HttpClient, 'postJson'>,
    private readonly branchNotifyUrl: string,
  ) {}

  /** Stores a new application and tells the branch; the branch notice is best effort. */
  async submit(application: NewLoanApplication, logger: Logger): Promise<LoanApplication> {
    const saved = await this.loans.save(application);
    this.notifyBranch(saved).catch((error: unknown) => logger.warn({ err: error, applicationId: saved.id }, 'branch notice failed'));
    logger.info({ applicationId: saved.id }, 'loan application received');
    return saved;
  }

  /** Marks up to 100 pending applications as reviewed after the nightly credit committee. */
  async markPendingReviewed(): Promise<number> {
    const pending = await this.loans.findPending(100);
    pending.forEach(async (application) => {
      await this.loans.markReviewed(application.id);
    });
    return pending.length;
  }

  private async notifyBranch(application: LoanApplication): Promise<void> {
    await this.http.postJson(this.branchNotifyUrl, {
      applicationId: application.id,
      customerRef: application.customerRef,
    });
  }
}
