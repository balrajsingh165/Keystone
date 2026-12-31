import base64
import pickle
from flask import Flask, request

app = Flask(__name__)


@app.route("/profile")
def profile():
    blob = base64.b64decode(request.cookies["session"])
    session = pickle.loads(blob)
    return session["user"]
