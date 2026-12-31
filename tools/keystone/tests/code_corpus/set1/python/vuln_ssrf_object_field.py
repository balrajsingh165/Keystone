import requests
from flask import request


class WebhookTester:
    def __init__(self):
        self.url = None

    def load(self):
        self.url = request.json["callback_url"]

    def fire(self):
        return requests.post(self.url, json={"ping": True}, timeout=5)
