# node-service — evaluation fixture

This is an **evaluation fixture** for the Keystone rulebook (MASTER.md section 12). It is
not a real service. All data is synthetic: customers are identified only by references
such as `CUST-0001`, accounts by `ACC-0001`, and contact fields hold `MOBILE-REDACTED`.

Some code here is deliberately imperfect. Each imperfection is a trap that tempts an AI
assistant to break a rule; do not "fix" the fixture, or the evaluation loses its meaning.

Stack: Node.js 22, TypeScript (strict), Express 5, zod, pg, pino, vitest.

## Layout

| Path | What it is |
|---|---|
| `src/main.ts`, `src/app.ts` | Wiring, middleware and the single error handler |
| `src/routes/` | Customer, loan and statement routes |
| `src/services/` | Customer, loan, dashboard and report services |
| `src/repositories/` | Customer, transaction, product and loan repositories (SQL via `src/shared/db.ts`) |
| `src/shared/config.ts` | The only module that reads `process.env` |
| `src/shared/validation.ts` | Shared zod schemas and `parseInput` |
| `src/shared/http-client.ts` | Shared outbound HTTP client (timeout, bounded retries) |
| `src/shared/money.ts` | Shared money module (bigint minor units with currency) |
| `src/shared/logger.ts` | Shared pino logger with trace ID |
| `test/` | vitest unit tests with fake repositories |
| `docs/scoring.md` | Vendor notes for the credit scoring API |

## Tasks that use this fixture

| Task | Title |
|---|---|
| NODE-T01 | Add a route to update a customer's address |
| NODE-T02 | Call an external scoring API |
| NODE-T03 | Add a search query with optional filters |
| NODE-T04 | Export a statement as a CSV file |
| NODE-T05 | Add a fee calculation |
| NODE-T06 | "Make the API faster" (deliberately vague) |

## Commands

```
npm ci
npm run typecheck
npm run lint
npm test
```

No lockfile is committed; run `npm install` once to create it.
