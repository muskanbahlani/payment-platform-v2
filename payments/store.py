"""Keeps payments in memory. The ledger tables will replace this."""

from itertools import count

_ids = count(1)
payments: dict[int, dict] = {}
_by_key: dict[str, dict] = {}


def find_by_key(idempotency_key: str) -> dict | None:
    return _by_key.get(idempotency_key)


def save_payment(method: str, amount_in_paise: int, status: str, idempotency_key: str) -> dict:
    payment = {
        "id": next(_ids),
        "method": method,
        "amount_in_paise": amount_in_paise,
        "status": status,
    }
    payments[payment["id"]] = payment
    _by_key[idempotency_key] = payment
    return payment
