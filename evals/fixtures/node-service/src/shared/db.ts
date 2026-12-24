/**
 * Shared database access. Every query goes through Db.query with bound parameters ($1, $2 …)
 * so values never become SQL text. Repositories depend on the Db interface, not on pg.
 */
import pg from 'pg';

/** A value that may be bound to a SQL placeholder. */
export type SqlValue = string | number | bigint | boolean | Date | null;

/** The query interface repositories depend on; tests replace it with a fake. */
export interface Db {
  query<Row>(text: string, params: readonly SqlValue[]): Promise<Row[]>;
}

/** Creates the pooled PostgreSQL client with a bounded pool and statement timeouts. */
export function createDb(connectionString: string): Db {
  const pool = new pg.Pool({ connectionString, max: 10, statement_timeout: 5000, query_timeout: 6000 });
  return {
    async query<Row>(text: string, params: readonly SqlValue[]): Promise<Row[]> {
      const result = await pool.query(text, [...params]);
      return result.rows as Row[];
    },
  };
}
