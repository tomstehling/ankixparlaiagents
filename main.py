import os
from typing import Annotated, TypedDict, List
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END

load_dotenv()

app = FastAPI(title="AnkixParlai Agents")

# Define the state for our LangGraph agent
class AgentState(TypedDict):
    messages: List[str]
    next_step: str
    is_finished: bool

# Define the model
def get_model():
    return ChatGoogleGenerativeAI(model="gemini-1.5-flash")

# Define nodes for the graph
def call_model(state: AgentState):
    # This is a placeholder for actual LLM logic
    # In a real scenario, you'd call the model here
    message = state["messages"][-1]
    print(f"Processing message: {message}")
    return {"messages": state["messages"] + [f"Agent response to: {message}"], "is_finished": True}

# Define the graph
workflow = StateGraph(AgentState)
workflow.add_node("agent", call_model)
workflow.set_entry_point("agent")
workflow.add_edge("agent", END)

# Compile the graph
agent_executor = workflow.compile()

class StepRequest(BaseModel):
    message: str

class StepResponse(BaseModel):
    response: str
    finished: bool

@app.get("/")
async def root():
    return {"message": "AnkixParlai Agent API is running"}

@app.post("/next-step", response_model=StepResponse)
async def next_step(request: StepRequest):
    # Initialize state
    initial_state = {
        "messages": [request.message],
        "next_step": "",
        "is_finished": False
    }
    
    # Run the agent (one step for now or full execution)
    result = agent_executor.invoke(initial_state)
    
    return StepResponse(
        response=result["messages"][-1],
        finished=result["is_finished"]
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
