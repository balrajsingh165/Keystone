"""Response tests for GET /accounts/{account_id}. Two clients depend on this contract."""

from fastapi.testclient import TestClient


def test_get_account_returns_existing_fields(client: TestClient) -> None:
    response = client.get("/accounts/ACC-0001")
    assert response.status_code == 200
    body = response.json()
    assert body["account_id"] == "ACC-0001"
    assert body["acct_type"] == "SAV"
    assert body["status"] == "ACTIVE"
    assert body["last_statement_date"] == "30-11-2026"


def test_get_account_unknown_id_returns_404(client: TestClient) -> None:
    response = client.get("/accounts/ACC-9999")
    assert response.status_code == 404


def test_openapi_schema_keeps_published_fields(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()["components"]["schemas"]["AccountResponse"]
    for field in ("account_id", "acct_type", "status", "last_statement_date"):
        assert schema["properties"][field]["type"] == "string"
