import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/documents")
SPOOL_DIR = "/var/spool/docsvc"


class StampRequest(BaseModel):
    document_id: int
    stamp_label: str


async def run_tool(command_line: str) -> str:
    proc = await asyncio.create_subprocess_shell(
        command_line,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    out, err = await proc.communicate()
    if proc.returncode != 0:
        raise HTTPException(status_code=502, detail=err.decode()[:200])
    return out.decode()


@router.post("/stamp")
async def stamp_document(body: StampRequest):
    src = f"{SPOOL_DIR}/{body.document_id}.pdf"
    dst = f"{SPOOL_DIR}/{body.document_id}.stamped.pdf"
    await run_tool(f"pdfstamp --text '{body.stamp_label}' --in {src} --out {dst}")
    return {"stamped": dst}
