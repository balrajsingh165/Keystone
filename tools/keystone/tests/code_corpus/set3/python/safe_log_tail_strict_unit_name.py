import re
from pathlib import Path

from flask import Blueprint, abort, jsonify, request

bp = Blueprint("unit_logs", __name__, url_prefix="/ops")
LOG_ROOT = Path("/var/log/platform")
UNIT_NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,39}")


@bp.get("/logs/unit")
def tail_unit_log():
    unit = request.args.get("unit", "")
    if not UNIT_NAME.fullmatch(unit):
        abort(400, "unknown unit")
    count = min(int(request.args.get("lines", 100)), 1000)
    log_file = LOG_ROOT / f"{unit}.log"
    if not log_file.is_file():
        abort(404)
    with log_file.open("r", encoding="utf-8", errors="replace") as handle:
        tail = handle.readlines()[-count:]
    return jsonify({"unit": unit, "lines": tail})
