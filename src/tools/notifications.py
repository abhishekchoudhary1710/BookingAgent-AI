"""Notification system for booking confirmations using email and SMS."""

from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from twilio.rest import Client
from dotenv import load_dotenv
import os

load_dotenv()

class ContactDetails(BaseModel):
    """Contact details for notifications."""
    email: EmailStr
    phone: Optional[str] = None
    name: str

class BookingDetails(BaseModel):
    """Booking details for notification content."""
    booking_reference: str
    booking_type: str  # 'flight' or 'hotel'
    total_amount: float
    currency: str
    booking_date: datetime
    itinerary: List[str]  # List of important details
    payment_status: str
    special_instructions: Optional[str] = None

class NotificationResult(BaseModel):
    """Result of notification sending."""
    success: bool
    channel: str  # 'email' or 'sms'
    sent_at: datetime
    error_message: Optional[str] = None

class NotificationSystem:
    """Email and SMS notification system."""

    def __init__(self):
        # Email configuration
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_username = os.getenv("SMTP_USERNAME")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.from_email = os.getenv("FROM_EMAIL")

        # SMS configuration (Twilio)
        self.twilio_account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.twilio_auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.twilio_from_number = os.getenv("TWILIO_FROM_NUMBER")

        # Use test mode by default
        self.test_mode = True

    async def send_booking_confirmation(
        self,
        contact: ContactDetails,
        booking: BookingDetails
    ) -> List[NotificationResult]:
        """Send booking confirmation via email and optionally SMS."""
        results = []

        # Always send email
        email_result = await self.send_email_confirmation(contact, booking)
        results.append(email_result)

        # Send SMS if phone number is provided
        if contact.phone:
            sms_result = await self.send_sms_confirmation(contact, booking)
            results.append(sms_result)

        return results

    async def send_email_confirmation(
        self,
        contact: ContactDetails,
        booking: BookingDetails
    ) -> NotificationResult:
        """Send booking confirmation email."""
        try:
            if self.test_mode:
                return self._mock_notification("email")

            # Create message
            msg = MIMEMultipart()
            msg["From"] = self.from_email
            msg["To"] = contact.email
            msg["Subject"] = f"Booking Confirmation - {booking.booking_reference}"

            # Create email body
            body = self._create_email_body(contact, booking)
            msg.attach(MIMEText(body, "html"))

            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)

            return NotificationResult(
                success=True,
                channel="email",
                sent_at=datetime.now()
            )

        except Exception as e:
            return NotificationResult(
                success=False,
                channel="email",
                sent_at=datetime.now(),
                error_message=str(e)
            )

    async def send_sms_confirmation(
        self,
        contact: ContactDetails,
        booking: BookingDetails
    ) -> NotificationResult:
        """Send booking confirmation SMS."""
        try:
            if self.test_mode:
                return self._mock_notification("sms")

            client = Client(self.twilio_account_sid, self.twilio_auth_token)

            # Create SMS message
            message = self._create_sms_message(booking)

            # Send SMS
            client.messages.create(
                body=message,
                from_=self.twilio_from_number,
                to=contact.phone
            )

            return NotificationResult(
                success=True,
                channel="sms",
                sent_at=datetime.now()
            )

        except Exception as e:
            return NotificationResult(
                success=False,
                channel="sms",
                sent_at=datetime.now(),
                error_message=str(e)
            )

    def _create_email_body(self, contact: ContactDetails, booking: BookingDetails) -> str:
        """Create HTML email body for booking confirmation."""
        return f"""
        <html>
            <body>
                <h2>Booking Confirmation</h2>
                <p>Dear {contact.name},</p>
                <p>Thank you for your booking. Here are your booking details:</p>
                
                <h3>Booking Information</h3>
                <ul>
                    <li>Booking Reference: {booking.booking_reference}</li>
                    <li>Booking Type: {booking.booking_type.title()}</li>
                    <li>Total Amount: {booking.currency} {booking.total_amount:.2f}</li>
                    <li>Booking Date: {booking.booking_date.strftime('%Y-%m-%d %H:%M')}</li>
                    <li>Payment Status: {booking.payment_status}</li>
                </ul>

                <h3>Itinerary Details</h3>
                <ul>
                    {''.join(f'<li>{detail}</li>' for detail in booking.itinerary)}
                </ul>

                {f'<p><strong>Special Instructions:</strong> {booking.special_instructions}</p>' if booking.special_instructions else ''}

                <p>For any questions or changes to your booking, please contact our customer service.</p>

                <p>Best regards,<br>Your Travel Booking Team</p>
            </body>
        </html>
        """

    def _create_sms_message(self, booking: BookingDetails) -> str:
        """Create SMS message for booking confirmation."""
        return (
            f"Booking Confirmed - Ref: {booking.booking_reference}\n"
            f"Type: {booking.booking_type.title()}\n"
            f"Amount: {booking.currency} {booking.total_amount:.2f}\n"
            f"Status: {booking.payment_status}\n"
            "Check your email for details."
        )

    def _mock_notification(self, channel: str) -> NotificationResult:
        """Generate mock notification result for development/testing."""
        return NotificationResult(
            success=True,
            channel=channel,
            sent_at=datetime.now()
        )


