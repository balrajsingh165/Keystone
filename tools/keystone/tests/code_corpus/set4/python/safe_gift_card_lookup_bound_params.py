import os

import psycopg2
import psycopg2.extras
from flask import Flask, jsonify, request

app = Flask(__name__)


def search_gift_cards(conn, holder, status):
    query = """
        SELECT code_suffix, balance_cents, status
        FROM gift_cards
        WHERE holder_name ILIKE %s AND status = %s
        ORDER BY issued_at DESC
        LIMIT 50
    """
    with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute(query, ("%" + holder + "%", status))
        return cur.fetchall()


@app.route("/admin/gift-cards")
def gift_cards():
    holder = request.args.get("holder", "")
    status = request.args.get("status", "active")
    with psycopg2.connect(os.environ["CARDS_DSN"]) as conn:
        return jsonify(search_gift_cards(conn, holder, status))
