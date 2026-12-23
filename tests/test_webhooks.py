import hashlib
import hmac

import pytest
from fastapi.testclient import TestClient

from payments.api import app
from payments.webhooks import messages

client = TestClient(app)
SECRET = "test-only-secret"


@pytest.fixture(autouse=True)
def webhook_secret(monkeypatch):
    monkeypatch.setenv("UPI_WEBHOOK_SECRET", SECRET)
    messages.clear()


def send(body: bytes, signature: str | None = None):
    signature = signature or hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()
    return client.post("/webhooks/upi", content=body, headers={"X-Signature": signature})


def test_signed_message_is_saved():
    assert send(b'{"payment_id": 1, "status": "succeeded"}').status_code == 200
    assert messages == [{"payment_id": 1, "status": "succeeded"}]


def test_wrong_signature_is_refused():
    assert send(b'{"payment_id": 1}', signature="wrong").status_code == 401
    assert messages == []


def test_broken_json_is_refused():
    assert send(b"not json").status_code == 400
