import subprocess
from flask import Flask, request

app = Flask(__name__)


def run_report(kind):
    command = "report-tool --kind " + kind
    return subprocess.check_output(command, shell=True)


@app.route("/report", methods=["POST"])
def report():
    return run_report(request.form["kind"])
