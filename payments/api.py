from fastapi import FastAPI
from pydantic import BaseModel, Field

from payments.store import save_payment

app = FastAPI(title="Payment Platform V2")


class CardPayment(BaseModel):
    card_token: str = Field(min_length=1)
    amount_in_paise: int = Field(gt=0)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/payments/card", status_code=201)
def pay_by_card(payment: CardPayment):
    return save_payment("card", payment.amount_in_paise, "succeeded")
