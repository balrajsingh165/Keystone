import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)


@app.route("/users")
def users():
    name = request.args.get("name")
    query = "SELECT id, email FROM users WHERE name = '" + name + "'"
    cur = sqlite3.connect("app.db").cursor()
    cur.execute(query)
    return jsonify(cur.fetchall())
