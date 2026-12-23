"""Receives payment status messages from the UPI provider."""

import hashlib
import hmac
import json
import os
from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Request

router = APIRouter()
messages: list[dict] = []


def is_signature_valid(body: bytes, signature: str, secret: str) -> bool:
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected.encode(), signature.encode())


@router.post("/webhooks/upi")
async def receive_upi_message(request: Request, x_signature: Annotated[str, Header()]):
    secret = os.environ.get("UPI_WEBHOOK_SECRET")
    if not secret:
        raise HTTPException(503, "Webhook secret is not set")
    body = await request.body()
    if not is_signature_valid(body, x_signature, secret):
        raise HTTPException(401, "Wrong signature")
    try:
        message = json.loads(body)
    except ValueError:
        raise HTTPException(400, "Message is not valid JSON") from None
    messages.append(message)
    return {"received": True}
