"""Ranking system for flight and hotel search results."""

from typing import List, Dict, Union, Optional
from dataclasses import dataclass
from src.tools.flights import FlightOffer
from src.tools.hotels import HotelOffer

@dataclass
class RankingWeights:
    """Weights for different ranking criteria."""
    price_weight: float = 0.4
    rating_weight: float = 0.3
    duration_weight: float = 0.2  # For flights
    stops_weight: float = 0.1     # For flights
    stars_weight: float = 0.2     # For hotels
    location_weight: float = 0.1   # For hotels

class RankingSystem:
    """Ranking system for travel options."""

    def __init__(self, weights: Optional[RankingWeights] = None):
        self.weights = weights or RankingWeights()

    def rank_flights(
        self,
        offers: List[FlightOffer],
        preferences: Optional[Dict[str, float]] = None
    ) -> List[FlightOffer]:
        """Rank flight offers based on multiple criteria."""
        if not offers:
            return []

        # Normalize values for scoring
        max_price = max(offer.price_usd for offer in offers)
        max_duration = max(offer.duration_minutes for offer in offers)
        max_stops = max(offer.stops for offer in offers)

        # Calculate scores for each offer
        scored_offers = []
        for offer in offers:
            # Price score (lower is better)
            price_score = 1 - (offer.price_usd / max_price)

            # Duration score (lower is better)
            duration_score = 1 - (offer.duration_minutes / max_duration)

            # Stops score (lower is better)
            stops_score = 1 - (offer.stops / max_stops if max_stops > 0 else 0)

            # Calculate weighted score
            weights = preferences or self.weights
            total_score = (
                price_score * weights.price_weight +
                duration_score * weights.duration_weight +
                stops_score * weights.stops_weight
            )

            scored_offers.append((offer, total_score))

        # Sort by score (highest first) and return offers
        return [offer for offer, score in sorted(scored_offers, key=lambda x: x[1], reverse=True)]

    def rank_hotels(
        self,
        offers: List[HotelOffer],
        preferences: Optional[Dict[str, float]] = None
    ) -> List[HotelOffer]:
        """Rank hotel offers based on multiple criteria."""
        if not offers:
            return []

        # Normalize values for scoring
        max_price = max(offer.price_per_night_usd for offer in offers)
        max_rating = max(offer.rating for offer in offers)
        max_stars = max(offer.stars for offer in offers)

        # Calculate scores for each offer
        scored_offers = []
        for offer in offers:
            # Price score (lower is better)
            price_score = 1 - (offer.price_per_night_usd / max_price)

            # Rating score (higher is better)
            rating_score = offer.rating / max_rating if max_rating > 0 else 0

            # Stars score (higher is better)
            stars_score = offer.stars / max_stars if max_stars > 0 else 0

            # Calculate weighted score
            weights = preferences or self.weights
            total_score = (
                price_score * weights.price_weight +
                rating_score * weights.rating_weight +
                stars_score * weights.stars_weight
            )

            scored_offers.append((offer, total_score))

        # Sort by score (highest first) and return offers
        return [offer for offer, score in sorted(scored_offers, key=lambda x: x[1], reverse=True)]

    def adjust_weights(
        self,
        price_sensitivity: Optional[float] = None,
        quality_preference: Optional[float] = None,
        speed_preference: Optional[float] = None
    ) -> RankingWeights:
        """Adjust ranking weights based on user preferences."""
        weights = RankingWeights()

        if price_sensitivity is not None:  # 0.0 to 1.0
            # Increase price weight for price-sensitive users
            weights.price_weight = 0.3 + (price_sensitivity * 0.4)
            # Decrease other weights proportionally
            factor = (1.0 - weights.price_weight) / 0.7
            weights.rating_weight *= factor
            weights.duration_weight *= factor
            weights.stops_weight *= factor

        if quality_preference is not None:  # 0.0 to 1.0
            # Increase rating/stars weight for quality-focused users
            weights.rating_weight = 0.2 + (quality_preference * 0.3)
            weights.stars_weight = 0.1 + (quality_preference * 0.2)

        if speed_preference is not None:  # 0.0 to 1.0, flights only
            # Increase duration and stops weights for speed-focused users
            weights.duration_weight = 0.1 + (speed_preference * 0.3)
            weights.stops_weight = 0.05 + (speed_preference * 0.15)

        return weights

    def get_top_options(
        self,
        offers: Union[List[FlightOffer], List[HotelOffer]],
        limit: int = 3,
        preferences: Optional[Dict[str, float]] = None
    ) -> Union[List[FlightOffer], List[HotelOffer]]:
        """Get top N ranked options."""
        if not offers:
            return []

        if isinstance(offers[0], FlightOffer):
            ranked = self.rank_flights(offers, preferences)
        else:
            ranked = self.rank_hotels(offers, preferences)

        return ranked[:limit]