"""LangGraph-based conversation flow implementation."""

from typing import Annotated, Dict, List, Optional, Sequence, TypedDict
from langgraph.graph import END, Graph
from langgraph.prebuilt import ToolExecutor
from langchain.schema import AIMessage, HumanMessage

from .agent import BookingAgent

class AgentState(TypedDict):
    """State maintained between agent steps."""
    messages: Annotated[Sequence[HumanMessage | AIMessage], "Chat message history"]
    current_intent: Optional[Dict]
    missing_fields: List[str]
    options: Optional[Dict]
    booking_status: Optional[Dict]

def create_agent_graph() -> Graph:
    """Create the LangGraph conversation flow."""
    
    # Initialize booking agent
    agent = BookingAgent()
    
    # Define state transitions
    def should_collect_details(state: AgentState) -> str:
        """Determine if we need to collect more details."""
        if state["missing_fields"]:
            return "collect_details"
        return "search"

    def should_confirm_booking(state: AgentState) -> str:
        """Determine if we should proceed with booking."""
        if not state["options"]:
            return "end"
        return "confirm"

    # Define graph nodes
    async def parse_intent(state: AgentState) -> AgentState:
        """Extract intent from user message."""
        message = state["messages"][-1].content
        intent = await agent.llm.extract_intent(message)
        missing = await agent.llm.get_missing_fields(intent)
        
        return {
            **state,
            "current_intent": intent.model_dump(),
            "missing_fields": missing
        }

    async def collect_details(state: AgentState) -> AgentState:
        """Collect missing information from user."""
        message = state["messages"][-1].content
        intent = state["current_intent"]
        field = state["missing_fields"][0]
        
        # Update intent with new information
        updated_intent = await agent.llm.update_intent(
            intent,
            field,
            message
        )
        
        # Check remaining missing fields
        missing = await agent.llm.get_missing_fields(updated_intent)
        
        return {
            **state,
            "current_intent": updated_intent.model_dump(),
            "missing_fields": missing,
            "messages": [
                *state["messages"],
                AIMessage(content=await agent.llm.generate_followup_question(missing[0]) if missing else "")
            ]
        }

    async def search_options(state: AgentState) -> AgentState:
        """Search for travel options."""
        options = await agent._search_options()
        
        return {
            **state,
            "options": options["content"],
            "messages": [
                *state["messages"],
                AIMessage(content=options["message"])
            ]
        }

    async def confirm_booking(state: AgentState) -> AgentState:
        """Process booking confirmation."""
        message = state["messages"][-1].content
        
        if "yes" in message.lower() or "confirm" in message.lower():
            booking_result = await agent._process_booking()
            return {
                **state,
                "booking_status": booking_result,
                "messages": [
                    *state["messages"],
                    AIMessage(content=booking_result["content"])
                ]
            }
        
        return {
            **state,
            "messages": [
                *state["messages"],
                AIMessage(content="Booking cancelled. How else can I help you?")
            ]
        }

    # Create the graph
    workflow = Graph()

    # Add nodes
    workflow.add_node("parse", parse_intent)
    workflow.add_node("collect_details", collect_details)
    workflow.add_node("search", search_options)
    workflow.add_node("confirm", confirm_booking)

    # Add edges
    workflow.add_edge("parse", should_collect_details)
    workflow.add_edge("collect_details", should_collect_details)
    workflow.add_edge("search", should_confirm_booking)
    workflow.add_edge("confirm", END)

    # Set entry point
    workflow.set_entry_point("parse")

    return workflow.compile()


