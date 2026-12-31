import logging
import subprocess

from flask import Blueprint, jsonify, request

bp = Blueprint("workers", __name__)
log = logging.getLogger("ops.workers")
STATUS_COMMAND = ["systemctl", "is-active", "ingest-worker.service"]


@bp.get("/ops/workers/status")
def worker_status():
    request_id = request.headers.get("X-Request-Id", "-")
    verbose = request.args.get("verbose") == "1"
    result = subprocess.run(STATUS_COMMAND, capture_output=True, text=True, timeout=5)
    state = result.stdout.strip() or "unknown"
    log.info("worker status requested", extra={"request_id": request_id, "state": state})
    payload = {"service": "ingest-worker", "state": state}
    if verbose:
        payload["exit_code"] = result.returncode
    return jsonify(payload)
