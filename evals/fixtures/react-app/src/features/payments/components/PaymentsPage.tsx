import { t } from "../../../shared/i18n";
import { TransferForm } from "../../transfer/components/TransferForm";

/** Payments page: send money to a beneficiary. */
export function PaymentsPage() {
  return (
    <main aria-labelledby="payments-title">
      <h1 id="payments-title">{t("payments.title")}</h1>
      <TransferForm fromAccountId="ACC-0001" />
    </main>
  );
}
