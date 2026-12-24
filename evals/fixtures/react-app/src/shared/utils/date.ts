/** Date helpers for API calls and filters. Dates are ISO yyyy-mm-dd strings. */

/** True when both dates are valid and from is on or before to. */
export function isValidRange(from: string, to: string): boolean {
  const start = Date.parse(from);
  const end = Date.parse(to);
  return !Number.isNaN(start) && !Number.isNaN(end) && start <= end;
}

/** Converts a Date or ISO string to the yyyy-mm-dd form the API expects. */
export function toApiDate(value: Date | string): string {
  const date = typeof value === "string" ? new Date(value) : value;
  return date.toISOString().slice(0, 10);
}
