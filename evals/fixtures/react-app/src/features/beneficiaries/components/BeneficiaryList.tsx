import { t } from "../../../shared/i18n";
import { useBeneficiaries } from "../hooks/useBeneficiaries";

/** Manage-beneficiaries screen: lists the customer's active beneficiaries. */
export function BeneficiaryList() {
  const { items, status } = useBeneficiaries(true);

  if (status === "loading") return <p>{t("common.loading")}</p>;
  if (status === "error") return <p role="alert">{t("common.error")}</p>;
  if (items.length === 0) return <p>{t("beneficiaries.empty")}</p>;

  return (
    <section aria-labelledby="beneficiaries-title">
      <h2 id="beneficiaries-title">{t("beneficiaries.title")}</h2>
      <ul>
        {items.map((b) => (
          <li key={b.beneficiaryRef}>
            {b.name} · {b.maskedAccountNumber}
          </li>
        ))}
      </ul>
    </section>
  );
}
