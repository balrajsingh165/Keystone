import requests
from flask import Flask, request

app = Flask(__name__)
API = "https://orders.internal.example"


@app.route("/order")
def order():
    order_id = int(request.args["id"])
    response = requests.get(f"{API}/orders/{order_id}", timeout=5)
    return response.text
