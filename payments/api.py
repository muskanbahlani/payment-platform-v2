import logging
from typing import Annotated

from fastapi import FastAPI, Header
from pydantic import BaseModel, Field

from payments.store import find_by_key, save_payment

logger = logging.getLogger("payments")

app = FastAPI(title="Payment Platform V2")


class CardPayment(BaseModel):
    card_token: str = Field(min_length=1)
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
        logger.info("Payment %s returned again for a repeated key", earlier["id"])
        return earlier
    saved = save_payment("card", payment.amount_in_paise, "succeeded", idempotency_key)
    logger.info("Payment %s saved", saved["id"])
    return saved
