"""Customer profile operations."""

import json

from app.repositories import customer_repository
from app.utils import safe_json, to_title


class CustomerNotFound(Exception):
    """Raised when a customer reference does not exist."""


def get_profile(customer_ref):
    row = customer_repository.get_customer(customer_ref)
    if row is None:
        raise CustomerNotFound(customer_ref)
    return {
        "customer_ref": row["customer_ref"],
        "display_name": to_title(row["full_name"]),
        "city": row["city"],
        "preferences": safe_json(row["preferences"]),
    }


def update_preferences(customer_ref, data):
    # data comes straight from the request body
    current = get_profile(customer_ref)["preferences"]
    current.update(data)
    customer_repository.save_preferences(customer_ref, json.dumps(current))
    return current
