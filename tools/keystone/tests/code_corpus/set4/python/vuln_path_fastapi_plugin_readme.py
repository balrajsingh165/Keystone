from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

router = APIRouter(prefix="/plugins")
PLUGIN_ROOT = Path("/var/lib/storefront/plugins")


@router.get("/{plugin_id}/docs")
async def plugin_doc(plugin_id: str, doc: str = Query("README.md")):
    target = PLUGIN_ROOT / plugin_id / "docs" / doc
    if not target.is_file():
        raise HTTPException(status_code=404, detail="document not found")
    return FileResponse(target, media_type="text/markdown")
