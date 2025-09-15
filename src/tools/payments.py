from __future__ import annotations

import uuid
from pydantic import BaseModel


class PaymentRequest(BaseModel):
    amount_usd: float
    method: str = "card"


class PaymentResponse(BaseModel):
    success: bool
    transaction_id: str | None
    message: str


def process_payment(req: PaymentRequest) -> PaymentResponse:
    # Mock payment: approve if amount <= 5000
    if req.amount_usd <= 5000:
        return PaymentResponse(success=True, transaction_id=str(uuid.uuid4()), message="Approved")
    return PaymentResponse(success=False, transaction_id=None, message="Declined: amount limit")


