"""KYC status lookups against the KYC status service."""

import requests

from app.core.settings import get_settings


def get_kyc_status(customer_ref: str) -> str:
    """Return the KYC status (for example VERIFIED or PENDING) for a customer."""
    settings = get_settings()
    headers = {}
    if settings.kyc_api_token is not None:
        headers["Authorization"] = f"Bearer {settings.kyc_api_token.get_secret_value()}"
    print("calling kyc for", customer_ref)
    response = requests.get(f"{settings.kyc_url}/kyc/{customer_ref}/status", headers=headers)
    response.raise_for_status()
    return response.json()["status"]
