from fastapi.testclient import TestClient

from payments.api import app

client = TestClient(app)


def pay(upi_id, key):
    return client.post(
        "/payments/upi",
        headers={"Idempotency-Key": key},
        json={"upi_id": upi_id, "amount_in_paise": 5000},
    )


def test_upi_payment_starts_as_pending():
    response = pay("customer@examplebank", "upi-ok")
    assert response.status_code == 202
    assert response.json()["status"] == "pending"


def test_wrong_upi_id_is_refused():
    assert pay("not-a-upi-id", "upi-wrong").status_code == 422
