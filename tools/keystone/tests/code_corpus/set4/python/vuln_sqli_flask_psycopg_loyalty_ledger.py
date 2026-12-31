import os

import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)


def get_conn():
    return psycopg2.connect(os.environ["LEDGER_DSN"])


def find_ledger_entries(conn, member_ref, since):
    sql = (
        "SELECT id, points, reason, posted_at FROM loyalty_ledger "
        "WHERE member_ref = '%s' AND posted_at >= '%s' ORDER BY posted_at DESC"
        % (member_ref, since)
    )
    with conn.cursor() as cur:
        cur.execute(sql)
        return cur.fetchall()


@app.route("/api/loyalty/ledger")
def ledger():
    member_ref = request.args.get("member", "")
    since = request.args.get("since", "1970-01-01")
    conn = get_conn()
    try:
        rows = find_ledger_entries(conn, member_ref, since)
    finally:
        conn.close()
    return jsonify([{"id": r[0], "points": r[1], "reason": r[2], "posted_at": r[3].isoformat()} for r in rows])
