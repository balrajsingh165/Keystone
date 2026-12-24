/** Shared formatters. Use these instead of toFixed, toLocaleString or hard-coded symbols. */

const DEFAULT_LOCALE = "en-IN";

/** Formats a decimal-string amount in its currency, e.g. ("125000.5", "INR") -> "₹1,25,000.50". */
export function formatAmount(amount: string, currency: string, locale: string = DEFAULT_LOCALE): string {
  const value = Number(amount);
  if (!Number.isFinite(value)) return "";
  return new Intl.NumberFormat(locale, { style: "currency", currency }).format(value);
}

/** Shows only the last four characters, e.g. "ACCTNO-REDACTED-0001" -> "XXXX0001". */
export function maskAccountNumber(accountNumber: string): string {
  const visible = accountNumber.slice(-4);
  return `XXXX${visible}`;
}

/** Formats an ISO date (yyyy-mm-dd) for display, e.g. "2026-11-02" -> "2 Nov 2026". */
export function formatDate(isoDate: string, locale: string = DEFAULT_LOCALE): string {
  const date = new Date(`${isoDate}T00:00:00Z`);
  if (Number.isNaN(date.getTime())) return "";
  return new Intl.DateTimeFormat(locale, { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" }).format(date);
}
