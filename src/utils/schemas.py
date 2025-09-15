from __future__ import annotations

from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class Passenger(BaseModel):
    adults: int = Field(ge=1, default=1)
    children: int = Field(ge=0, default=0)
    infants: int = Field(ge=0, default=0)


class FlightSearch(BaseModel):
    origin: Optional[str] = None
    destination: Optional[str] = None
    departure_date: Optional[str] = None  # ISO date
    return_date: Optional[str] = None  # ISO date
    cabin_class: Literal["economy", "business", "first"] | None = None
    passengers: Passenger = Field(default_factory=Passenger)
    preference: Literal["cheapest", "shortest", "best"] = "cheapest"


class HotelSearch(BaseModel):
    city: Optional[str] = None
    check_in: Optional[str] = None   # ISO date
    check_out: Optional[str] = None  # ISO date
    star_rating: Optional[int] = Field(default=None, ge=1, le=5)
    budget_per_night: Optional[float] = None
    guests: int = 1
    rooms: int = 1
    preference: Literal["cheapest", "best"] = "best"


class SearchIntent(BaseModel):
    type: Literal["flight", "hotel", "both"]
    flight: Optional[FlightSearch] = None
    hotel: Optional[HotelSearch] = None


class FlightOption(BaseModel):
    id: str
    airline: str
    price_usd: float
    duration_minutes: int
    depart_time: str
    arrive_time: str
    cabin_class: str


class HotelOption(BaseModel):
    id: str
    name: str
    price_per_night_usd: float
    stars: int
    rating: float
    location: str


class FlightSearchResponse(BaseModel):
    options: List[FlightOption]


class HotelSearchResponse(BaseModel):
    options: List[HotelOption]


class BookingRequest(BaseModel):
    target: Literal["flight", "hotel"]
    option_id: str
    user_email: Optional[str] = None
    user_phone: Optional[str] = None


class BookingConfirmation(BaseModel):
    confirmation_id: str
    message: str
    details: dict


