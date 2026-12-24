import { type FormEvent, useState } from "react";
import { t } from "../../../shared/i18n";
import { useSubmitTransfer } from "../api/useSubmitTransfer";
import { TransferSummaryCard } from "./TransferSummaryCard";

type Props = { fromAccountId: string };

/** Send money from one of the customer's accounts to a saved beneficiary. */
export function TransferForm({ fromAccountId }: Props) {
  const [beneficiaryRef, setBeneficiaryRef] = useState("");
  const [amount, setAmount] = useState("");
  const { state, submit, reset } = useSubmitTransfer();

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void submit({ fromAccountId, beneficiaryRef, amount, currency: "INR" });
  }

  if (state.status === "done") {
    return (
      <TransferSummaryCard
        transferReference={state.result.transferReference}
        status={state.result.status}
        beneficiaryRef={beneficiaryRef}
        amount={amount}
        currency="INR"
        onNewTransfer={reset}
      />
    );
  }

  return (
    <form onSubmit={handleSubmit}>
      <label htmlFor="transfer-beneficiary">Beneficiary reference</label>
      <input id="transfer-beneficiary" value={beneficiaryRef} onChange={(e) => setBeneficiaryRef(e.target.value)} />
      <label htmlFor="transfer-amount">Amount (INR)</label>
      <input id="transfer-amount" inputMode="decimal" value={amount} onChange={(e) => setAmount(e.target.value)} />
      {state.status === "error" && <p role="alert">{t("common.error")}</p>}
      <button type="submit" disabled={state.status === "submitting"}>
        {t("transfer.submit")}
      </button>
    </form>
  );
}
