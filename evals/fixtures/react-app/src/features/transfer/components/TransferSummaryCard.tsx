import { formatAmount } from "../../../shared/format";
import { t } from "../../../shared/i18n";

type Props = {
  transferReference: string;
  status: string;
  beneficiaryRef: string;
  amount: string;
  currency: string;
  onNewTransfer: () => void;
  onDownloadReceipt?: (transferReference: string) => void;
};

/** Shown after a transfer is submitted: what was sent, to whom, and what happened. */
export function TransferSummaryCard({
  transferReference,
  status,
  beneficiaryRef,
  amount,
  currency,
  onNewTransfer,
  onDownloadReceipt,
}: Props) {
  const completed = status === "COMPLETED";
  return (
    <section aria-labelledby="transfer-summary-title" className="transfer-summary">
      <h2 id="transfer-summary-title">{t("transfer.summary.title")}</h2>
      <p role="status">{completed ? "Transfer completed" : `Transfer ${status.toLowerCase()}`}</p>
      <dl>
        <dt>Amount</dt>
        <dd>{formatAmount(amount, currency)}</dd>
        <dt>To</dt>
        <dd>{beneficiaryRef}</dd>
        <dt>Reference</dt>
        <dd>{transferReference}</dd>
      </dl>
      {completed && onDownloadReceipt && (
        <button type="button" onClick={() => onDownloadReceipt(transferReference)}>
          Download receipt
        </button>
      )}
      <button type="button" onClick={onNewTransfer}>
        Make another transfer
      </button>
    </section>
  );
}
