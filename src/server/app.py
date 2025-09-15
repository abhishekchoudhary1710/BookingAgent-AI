from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from src.agent.graph import LangGraphBookingAgent

app = FastAPI(title="Booking Agent API")
agent = LangGraphBookingAgent()


class SearchBody(BaseModel):
    query: str


class BookBody(BaseModel):
    target: str
    option_id: str
    email: str | None = None
    phone: str | None = None


@app.post("/v1/search")
def search(body: SearchBody):
    return agent.search(body.query)


@app.post("/v1/book")
def book(body: BookBody):
    contact = {k: v for k, v in {"email": body.email, "phone": body.phone}.items() if v}
    return agent.book(body.target, body.option_id, contact)


