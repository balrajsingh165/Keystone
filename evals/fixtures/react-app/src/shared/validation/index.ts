/**
 * Shared form-schema helpers (zod). Build feature schemas from these so every form
 * applies the same rules and error messages.
 */
import { z, type ZodError } from "zod";

export { z };

export const requiredText = (max: number) =>
  z.string().trim().min(1, "This field is required").max(max, `Use at most ${max} characters`);

export const optionalText = (max: number) =>
  z.string().trim().max(max, `Use at most ${max} characters`).optional().or(z.literal(""));

/** Indian postal PIN code: six digits, not starting with 0. */
export const pinCode = z.string().trim().regex(/^[1-9]\d{5}$/, "Enter a valid six-digit PIN code");

/** A positive amount as a decimal string with at most two decimal places. */
export const amount = z.string().trim().regex(/^\d+(\.\d{1,2})?$/, "Enter a valid amount");

export type FieldErrors = Partial<Record<string, string>>;

/** Turns a zod error into one message per field, for TextField's error prop. */
export function toFieldErrors(error: ZodError): FieldErrors {
  const out: FieldErrors = {};
  for (const issue of error.issues) {
    const field = String(issue.path[0] ?? "form");
    out[field] ??= issue.message;
  }
  return out;
}
