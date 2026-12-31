import requests
from flask import Blueprint, jsonify, request

bp = Blueprint("webhooks", __name__, url_prefix="/api/webhooks")

SAMPLE_EVENT = {"type": "order.created", "data": {"order_id": 1001, "total": "49.90"}}


class WebhookTester:
    def __init__(self, timeout=5):
        self.timeout = timeout

    def deliver(self, endpoint, signature):
        headers = {"X-Signature": signature, "Content-Type": "application/json"}
        resp = requests.post(endpoint, json=SAMPLE_EVENT, headers=headers, timeout=self.timeout)
        return {"status": resp.status_code, "body": resp.text[:500]}


@bp.route("/test", methods=["POST"])
def send_test_event():
    payload = request.get_json(force=True)
    tester = WebhookTester()
    result = tester.deliver(payload["target_url"], payload.get("signature", ""))
    return jsonify(result)
