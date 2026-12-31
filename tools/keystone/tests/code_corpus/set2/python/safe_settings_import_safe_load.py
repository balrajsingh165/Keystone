import yaml
from fastapi import FastAPI, HTTPException, Request

app = FastAPI()
SETTINGS = {}
ALLOWED_KEYS = {"theme", "timezone", "page_size"}


@app.post("/settings/import")
async def import_settings(request: Request):
    raw = await request.body()
    try:
        parsed = yaml.safe_load(raw.decode("utf-8"))
    except (yaml.YAMLError, UnicodeDecodeError):
        raise HTTPException(status_code=400, detail="invalid document")
    if not isinstance(parsed, dict):
        raise HTTPException(status_code=400, detail="expected a mapping")
    accepted = {k: v for k, v in parsed.items() if k in ALLOWED_KEYS}
    SETTINGS.update(accepted)
    return {"imported": len(accepted)}
