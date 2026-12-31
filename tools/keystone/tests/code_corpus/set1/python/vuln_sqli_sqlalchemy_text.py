from flask import Flask, request, jsonify
from sqlalchemy import text

from .db import db

app = Flask(__name__)


@app.route("/items")
def items():
    sort = request.args.get("sort", "id")
    statement = text("SELECT id, title FROM items ORDER BY " + sort)
    rows = db.session.execute(statement)
    return jsonify([dict(r) for r in rows])
