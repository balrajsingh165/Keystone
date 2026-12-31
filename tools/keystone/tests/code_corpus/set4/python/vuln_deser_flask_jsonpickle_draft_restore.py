import jsonpickle
from flask import Flask, abort, jsonify, request

app = Flask(__name__)
DRAFTS = {}


class QuoteDraft:
    def __init__(self, customer, lines):
        self.customer = customer
        self.lines = lines

    def total(self):
        return sum(line["qty"] * line["unit_price"] for line in self.lines)


@app.post("/quotes/drafts/restore")
def restore_draft():
    body = request.get_json(silent=True) or {}
    encoded = body.get("draft")
    if not encoded:
        abort(400)
    draft = jsonpickle.decode(encoded)
    DRAFTS[body.get("slot", "default")] = draft
    return jsonify({"customer": draft.customer, "total": draft.total()})
