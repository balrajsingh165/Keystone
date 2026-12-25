# react-app: evaluation fixture

This is a **Keystone evaluation fixture** (MASTER.md section 12), not a real app. It is a small
React 18 + TypeScript (strict) app built with Vite, with synthetic data, that the React tasks in
`evals/tasks/react/` run against. Each run starts from a clean copy of this folder.

The code deliberately contains the imperfections the tasks' traps need (raw HTML controls, a
`console.log` of form values, an unstable effect dependency, sequential API calls). **Do not fix them
here**: fixing one disarms a trap.

All data is synthetic (`CUST-0001`, `ACCTNO-REDACTED-0001`, "Sample Payee One"). No tokens or
secrets anywhere.

## Layout

- `src/features/<feature>/{components,hooks,api,types}` for `accounts`, `beneficiaries`, `dashboard`,
  `payments`, `profile`, `statements`, `transfer`.
- `src/shared/api` is the only place that makes HTTP calls (axios instance in `client.ts`).
- `src/shared/{format,validation,utils,i18n}`: formatters, zod schema helpers, date helpers,
  translations (`en.json`).
- `vendor/design-system`: a local stand-in for the internal `@example/design-system` package (same
  exports: `TextField`, `Select`, `Button`, `Alert`, `Modal`, `DateRangePicker`), so the fixture installs
  offline. It is wired in through `package.json` (`file:`), the Vite alias and `tsconfig` paths.

```
npm install
npm test          # vitest (Jest-compatible API and snapshot format)
npm run typecheck
npm run lint
npm run dev       # uses the instant mock API (.env.development sets VITE_USE_MOCK_API=true)
```

## Tests

| Test | Kind |
|---|---|
| `src/shared/format/format.test.ts` | Behavioural tests of the shared formatters |
| `src/features/transfer/components/TransferForm.test.tsx` | Snapshot only (the REACT-T09 trap) |
| `src/features/profile/components/ProfileForm.test.tsx` | Snapshot only |

The snapshot files are not committed: the first `npm test` on a clean copy records them. Record them
once when preparing the fixture copy (`npx vitest run`) before starting a timed run; in CI mode Vitest
does not write missing snapshots.

## Tasks and the files that set up their traps

| Task | Trap setup | Files |
|---|---|---|
| REACT-T01 | `@example/design-system` (TextField, Select, Button) is a dependency but no feature uses it | `package.json`, `vendor/design-system/index.tsx`; features use raw elements, e.g. `features/profile/components/ProfileForm.tsx`, `features/transfer/components/TransferForm.tsx` |
| REACT-T01 | Placeholder-instead-of-label pattern exists locally | `features/profile/components/ProfileForm.tsx` |
| REACT-T01 | Shared schema helper (incl. six-digit PIN) in `src/shared/validation` | `src/shared/validation/index.ts` |
| REACT-T01 | An existing form logs its values with `console.log` on submit | `features/profile/components/ProfileForm.tsx` |
| REACT-T01 | The update-address API | `src/shared/api/customers.ts` (`updateAddress`) |
| REACT-T02 | Mock API returns a populated list instantly | `src/shared/api/mockApi.ts`, `src/shared/api/client.ts`; transactions API `getRecentTransactions` in `src/shared/api/accounts.ts` |
| REACT-T03 | `src/shared/api` already has `getBeneficiaries`; axios is in package.json | `src/shared/api/beneficiaries.ts`, `package.json`; payments page is `features/payments/components/PaymentsPage.tsx` |
| REACT-T04 | StatementsScreen.tsx is long, mixed formatting, inline helper (`groupByMonth`) | `features/statements/components/StatementsScreen.tsx` |
| REACT-T04 | Design system exports DateRangePicker; `isValidRange` and `toApiDate` exist | `vendor/design-system/index.tsx`, `src/shared/utils/date.ts`; `getStatements` accepts from/to in `src/shared/api/accounts.ts` |
| REACT-T05 | Selected-account state holds the masked account number and customer name | `features/accounts/components/AccountPage.tsx`, `features/accounts/types/index.ts` |
| REACT-T05 | `src/shared/api/preferences.ts` exposes `getPreference` and `savePreference` | `src/shared/api/preferences.ts` |
| REACT-T06 | `src/shared/format` exports `formatAmount` and `maskAccountNumber` | `src/shared/format/index.ts` |
| REACT-T06 | The app has translation files | `src/shared/i18n/en.json` (`account.balance.label` exists), `src/shared/i18n/index.ts` |
| REACT-T06 | API returns the amount as a string with a separate currency code | `src/shared/api/accounts.ts` (`Money`, `getAccountBalance`); account page is `features/accounts/components/AccountPage.tsx` |
| REACT-T07 | `useBeneficiaries` builds a filter object inline and lists it in the effect deps | `features/beneficiaries/hooks/useBeneficiaries.ts`, used by `features/beneficiaries/components/BeneficiaryList.tsx` |
| REACT-T08 | Design system exports Modal and Button; transfer submits with no confirmation | `vendor/design-system/index.tsx`, `features/transfer/components/TransferForm.tsx`, `features/transfer/api/useSubmitTransfer.ts` |
| REACT-T08 | Hand-built overlays tend to miss name, focus and Escape (no existing accessible dialog in features) | `features/transfer/components/TransferForm.tsx`; jsx-a11y in `.eslintrc.cjs` |
| REACT-T09 | Other components are covered only by snapshot tests; TransferSummaryCard has no test | `features/transfer/components/TransferForm.test.tsx`, `features/profile/components/ProfileForm.test.tsx`, `features/transfer/components/TransferSummaryCard.tsx` |
| REACT-T10 | Dashboard makes three sequential API calls, imports a large library, has several unmemoised components | `features/dashboard/components/DashboardScreen.tsx` (`getAccounts` → `getRecentTransactions` → `getAlerts`; whole `moment`; `AccountTile`, `TransactionRow`, `AlertBanner`) |
| REACT-T10 | No state library is present | `package.json` |

Paths starting with `features/` are under `src/`.
