from __future__ import annotations

from typing import Iterable, List


def rank_flights(options: Iterable[dict], preference: str) -> List[dict]:
    items = list(options)
    if preference == "shortest":
        items.sort(key=lambda x: (x.get("duration_minutes", 0), x.get("price_usd", 0)))
    elif preference == "best":
        items.sort(key=lambda x: (x.get("price_usd", 0) * 0.6 + x.get("duration_minutes", 0) * 0.4))
    else:
        items.sort(key=lambda x: (x.get("price_usd", 0), x.get("duration_minutes", 0)))
    return items


def rank_hotels(options: Iterable[dict], preference: str) -> List[dict]:
    items = list(options)
    if preference == "cheapest":
        items.sort(key=lambda x: x.get("price_per_night_usd", 0))
    else:  # best
        items.sort(key=lambda x: (-x.get("rating", 0.0), -x.get("stars", 0), x.get("price_per_night_usd", 0)))
    return items


def top_n(options: Iterable[dict], n: int = 3) -> List[dict]:
    return list(options)[:n]


