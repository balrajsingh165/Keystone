import subprocess
from flask import Flask, request
from werkzeug.utils import secure_filename

app = Flask(__name__)


@app.route("/convert", methods=["POST"])
def convert():
    name = secure_filename(request.form["name"])
    subprocess.run(["convert", name, "out.png"], check=True)
    return "ok"
