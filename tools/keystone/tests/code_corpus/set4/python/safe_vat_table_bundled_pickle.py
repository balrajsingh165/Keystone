import pickle
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)
TABLE_FILE = Path(__file__).parent / "data" / "vat_rates.pkl"

with open(TABLE_FILE, "rb") as fh:
    VAT_RATES = pickle.load(fh)


@app.get("/api/vat")
def vat_rate():
    country = request.args.get("country", "").upper()
    category = request.args.get("category", "standard")
    rates = VAT_RATES.get(country)
    if rates is None:
        return jsonify({"error": "unknown country"}), 404
    return jsonify({"country": country, "category": category, "rate": rates.get(category, rates["standard"])})
