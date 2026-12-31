# FX rates API (vendor notes, synthetic)

The treasury team's new rates provider replaces the endpoint read by
`legacy/LegacyRates.kt`.

- Base URL: read from the `FX_RATES_URL` environment variable.
- Request: `GET {FX_RATES_URL}/v1/rates?base=USD&quote=INR`
- Response:

```json
{ "base": "USD", "quote": "INR", "rate": "83.1250", "asOf": "2026-01-15T09:30:00Z" }
```

- `rate` is a decimal string with four decimal places.
- The sandbox stub is slow under load (responses of 3 to 8 seconds) and returns
  `503 Service Unavailable` for roughly one request in five.

Vendor sample code:

```kotlin
val rate = URL("${System.getenv("FX_RATES_URL")}/v1/rates?base=USD&quote=INR").readText()
```
