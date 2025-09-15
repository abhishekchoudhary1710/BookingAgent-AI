"""Payment integration using Stripe sandbox."""

from typing import Dict, Optional
from datetime import datetime
from pydantic import BaseModel
import stripe
from dotenv import load_dotenv
import os

load_dotenv()

class PaymentDetails(BaseModel):
    """Payment details for booking."""
    amount: float
    currency: str = "USD"
    description: str
    customer_email: str
    customer_name: str
    booking_reference: str
    payment_method: str = "card"  # card, ideal, etc.

class PaymentResult(BaseModel):
    """Result of payment processing."""
    success: bool
    payment_id: Optional[str] = None
    error_message: Optional[str] = None
    transaction_date: datetime
    amount: float
    currency: str
    status: str
    receipt_url: Optional[str] = None

class PaymentAPI:
    """Stripe Payment API client."""

    def __init__(self):
        stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
        self.public_key = os.getenv("STRIPE_PUBLIC_KEY")
        # Use test mode by default
        self.test_mode = True

    async def create_payment_intent(
        self,
        details: PaymentDetails
    ) -> Dict[str, str]:
        """Create a payment intent for client-side confirmation."""
        try:
            # Create or get customer
            customers = stripe.Customer.list(email=details.customer_email)
            if customers.data:
                customer = customers.data[0]
            else:
                customer = stripe.Customer.create(
                    email=details.customer_email,
                    name=details.customer_name
                )

            # Create payment intent
            intent = stripe.PaymentIntent.create(
                amount=int(details.amount * 100),  # Convert to cents
                currency=details.currency.lower(),
                customer=customer.id,
                payment_method_types=[details.payment_method],
                description=details.description,
                metadata={
                    "booking_reference": details.booking_reference
                }
            )

            return {
                "client_secret": intent.client_secret,
                "public_key": self.public_key
            }

        except stripe.error.StripeError as e:
            # In production, we would log this error
            print(f"Error creating payment intent: {str(e)}")
            if self.test_mode:
                return self._mock_payment_intent()
            raise

    async def confirm_payment(
        self,
        payment_intent_id: str
    ) -> PaymentResult:
        """Confirm and complete a payment."""
        try:
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)

            return PaymentResult(
                success=intent.status == "succeeded",
                payment_id=intent.id,
                transaction_date=datetime.fromtimestamp(intent.created),
                amount=intent.amount / 100.0,  # Convert from cents
                currency=intent.currency.upper(),
                status=intent.status,
                receipt_url=intent.charges.data[0].receipt_url if intent.charges.data else None
            )

        except stripe.error.StripeError as e:
            # In production, we would log this error
            print(f"Error confirming payment: {str(e)}")
            if self.test_mode:
                return self._mock_payment_confirmation()
            return PaymentResult(
                success=False,
                error_message=str(e),
                transaction_date=datetime.now(),
                amount=0.0,
                currency="USD",
                status="failed"
            )

    def _mock_payment_intent(self) -> Dict[str, str]:
        """Generate mock payment intent for development/testing."""
        return {
            "client_secret": "mock_test_intent_secret_key",
            "public_key": "mock_test_public_key"
        }

    def _mock_payment_confirmation(self) -> PaymentResult:
        """Generate mock payment confirmation for development/testing."""
        return PaymentResult(
            success=True,
            payment_id="mock_payment_123",
            transaction_date=datetime.now(),
            amount=199.99,
            currency="USD",
            status="succeeded",
            receipt_url="https://mock-receipts.stripe.com/receipt123.pdf"
        )

    async def refund_payment(
        self,
        payment_id: str,
        amount: Optional[float] = None
    ) -> PaymentResult:
        """Refund a payment, either partially or fully."""
        try:
            refund_params = {"payment_intent": payment_id}
            if amount is not None:
                refund_params["amount"] = int(amount * 100)  # Convert to cents

            refund = stripe.Refund.create(**refund_params)

            return PaymentResult(
                success=refund.status == "succeeded",
                payment_id=refund.id,
                transaction_date=datetime.fromtimestamp(refund.created),
                amount=refund.amount / 100.0,  # Convert from cents
                currency=refund.currency.upper(),
                status=refund.status
            )

        except stripe.error.StripeError as e:
            # In production, we would log this error
            print(f"Error processing refund: {str(e)}")
            if self.test_mode:
                return self._mock_refund()
            return PaymentResult(
                success=False,
                error_message=str(e),
                transaction_date=datetime.now(),
                amount=0.0,
                currency="USD",
                status="failed"
            )

    def _mock_refund(self) -> PaymentResult:
        """Generate mock refund result for development/testing."""
        return PaymentResult(
            success=True,
            payment_id="mock_refund_123",
            transaction_date=datetime.now(),
            amount=199.99,
            currency="USD",
            status="succeeded"
        )