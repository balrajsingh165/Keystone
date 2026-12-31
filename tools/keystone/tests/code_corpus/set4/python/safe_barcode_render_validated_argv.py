import re
import subprocess

from fastapi import APIRouter, HTTPException, Response

router = APIRouter()
SKU_PATTERN = re.compile(r"[A-Z0-9]{6,14}")
SYMBOLOGIES = {"code128": "20", "ean13": "13", "qr": "58"}


@router.get("/labels/barcode.svg")
def barcode(sku: str, kind: str = "code128"):
    if kind not in SYMBOLOGIES or not SKU_PATTERN.fullmatch(sku):
        raise HTTPException(status_code=422, detail="unsupported barcode request")
    result = subprocess.run(
        ["zint", "--direct", "--filetype=svg", f"--barcode={SYMBOLOGIES[kind]}", "-d", sku],
        capture_output=True,
        timeout=10,
        check=False,
    )
    if result.returncode != 0:
        raise HTTPException(status_code=500, detail="barcode rendering failed")
    return Response(content=result.stdout, media_type="image/svg+xml")
