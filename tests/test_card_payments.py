from fastapi.testclient import TestClient

from payments.api import app

client = TestClient(app)


def pay(key, amount=5000):
    return client.post(
        "/payments/card",
        headers={"Idempotency-Key": key},
        json={"card_token": "tok_test", "amount_in_paise": amount},
    )


def test_card_payment_is_saved():
    response = pay("saved")
    assert response.status_code == 201
    assert response.json()["amount_in_paise"] == 5000
    assert response.json()["status"] == "succeeded"


def test_amount_must_be_positive():
    response = pay("zero", amount=0)
    assert response.status_code == 422


def test_same_key_charges_only_once():
    first = pay("same-key")
    second = pay("same-key")
    assert first.json()["id"] == second.json()["id"]
