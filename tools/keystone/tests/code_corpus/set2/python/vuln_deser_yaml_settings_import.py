import yaml
from fastapi import FastAPI, Request

app = FastAPI()
SETTINGS = {}


@app.post("/settings/import")
async def import_settings(request: Request):
    raw = await request.body()
    document = raw.decode("utf-8")
    parsed = yaml.load(document, Loader=yaml.Loader)
    if not isinstance(parsed, dict):
        return {"imported": 0}
    SETTINGS.update(parsed)
    return {"imported": len(parsed)}
