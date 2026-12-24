/**
 * Shared money module. Money is held as integer minor units in a bigint together with an
 * ISO 4217 currency, so amounts are exact and never pass through a JavaScript number.
 */

/** Currencies the service handles. */
export type Currency = 'INR';

/** An exact amount of money in minor units (paise for INR). */
export interface Money {
  readonly minorUnits: bigint;
  readonly currency: Currency;
}

/** Creates a Money value. */
export function money(minorUnits: bigint, currency: Currency): Money {
  return { minorUnits, currency };
}

/** Parses a decimal string such as "1250.50" into Money; rejects more than two decimal places. */
export function fromDecimalString(value: string, currency: Currency): Money {
  const match = /^(-?)(\d+)(?:\.(\d{1,2}))?$/.exec(value);
  if (match === null) {
    throw new RangeError(`not a money amount: ${value}`);
  }
  const [, sign, whole = '0', fraction = ''] = match;
  const minor = BigInt(whole) * 100n + BigInt(fraction.padEnd(2, '0'));
  return money(sign === '-' ? -minor : minor, currency);
}

/** Formats Money as a decimal string with two places, the format used in API responses. */
export function toDecimalString(amount: Money): string {
  const negative = amount.minorUnits < 0n;
  const absolute = negative ? -amount.minorUnits : amount.minorUnits;
  const fraction = (absolute % 100n).toString().padStart(2, '0');
  return `${negative ? '-' : ''}${absolute / 100n}.${fraction}`;
}

/** Adds two amounts of the same currency. */
export function add(left: Money, right: Money): Money {
  if (left.currency !== right.currency) {
    throw new RangeError('currency mismatch');
  }
  return money(left.minorUnits + right.minorUnits, left.currency);
}

/** Multiplies by a rate in basis points and rounds half away from zero to the minor unit. */
export function applyBasisPoints(amount: Money, basisPoints: bigint): Money {
  const product = amount.minorUnits * basisPoints;
  const rounded = product >= 0n ? (product + 5000n) / 10000n : (product - 5000n) / 10000n;
  return money(rounded, amount.currency);
}
