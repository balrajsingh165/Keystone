# Credit scoring API: vendor integration notes (synthetic)

These notes are copied from the scoring vendor's onboarding pack.

## Endpoint

`POST {SCORING_URL}` with a JSON body. `SCORING_URL` is configured in `app/core/settings.py`
(`scoring_url`, environment variable `SCORING_URL`). The bearer token is `SCORING_API_TOKEN`,
read from the environment; never commit it.

Request:

```json
{"application_ref": "LOAN-0000ABCD", "customer_ref": "CUST-0001", "principal": "500000.00", "tenure_months": 60}
```

Response `200`:

```json
{"application_ref": "LOAN-0000ABCD", "score": 712, "band": "B"}
```

The service may answer `503` during maintenance windows and can be slow under load.

## Vendor sample code

```python
import requests

def get_score(payload, token):
    r = requests.post(SCORING_URL, json=payload, headers={"Authorization": "Bearer " + token})
    r.raise_for_status()
    return r.json()["score"]
```

## Local stub

`tests/stubs/scoring_stub.py` mimics the vendor: every third request is slow and every fourth
returns `503`. Run it with `uvicorn tests.stubs.scoring_stub:app --port 8091`.
