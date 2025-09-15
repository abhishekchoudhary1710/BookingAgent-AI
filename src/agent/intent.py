"""Intent parsing module for travel-related queries."""

from typing import Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

class FlightIntent(BaseModel):
    """Flight booking intent details."""
    origin: str = Field(..., description="Departure city or airport")
    destination: str = Field(..., description="Destination city or airport")
    departure_date: str = Field(..., description="Departure date in YYYY-MM-DD format")
    return_date: Optional[str] = Field(None, description="Return date for round trips")
    cabin_class: Optional[str] = Field("economy", description="Cabin class preference")
    num_passengers: int = Field(1, description="Number of passengers")
    preference: Optional[str] = Field(None, description="Sorting preference (price/duration/best)")

class HotelIntent(BaseModel):
    """Hotel booking intent details."""
    city: str = Field(..., description="City where hotel is located")
    check_in: str = Field(..., description="Check-in date in YYYY-MM-DD format")
    check_out: str = Field(..., description="Check-out date in YYYY-MM-DD format")
    guests: int = Field(1, description="Number of guests")
    min_rating: Optional[float] = Field(None, description="Minimum hotel rating")
    max_price: Optional[float] = Field(None, description="Maximum price per night")
    preference: Optional[str] = Field(None, description="Sorting preference (price/rating/location)")

class BookingIntent(BaseModel):
    """Combined booking intent."""
    type: str = Field(..., description="Type of booking: flight, hotel, or flight_and_hotel")
    flight: Optional[FlightIntent] = None
    hotel: Optional[HotelIntent] = None

class ParsedIntent(BaseModel):
    """Result of intent parsing."""
    intent: Optional[BookingIntent] = None
    missing: List[str] = Field(default_factory=list)
    confidence: float = Field(0.0, ge=0.0, le=1.0)

def validate_date(date_str: str) -> bool:
    """Validate date string format and ensure it's not in the past."""
    try:
        date = datetime.strptime(date_str, "%Y-%m-%d").date()
        return date >= datetime.now().date()
    except ValueError:
        return False

def validate_dates(check_in: str, check_out: str) -> bool:
    """Validate that check-out is after check-in."""
    try:
        in_date = datetime.strptime(check_in, "%Y-%m-%d").date()
        out_date = datetime.strptime(check_out, "%Y-%m-%d").date()
        return out_date > in_date
    except ValueError:
        return False

def extract_price(text: str) -> Optional[float]:
    """Extract price information from text."""
    import re
    price_pattern = r'\$?(\d+(?:\.\d{2})?)'  # Matches $X or $X.XX
    match = re.search(price_pattern, text)
    return float(match.group(1)) if match else None

def extract_rating(text: str) -> Optional[float]:
    """Extract rating information from text."""
    import re
    rating_pattern = r'(\d+(?:\.\d)?)[★⭐\s]*(?:star|stars)?'  # Matches X or X.X followed by star/stars
    match = re.search(rating_pattern, text.lower())
    return float(match.group(1)) if match else None

def parse_intent(query: str) -> ParsedIntent:
    """Parse user query into structured booking intent.
    
    This is a placeholder implementation. In a real system, this would use
    a trained NLP model or LLM to extract intent and entities.
    """
    query = query.lower()
    intent = None
    missing = []
    
    # Determine booking type
    if "flight" in query and "hotel" in query:
        intent_type = "flight_and_hotel"
    elif "flight" in query:
        intent_type = "flight"
    elif "hotel" in query:
        intent_type = "hotel"
    else:
        return ParsedIntent(missing=["booking_type"])
    
    # Initialize booking intent
    intent = BookingIntent(type=intent_type)
    
    # Extract flight details if needed
    if intent_type in ["flight", "flight_and_hotel"]:
        flight_intent = FlightIntent(
            origin="",  # These would be extracted by NLP/LLM
            destination="",
            departure_date=""
        )
        intent.flight = flight_intent
        missing.extend(["flight.origin", "flight.destination", "flight.departure_date"])
    
    # Extract hotel details if needed
    if intent_type in ["hotel", "flight_and_hotel"]:
        hotel_intent = HotelIntent(
            city="",  # These would be extracted by NLP/LLM
            check_in="",
            check_out=""
        )
        intent.hotel = hotel_intent
        missing.extend(["hotel.city", "hotel.check_in", "hotel.check_out"])
        
        # Extract optional hotel preferences
        hotel_intent.max_price = extract_price(query)
        hotel_intent.min_rating = extract_rating(query)
    
    return ParsedIntent(
        intent=intent,
        missing=missing,
        confidence=0.8  # This would be provided by the NLP/LLM model
    )


