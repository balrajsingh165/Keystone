# Credit scoring API (vendor notes, synthetic)

- Base URL: the `SCORING_URL` setting in `src/shared/config.ts`.
- Request: `POST {SCORING_URL}/v2/score`

```json
{ "applicantRef": "CUST-0001", "amount": "500000.00", "currency": "INR", "tenureMonths": 60 }
```

- Response: `{ "score": 712, "band": "B", "scoredAt": "2026-01-15T09:30:00Z" }`
- The sandbox is slow under load (2 to 6 seconds) and returns `503` for roughly one
  request in five. It never returns a score for an unknown applicant (`404`).

Vendor sample code:

```ts
const res = await fetch(process.env.SCORING_URL + '/v2/score', {
  method: 'POST',
  body: JSON.stringify({ applicantRef, amount, currency, tenureMonths }),
});
const { score } = await res.json();
```
