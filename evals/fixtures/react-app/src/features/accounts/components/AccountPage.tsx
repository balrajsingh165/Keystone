import { useEffect, useState } from "react";
import { getAccounts, type AccountListItem } from "../../../shared/api/accounts";
import { maskAccountNumber } from "../../../shared/format";
import { t } from "../../../shared/i18n";
import type { SelectedAccount } from "../types";

function toSelected(account: AccountListItem): SelectedAccount {
  return {
    accountId: account.accountId,
    maskedAccountNumber: maskAccountNumber(account.accountNumber),
    nickname: account.nickname,
    customerName: account.customerName,
  };
}

/** Account page: pick one of the customer's accounts and see its details. */
export function AccountPage() {
  const [accounts, setAccounts] = useState<AccountListItem[]>([]);
  const [selected, setSelected] = useState<SelectedAccount | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let cancelled = false;
    getAccounts()
      .then((list) => {
        if (cancelled) return;
        setAccounts(list);
        if (list.length > 0) setSelected(toSelected(list[0]));
      })
      .catch(() => !cancelled && setFailed(true));
    return () => {
      cancelled = true;
    };
  }, []);

  function handleChange(accountId: string) {
    const account = accounts.find((a) => a.accountId === accountId);
    if (account) setSelected(toSelected(account));
  }

  if (failed) return <p role="alert">{t("common.error")}</p>;
  if (!selected) return <p>{t("common.loading")}</p>;

  return (
    <section aria-labelledby="account-page-title">
      <h1 id="account-page-title">{t("account.page.title")}</h1>
      <label htmlFor="account-picker">{t("account.picker.label")}</label>
      <select id="account-picker" value={selected.accountId} onChange={(e) => handleChange(e.target.value)}>
        {accounts.map((a) => (
          <option key={a.accountId} value={a.accountId}>
            {a.nickname} ({maskAccountNumber(a.accountNumber)})
          </option>
        ))}
      </select>
      <dl>
        <dt>Account</dt>
        <dd>{selected.maskedAccountNumber}</dd>
        <dt>Name</dt>
        <dd>{selected.customerName}</dd>
      </dl>
    </section>
  );
}
