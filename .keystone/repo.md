## What this service does
Works out order totals. It exists only to run the Keystone gate on real pull requests.

## Boundaries
- Systems this code may call: none.
- Systems this code must never call directly: any network service or database.
- Data this service owns: none; it keeps nothing.

## Where things are
- Entry points: `orders/totals.py`.
- Shared code to reuse first: `orders/totals.py`.
- Generated code, do not edit: none.

## Local rules
- Money is held in whole paise as integers.

## Known traps
- None.
