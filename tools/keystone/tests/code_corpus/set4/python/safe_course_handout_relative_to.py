from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

app = FastAPI()
HANDOUT_ROOT = Path("/srv/academy/handouts").resolve()


@app.get("/courses/{course_code}/handouts")
def download_handout(course_code: str, name: str):
    candidate = (HANDOUT_ROOT / course_code / name).resolve()
    if not candidate.is_relative_to(HANDOUT_ROOT):
        raise HTTPException(status_code=400, detail="invalid handout name")
    if not candidate.is_file():
        raise HTTPException(status_code=404, detail="handout not found")
    return FileResponse(candidate, filename=candidate.name)
