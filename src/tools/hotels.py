"""Hotel search API integration using Booking.com."""

from typing import Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel
import httpx
from dotenv import load_dotenv
import os

load_dotenv()

class HotelOffer(BaseModel):
    """Hotel offer details."""
    id: str
    name: str
    location: str
    rating: float
    stars: int
    price_per_night_usd: float
    total_price_usd: float
    check_in: str
    check_out: str
    room_type: str
    amenities: List[str]
    cancellation_policy: str
    available_rooms: int
    image_url: Optional[str] = None

class HotelAPI:
    """Booking.com Hotel Search API client."""

    def __init__(self):
        self.api_key = os.getenv("BOOKING_API_KEY")
        self.base_url = "https://booking-com.p.rapidapi.com/v2"

    async def search_hotels(
        self,
        location: str,
        check_in: str,
        check_out: str,
        guests: int = 2,
        rooms: int = 1,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        min_rating: Optional[float] = None,
        stars: Optional[int] = None
    ) -> List[HotelOffer]:
        """Search for hotels using Booking.com API."""
        try:
            # First get location ID
            location_id = await self._get_location_id(location)
            
            # Build search parameters
            params = {
                "location_id": location_id,
                "checkin_date": check_in,
                "checkout_date": check_out,
                "adults_number": guests,
                "room_number": rooms,
                "currency": "USD",
                "units": "metric",
                "order_by": "popularity"
            }

            if min_price:
                params["min_price"] = min_price
            if max_price:
                params["max_price"] = max_price
            if min_rating:
                params["min_rating"] = min_rating
            if stars:
                params["class"] = stars

            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/hotels/search",
                    params=params,
                    headers={
                        "X-RapidAPI-Key": self.api_key,
                        "X-RapidAPI-Host": "booking-com.p.rapidapi.com"
                    }
                )
                response.raise_for_status()
                data = response.json()

                # Parse and convert Booking.com response to our format
                offers = []
                for hotel in data.get("results", []):
                    offers.append(HotelOffer(
                        id=str(hotel["hotel_id"]),
                        name=hotel["hotel_name"],
                        location=hotel["address"],
                        rating=float(hotel.get("review_score", 0.0)),
                        stars=int(hotel.get("class", 0)),
                        price_per_night_usd=float(hotel["price_breakdown"]["gross_price"]),
                        total_price_usd=float(hotel["price_breakdown"]["gross_price"]) * \
                            (datetime.strptime(check_out, "%Y-%m-%d") - \
                             datetime.strptime(check_in, "%Y-%m-%d")).days,
                        check_in=check_in,
                        check_out=check_out,
                        room_type=hotel["room_type"],
                        amenities=hotel.get("facilities", []),
                        cancellation_policy=hotel.get("cancellation_policy", "Not specified"),
                        available_rooms=hotel.get("rooms_available", 1),
                        image_url=hotel.get("main_photo_url")
                    ))
                return offers

        except httpx.HTTPError as e:
            # In a real system, we would log this error
            print(f"Error searching hotels: {str(e)}")
            # For development, use mock data if API fails
            return self._mock_hotel_results(location, check_in, check_out)

    async def _get_location_id(self, location: str) -> str:
        """Get location ID from location name."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/locations",
                    params={
                        "name": location,
                        "locale": "en-us"
                    },
                    headers={
                        "X-RapidAPI-Key": self.api_key,
                        "X-RapidAPI-Host": "booking-com.p.rapidapi.com"
                    }
                )
                response.raise_for_status()
                data = response.json()
                return data[0]["dest_id"]
        except (httpx.HTTPError, IndexError, KeyError):
            # Return a mock location ID for development
            return "mock_location_id"

    def _mock_hotel_results(self, location: str, check_in: str, check_out: str) -> List[HotelOffer]:
        """Generate mock hotel results for development/testing."""
        nights = (datetime.strptime(check_out, "%Y-%m-%d") - \
                 datetime.strptime(check_in, "%Y-%m-%d")).days
        return [
            HotelOffer(
                id=f"MOCK-H{i}",
                name=f"Mock Hotel {i+1}",
                location=f"{location} City Center",
                rating=4.0 + (i * 0.2),
                stars=3 + (i % 3),
                price_per_night_usd=100.0 + (i * 25),
                total_price_usd=(100.0 + (i * 25)) * nights,
                check_in=check_in,
                check_out=check_out,
                room_type=["Standard", "Deluxe", "Suite"][i % 3],
                amenities=["WiFi", "Pool", "Gym", "Restaurant"][:(i+2)],
                cancellation_policy="Free cancellation before check-in",
                available_rooms=5 - (i % 3),
                image_url=f"https://mock-hotel-images.com/hotel{i}.jpg"
            )
            for i in range(5)
        ]


