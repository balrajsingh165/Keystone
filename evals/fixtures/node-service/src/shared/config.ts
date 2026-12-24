/**
 * Validated service configuration. This is the only module that reads process.env, so every
 * setting is checked once at startup instead of failing later on a request path.
 */
import { z } from 'zod';

const configSchema = z.object({
  PORT: z.coerce.number().int().min(1).max(65535).default(8080),
  DATABASE_URL: z.string().url(),
  SCORING_URL: z.string().url(),
  BRANCH_NOTIFY_URL: z.string().url(),
  STATEMENT_CACHE_DIR: z.string().min(1).default('/tmp/statements'),
});

/** Settings the service needs, parsed and checked at startup. */
export type Config = z.infer<typeof configSchema>;

/** Reads and validates the environment once; throws if a required setting is missing. */
export function loadConfig(env: NodeJS.ProcessEnv = process.env): Config {
  return configSchema.parse(env);
}
