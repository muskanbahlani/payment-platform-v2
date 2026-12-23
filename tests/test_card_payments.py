from fastapi.testclient import TestClient

from payments.api import app

client = TestClient(app)


def test_card_payment_is_saved():
    response = client.post("/payments/card", json={"card_token": "tok_test", "amount_in_paise": 5000})
    assert response.status_code == 201
    assert response.json()["amount_in_paise"] == 5000
    assert response.json()["status"] == "succeeded"


def test_amount_must_be_positive():
    response = client.post("/payments/card", json={"card_token": "tok_test", "amount_in_paise": 0})
    assert response.status_code == 422
