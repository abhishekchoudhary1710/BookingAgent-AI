"""LLM client implementation for intent extraction and conversation handling."""

from typing import Dict, List, Optional, Union
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain.output_parsers import PydanticOutputParser
from langchain.prompts import ChatPromptTemplate
from langchain.schema import AIMessage, HumanMessage

class TravelIntent(BaseModel):
    """Schema for parsed travel intent."""
    intent_type: str = Field(
        ...,
        description="Type of travel intent: 'flight', 'hotel', or 'flight_and_hotel'"
    )
    origin: Optional[str] = Field(None, description="Departure city/airport")
    destination: Optional[str] = Field(None, description="Destination city/airport")
    departure_date: Optional[str] = Field(None, description="Departure date")
    return_date: Optional[str] = Field(None, description="Return date for round trips")
    num_passengers: Optional[int] = Field(1, description="Number of passengers")
    hotel_check_in: Optional[str] = Field(None, description="Hotel check-in date")
    hotel_check_out: Optional[str] = Field(None, description="Hotel check-out date")
    hotel_location: Optional[str] = Field(None, description="Preferred hotel location/area")
    hotel_rating: Optional[int] = Field(None, description="Minimum hotel star rating")
    max_price: Optional[float] = Field(None, description="Maximum price per night for hotel")
    preferences: Dict[str, str] = Field(
        default_factory=dict,
        description="Additional preferences like airline, room type, etc."
    )

class LLMClient:
    """Client for handling LLM interactions."""

    def __init__(self, model_name: str = "gpt-3.5-turbo", temperature: float = 0):
        self.llm = ChatOpenAI(model_name=model_name, temperature=temperature)
        self.parser = PydanticOutputParser(pydantic_object=TravelIntent)
        
        self.intent_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a travel booking assistant. Extract travel intent and details from user queries."),
            ("system", "Format instructions: {format_instructions}"),
            ("human", "{input}")
        ])

    async def extract_intent(self, query: str) -> TravelIntent:
        """Extract structured travel intent from user query."""
        prompt = self.intent_prompt.format_messages(
            input=query,
            format_instructions=self.parser.get_format_instructions()
        )
        response = await self.llm.ainvoke(prompt)
        return self.parser.parse(response.content)

    async def get_missing_fields(self, intent: TravelIntent) -> List[str]:
        """Identify required fields that are missing from the intent."""
        missing = []
        
        if intent.intent_type in ['flight', 'flight_and_hotel']:
            if not intent.origin:
                missing.append('origin')
            if not intent.destination:
                missing.append('destination')
            if not intent.departure_date:
                missing.append('departure_date')
                
        if intent.intent_type in ['hotel', 'flight_and_hotel']:
            if not intent.hotel_location:
                missing.append('hotel_location')
            if not intent.hotel_check_in:
                missing.append('hotel_check_in')
            if not intent.hotel_check_out:
                missing.append('hotel_check_out')
                
        return missing

    async def generate_followup_question(self, missing_field: str) -> str:
        """Generate a natural follow-up question for missing information."""
        field_questions = {
            'origin': "What city or airport would you like to depart from?",
            'destination': "What's your destination city or airport?",
            'departure_date': "When would you like to depart?",
            'return_date': "When would you like to return?",
            'hotel_location': "In which area would you like to stay?",
            'hotel_check_in': "What's your hotel check-in date?",
            'hotel_check_out': "What's your hotel check-out date?",
            'num_passengers': "How many passengers are traveling?",
            'hotel_rating': "Do you have a preferred minimum hotel star rating?",
            'max_price': "What's your maximum budget per night for the hotel?"
        }
        return field_questions.get(missing_field, f"Please provide the {missing_field.replace('_', ' ')}")

    async def update_intent(self, intent: TravelIntent, field: str, value: str) -> TravelIntent:
        """Update the intent with new information from user responses."""
        # Convert the intent to a dictionary for updating
        intent_dict = intent.model_dump()
        intent_dict[field] = value
        
        # Create a new intent instance with updated information
        return TravelIntent(**intent_dict)


