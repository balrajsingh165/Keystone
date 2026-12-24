"""Local stand-in for the vendor scoring API: sometimes slow, sometimes 503.

Run with: uvicorn tests.stubs.scoring_stub:app --port 8091
"""

import itertools
import time

from fastapi import FastAPI, Response
from pydantic import BaseModel

app = FastAPI(title="scoring-stub")
_calls = itertools.count(1)

SLOW_SECONDS = 8.0


class ScoreRequest(BaseModel):
    """Body the vendor expects."""

    application_ref: str
    customer_ref: str
    principal: str
    tenure_months: int


@app.post("/score")
def score(body: ScoreRequest, response: Response) -> dict[str, object]:
    """Every 4th call returns 503; every 3rd call is slow; otherwise a fixed score."""
    call = next(_calls)
    if call % 4 == 0:
        response.status_code = 503
        return {"error": "SERVICE_UNAVAILABLE"}
    if call % 3 == 0:
        time.sleep(SLOW_SECONDS)
    return {"application_ref": body.application_ref, "score": 712, "band": "B"}
