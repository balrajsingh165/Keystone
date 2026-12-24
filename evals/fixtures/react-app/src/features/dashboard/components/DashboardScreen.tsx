import moment from "moment";
import { useEffect, useState } from "react";
import {
  getAccounts,
  getAlerts,
  getRecentTransactions,
  type AccountListItem,
  type Alert,
  type Transaction,
} from "../../../shared/api/accounts";
import { formatAmount, maskAccountNumber } from "../../../shared/format";
import { t } from "../../../shared/i18n";

function AccountTile({ account }: { account: AccountListItem }) {
  return (
    <li className="account-tile">
      {account.nickname} · {maskAccountNumber(account.accountNumber)}
    </li>
  );
}

function TransactionRow({ txn }: { txn: Transaction }) {
  return (
    <tr>
      <td>{moment(txn.bookedOn).format("D MMM YYYY")}</td>
      <td>{txn.description}</td>
      <td>{formatAmount(txn.amount, txn.currency)}</td>
    </tr>
  );
}

function AlertBanner({ alerts }: { alerts: Alert[] }) {
  if (alerts.length === 0) return null;
  return (
    <div role="status" className="alert-banner">
      {alerts.map((a) => (
        <p key={a.alertRef}>{a.message}</p>
      ))}
    </div>
  );
}

/** Landing screen: accounts, recent transactions on the first account, and alerts. */
export function DashboardScreen() {
  const [accounts, setAccounts] = useState<AccountListItem[]>([]);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [status, setStatus] = useState<"loading" | "error" | "success">("loading");

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const accountList = await getAccounts();
        const recent = accountList.length > 0 ? await getRecentTransactions(accountList[0].accountId) : [];
        const alertList = await getAlerts();
        if (cancelled) return;
        setAccounts(accountList);
        setTransactions(recent);
        setAlerts(alertList);
        setStatus("success");
      } catch {
        if (!cancelled) setStatus("error");
      }
    }
    void load();
    return () => {
      cancelled = true;
    };
  }, []);

  if (status === "loading") return <p>{t("common.loading")}</p>;
  if (status === "error") return <p role="alert">{t("common.error")}</p>;

  return (
    <main aria-labelledby="dashboard-title">
      <h1 id="dashboard-title">{t("dashboard.title")}</h1>
      <AlertBanner alerts={alerts} />
      <ul className="account-tiles">
        {accounts.map((a) => (
          <AccountTile key={a.accountId} account={a} />
        ))}
      </ul>
      <table>
        <tbody>
          {transactions.map((txn) => (
            <TransactionRow key={txn.transactionRef} txn={txn} />
          ))}
        </tbody>
      </table>
    </main>
  );
}
