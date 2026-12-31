from flask import Flask, jsonify, request

app = Flask(__name__)


class PricingRule:
    def __init__(self, name, formula):
        self.name = name
        self.formula = formula

    def apply(self, base, qty):
        return eval(self.formula, {}, {"base": base, "qty": qty})


@app.route("/pricing/preview", methods=["POST"])
def preview():
    payload = request.get_json(force=True)
    rule = PricingRule(payload.get("name", "custom"), payload["formula"])
    total = rule.apply(float(payload.get("base", 0)), int(payload.get("qty", 1)))
    return jsonify({"rule": rule.name, "total": total})
