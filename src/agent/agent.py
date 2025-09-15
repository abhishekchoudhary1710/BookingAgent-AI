"""Core agent logic for handling travel booking conversations."""

from typing import Dict, List, Optional, Tuple
from pydantic import BaseModel

from ..clients.llm import LLMClient, TravelIntent
from ..tools.flights import FlightAPI
from ..tools.hotels import HotelAPI
from ..tools.payments import PaymentGateway
from ..tools.notifications import NotificationService
from ..utils.ranking import rank_options

class BookingAgent:
    """Main agent class for handling travel booking conversations."""

    def __init__(
        self,
        llm_client: Optional[LLMClient] = None,
        flight_api: Optional[FlightAPI] = None,
        hotel_api: Optional[HotelAPI] = None,
        payment_gateway: Optional[PaymentGateway] = None,
        notification_service: Optional[NotificationService] = None
    ):
        self.llm = llm_client or LLMClient()
        self.flight_api = flight_api or FlightAPI()
        self.hotel_api = hotel_api or HotelAPI()
        self.payment = payment_gateway or PaymentGateway()
        self.notifications = notification_service or NotificationService()
        self.current_intent: Optional[TravelIntent] = None
        self.conversation_state = "initial"

    async def process_message(self, message: str) -> Dict:
        """Process user message and return appropriate response."""
        if self.conversation_state == "initial":
            # Extract initial intent
            self.current_intent = await self.llm.extract_intent(message)
            missing_fields = await self.llm.get_missing_fields(self.current_intent)
            
            if missing_fields:
                self.conversation_state = "collecting_details"
                return {
                    "type": "question",
                    "content": await self.llm.generate_followup_question(missing_fields[0]),
                    "missing_field": missing_fields[0]
                }
            
            return await self._search_options()

        elif self.conversation_state == "collecting_details":
            # Update intent with new information
            if hasattr(self.current_intent, self.last_missing_field):
                self.current_intent = await self.llm.update_intent(
                    self.current_intent,
                    self.last_missing_field,
                    message
                )
                
            missing_fields = await self.llm.get_missing_fields(self.current_intent)
            if missing_fields:
                self.last_missing_field = missing_fields[0]
                return {
                    "type": "question",
                    "content": await self.llm.generate_followup_question(missing_fields[0]),
                    "missing_field": missing_fields[0]
                }
            
            return await self._search_options()

        elif self.conversation_state == "confirming_booking":
            if "yes" in message.lower() or "confirm" in message.lower():
                return await self._process_booking()
            else:
                self.conversation_state = "initial"
                return {
                    "type": "message",
                    "content": "Booking cancelled. How else can I help you?"
                }

    async def _search_options(self) -> Dict:
        """Search for travel options based on current intent."""
        options = {}
        
        if self.current_intent.intent_type in ["flight", "flight_and_hotel"]:
            flights = await self.flight_api.search_flights(
                origin=self.current_intent.origin,
                destination=self.current_intent.destination,
                departure_date=self.current_intent.departure_date,
                return_date=self.current_intent.return_date,
                passengers=self.current_intent.num_passengers
            )
            ranked_flights = rank_options(flights, "flight")
            options["flights"] = ranked_flights[:3]  # Top 3 options

        if self.current_intent.intent_type in ["hotel", "flight_and_hotel"]:
            hotels = await self.hotel_api.search_hotels(
                location=self.current_intent.hotel_location,
                check_in=self.current_intent.hotel_check_in,
                check_out=self.current_intent.hotel_check_out,
                guests=self.current_intent.num_passengers,
                min_rating=self.current_intent.hotel_rating,
                max_price=self.current_intent.max_price
            )
            ranked_hotels = rank_options(hotels, "hotel")
            options["hotels"] = ranked_hotels[:3]  # Top 3 options

        self.conversation_state = "confirming_booking"
        self.current_options = options

        return {
            "type": "options",
            "content": options,
            "message": "Here are the best options I found. Would you like to proceed with booking?"
        }

    async def _process_booking(self) -> Dict:
        """Process the booking with selected options."""
        try:
            # Process payment
            payment_result = await self.payment.process_payment(self.current_options)
            
            if payment_result["status"] == "success":
                # Send confirmation
                await self.notifications.send_confirmation(
                    booking_details=self.current_options,
                    payment_info=payment_result
                )
                
                self.conversation_state = "initial"
                return {
                    "type": "confirmation",
                    "content": "Booking confirmed! I've sent the confirmation details to your email."
                }
            
            return {
                "type": "error",
                "content": "There was an issue processing your payment. Please try again."
            }
            
        except Exception as e:
            return {
                "type": "error",
                "content": f"An error occurred during booking: {str(e)}"
            }


