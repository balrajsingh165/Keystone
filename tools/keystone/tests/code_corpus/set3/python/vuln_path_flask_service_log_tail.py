from pathlib import Path

from flask import Blueprint, abort, jsonify, request

bp = Blueprint("ops_logs", __name__, url_prefix="/ops")
LOG_ROOT = Path("/var/log/platform")


@bp.get("/logs/tail")
def tail_log():
    name = request.args.get("file", "gateway.log")
    count = min(int(request.args.get("lines", 100)), 1000)
    log_file = LOG_ROOT / name
    if not log_file.is_file():
        abort(404)
    with log_file.open("r", encoding="utf-8", errors="replace") as handle:
        tail = handle.readlines()[-count:]
    return jsonify({"file": name, "lines": tail})
