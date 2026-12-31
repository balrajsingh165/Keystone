import os
from fastapi import FastAPI

app = FastAPI()
BASE = "/srv/uploads"


@app.get("/files/{name}")
async def download(name: str):
    with open(
        os.path.join(BASE, name),
        "rb",
    ) as handle:
        return handle.read()
