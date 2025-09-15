"""Flight search API integration using Amadeus."""

from typing import Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel
import httpx
from dotenv import load_dotenv
import os

load_dotenv()

class FlightOffer(BaseModel):
    """Flight offer details."""
    id: str
    airline: str
    flight_number: str
    origin: str
    destination: str
    depart_time: str
    arrive_time: str
    duration_minutes: int
    stops: int
    cabin_class: str
    price_usd: float
    seats_available: int

class FlightAPI:
    """Amadeus Flight Search API client."""

    def __init__(self):
        self.api_key = os.getenv("AMADEUS_API_KEY")
        self.api_secret = os.getenv("AMADEUS_API_SECRET")
        self.base_url = "https://test.api.amadeus.com/v2"
        self.token = None

    async def _get_access_token(self) -> str:
        """Get Amadeus API access token."""
        if not self.token:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://test.api.amadeus.com/v1/security/oauth2/token",
                    data={
                        "grant_type": "client_credentials",
                        "client_id": self.api_key,
                        "client_secret": self.api_secret
                    }
                )
                response.raise_for_status()
                self.token = response.json()["access_token"]
        return self.token

    async def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: Optional[str] = None,
        passengers: int = 1,
        cabin_class: str = "ECONOMY"
    ) -> List[FlightOffer]:
        """Search for flights using Amadeus API."""
        token = await self._get_access_token()

        # Build search parameters
        params = {
            "originLocationCode": origin,
            "destinationLocationCode": destination,
            "departureDate": departure_date,
            "adults": passengers,
            "currencyCode": "USD",
            "max": 10  # Limit results
        }

        if return_date:
            params["returnDate"] = return_date

        # Map cabin class to Amadeus format
        cabin_mapping = {
            "economy": "ECONOMY",
            "business": "BUSINESS",
            "first": "FIRST"
        }
        params["travelClass"] = cabin_mapping.get(cabin_class.lower(), "ECONOMY")

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/shopping/flight-offers",
                    params=params,
                    headers={
                        "Authorization": f"Bearer {token}"
                    }
                )
                response.raise_for_status()
                data = response.json()

                # Parse and convert Amadeus response to our format
                offers = []
                for offer in data.get("data", []):
                    for itinerary in offer.get("itineraries", []):
                        segment = itinerary["segments"][0]  # Consider first segment for now
                        offers.append(FlightOffer(
                            id=offer["id"],
                            airline=segment["carrierCode"],
                            flight_number=f"{segment['carrierCode']}{segment['number']}",
                            origin=segment["departure"]["iataCode"],
                            destination=segment["arrival"]["iataCode"],
                            depart_time=segment["departure"]["at"],
                            arrive_time=segment["arrival"]["at"],
                            duration_minutes=itinerary["duration"],
                            stops=len(itinerary["segments"]) - 1,
                            cabin_class=offer["travelerPricings"][0]["fareDetailsBySegment"][0]["cabin"],
                            price_usd=float(offer["price"]["total"]),
                            seats_available=offer["numberOfBookableSeats"]
                        ))
                return offers

        except httpx.HTTPError as e:
            # In a real system, we would log this error
            print(f"Error searching flights: {str(e)}")
            # For development, use mock data if API fails
            return self._mock_flight_results(origin, destination, departure_date)

    def _mock_flight_results(self, origin: str, destination: str, date: str) -> List[FlightOffer]:
        """Generate mock flight results for development/testing."""
        return [
            FlightOffer(
                id=f"MOCK-{i}",
                airline="Mock Air",
                flight_number=f"MA{100+i}",
                origin=origin,
                destination=destination,
                depart_time=f"{date}T{6+i:02d}:00:00",
                arrive_time=f"{date}T{8+i:02d}:00:00",
                duration_minutes=120 + (i * 30),
                stops=i % 2,
                cabin_class="ECONOMY",
                price_usd=200.0 + (i * 50),
                seats_available=10 - i
            )
            for i in range(5)
        ]


