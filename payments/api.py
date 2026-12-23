from typing import Annotated

from fastapi import FastAPI, Header
from pydantic import BaseModel, Field

from payments.store import find_by_key, save_payment

app = FastAPI(title="Payment Platform V2")


class CardPayment(BaseModel):
    card_token: str = Field(min_length=1)
    amount_in_paise: int = Field(gt=0)


class UpiPayment(BaseModel):
    upi_id: str = Field(pattern=r"^[\w.-]+@[A-Za-z]+$")
    amount_in_paise: int = Field(gt=0)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/payments/card", status_code=201)
def pay_by_card(
    payment: CardPayment,
    idempotency_key: Annotated[str, Header(min_length=1)],
):
    earlier = find_by_key(idempotency_key)
    if earlier:
        return earlier
    return save_payment("card", payment.amount_in_paise, "succeeded", idempotency_key)


@app.post("/payments/upi", status_code=202)
def pay_by_upi(
    payment: UpiPayment,
    idempotency_key: Annotated[str, Header(min_length=1)],
):
    earlier = find_by_key(idempotency_key)
    if earlier:
        return earlier
    # TODO PAY-19: call ExamplePay here once we have sandbox keys.
    return save_payment("upi", payment.amount_in_paise, "pending", idempotency_key)
