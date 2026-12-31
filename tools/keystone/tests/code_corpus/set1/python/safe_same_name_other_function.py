import os
from flask import Flask, request, jsonify

app = Flask(__name__)


@app.route("/echo")
def echo():
    name = request.args.get("name")
    return jsonify({"name": name})


def cleanup():
    name = "/tmp/app-cache.tmp"
    os.remove(name)
