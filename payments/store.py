"""Keeps payments in memory. The ledger tables will replace this."""

from itertools import count

_ids = count(1)
payments: dict[int, dict] = {}


def save_payment(method: str, amount_in_paise: int, status: str) -> dict:
    payment = {
        "id": next(_ids),
        "method": method,
        "amount_in_paise": amount_in_paise,
        "status": status,
    }
    payments[payment["id"]] = payment
    return payment
