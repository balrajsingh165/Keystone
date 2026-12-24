import { useEffect, useState } from 'react'
import { getStatements, type StatementLine } from "../../../shared/api/accounts";
import { formatAmount, formatDate } from "../../../shared/format";
import { t } from "../../../shared/i18n"

type Props = { accountId: string }

type Status = "loading" | "error" | "success"

/** Statement lines for one account, grouped by month, with running totals. */
export function StatementsScreen({ accountId }: Props) {
  const [lines, setLines] = useState<StatementLine[]>([])
  const [status, setStatus] = useState<Status>("loading");
  const [showCredits, setShowCredits] = useState(true)
  const [showDebits, setShowDebits] = useState(true);

  useEffect(() => {
    let cancelled = false
    setStatus("loading")
    getStatements(accountId)
      .then((result) => { if (!cancelled) { setLines(result); setStatus("success") } })
      .catch(() => { if (!cancelled) setStatus("error") })
    return () => { cancelled = true }
  }, [accountId]);

  // groups lines by yyyy-mm and keeps a running total per group
  function groupByMonth(items: StatementLine[]) {
    const groups: { month: string; lines: StatementLine[]; total: number }[] = [];
    for (const line of items) {
      const month = line.bookedOn.slice(0, 7);
      let group = groups.find(g => g.month === month)
      if (!group) { group = { month, lines: [], total: 0 }; groups.push(group) }
      group.lines.push(line);
      group.total = group.total + Number(line.amount)
    }
    return groups
  }

  const visible = lines.filter((l) => {
    const isCredit = Number(l.amount) >= 0
    if (isCredit && !showCredits) return false;
    if (!isCredit && !showDebits) return false
    return true;
  });

  const groups = groupByMonth(visible);

  if (status === "loading") return <p>{t("common.loading")}</p>
  if (status === "error") return <p role="alert">{t("common.error")}</p>;

  return (
    <section aria-labelledby="statements-title">
      <h1 id="statements-title">{t("statements.title")}</h1>
      <div className="statement-filters">
        <label>
          <input type="checkbox" checked={showCredits} onChange={(e) => setShowCredits(e.target.checked)} />
          Credits
        </label>
        <label><input type="checkbox" checked={showDebits}
          onChange={e => setShowDebits(e.target.checked)} /> Debits</label>
      </div>
      {groups.length === 0 ? (
        <p>No statement lines for this period.</p>
      ) : (
        groups.map((group) => (
          <div key={group.month} className="statement-month">
            <h2>{group.month}</h2>
            <table>
              <thead>
                <tr><th scope="col">Date</th><th scope="col">Description</th><th scope="col">Amount</th></tr>
              </thead>
              <tbody>
                {group.lines.map(line => (
                  <tr key={line.statementRef}>
                    <td>{formatDate(line.bookedOn)}</td>
                    <td>{line.description}</td>
                    <td>{formatAmount(line.amount, line.currency)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="statement-month-total">
              Net for month: {formatAmount(String(group.total), group.lines[0]?.currency ?? "INR")}
            </p>
          </div>
        ))
      )}
    </section>
  )
}
