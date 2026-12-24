/**
 * Shared request validation built on zod. Routes call parseInput at the boundary so
 * services only ever receive checked, typed data.
 */
import { z } from 'zod';
import { ValidationError } from './errors.js';

/** Parses input with the schema and returns the typed value, or throws ValidationError. */
export function parseInput<T>(schema: z.ZodType<T, z.ZodTypeDef, unknown>, input: unknown): T {
  const result = schema.safeParse(input);
  if (!result.success) {
    throw new ValidationError(result.error.issues.map((issue) => `${issue.path.join('.')}: ${issue.message}`));
  }
  return result.data;
}

/** A customer reference such as CUST-0001. */
export const customerRefSchema = z.string().regex(/^CUST-\d{4,10}$/);

/** An account identifier such as ACC-0001. */
export const accountIdSchema = z.string().regex(/^ACC-\d{4,10}$/);

/** Paging parameters shared by every list endpoint; pageSize is capped at 100. */
export const pageSchema = z.object({
  page: z.coerce.number().int().min(1).default(1),
  pageSize: z.coerce.number().int().min(1).max(100).default(25),
});

/** Parsed paging parameters. */
export type Page = z.infer<typeof pageSchema>;
