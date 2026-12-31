import os

from flask import Flask, jsonify, request

app = Flask(__name__)
UPLOAD_DIR = "/srv/uploads/reports"


@app.route("/reports/upload", methods=["POST"])
def upload_report():
    upload = request.files["report"]
    team = request.form.get("team", "general")
    target_dir = os.path.join(UPLOAD_DIR, team)
    os.makedirs(target_dir, exist_ok=True)
    destination = os.path.join(target_dir, upload.filename)
    upload.save(destination)
    return jsonify({"stored": os.path.basename(destination)}), 201
