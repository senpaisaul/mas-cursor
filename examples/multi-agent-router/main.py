"""
Multi-Agent Router Example: Supervisor + Specialized Workers
Demonstrates: Supervisor pattern, conditional routing, tool integration,
              loop protection, error handling, structured output.
Built with MAS-Cursor agent guidance.
"""

import operator
import os
from typing import Annotated, Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode
from pydantic import BaseModel, Field

load_dotenv()

MAX_ITERATIONS = 10


# --- Tools ---
@tool
def search_web(query: str) -> str:
    """Search the web for information on a topic."""
    # Placeholder — replace with real search API (Tavily, SerpAPI, etc.)
    return f"[Search results for '{query}']: Multi-agent systems are increasingly used in production AI. Key frameworks include LangGraph, CrewAI, and AutoGen. Adoption grew 3x in 2025."


@tool
def calculate(expression: str) -> str:
    """Evaluate a mathematical expression safely."""
    try:
        allowed_names = {"__builtins__": {}}
        result = eval(expression, allowed_names)
        return f"Result: {result}"
    except Exception as e:
        return f"Calculation error: {e}"


# --- State ---
class SupervisorState(TypedDict):
    """State for the supervisor-routed multi-agent system."""
    messages: Annotated[list[BaseMessage], operator.add]
    next_agent: str
    iteration_count: int
    final_answer: str


# --- Supervisor Routing Schema ---
class RouteDecision(BaseModel):
    """Supervisor's routing decision."""
    next: Literal["researcher", "analyst", "writer", "FINISH"] = Field(
        description="Which agent to route to next, or FINISH if the task is complete."
    )
    reasoning: str = Field(description="Brief explanation of why this agent was chosen.")


# --- Agent Nodes ---
async def supervisor_node(state: SupervisorState) -> dict:
    """Central supervisor that routes tasks to specialized workers."""
    try:
        llm = ChatOpenAI(model="gpt-4o", temperature=0).with_structured_output(RouteDecision)

        system = SystemMessage(content=(
            "You are a supervisor managing a team of 3 specialized agents:\n"
            "- 'researcher': Searches for information and gathers data\n"
            "- 'analyst': Performs calculations and data analysis\n"
            "- 'writer': Synthesizes findings into a final polished response\n\n"
            "Based on the conversation so far, decide which agent should act next.\n"
            "If the task is fully complete, choose 'FINISH'.\n"
            "Route efficiently — avoid unnecessary agent calls."
        ))

        decision = await llm.ainvoke([system] + state["messages"])
        return {
            "next_agent": decision.next,
            "iteration_count": state["iteration_count"] + 1,
        }
    except Exception as e:
        return {"next_agent": "FINISH", "iteration_count": state["iteration_count"] + 1}


async def researcher_node(state: SupervisorState) -> dict:
    """Research agent with web search tool access."""
    try:
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3).bind_tools([search_web])
        system = SystemMessage(content=(
            "You are a research specialist. Use the search_web tool to find relevant information. "
            "Be thorough but concise. Report your findings clearly."
        ))
        response = await llm.ainvoke([system] + state["messages"])
        return {"messages": [response]}
    except Exception as e:
        error_msg = AIMessage(content=f"Researcher error: {e}")
        return {"messages": [error_msg]}


async def analyst_node(state: SupervisorState) -> dict:
    """Analysis agent with calculation tool access."""
    try:
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0).bind_tools([calculate])
        system = SystemMessage(content=(
            "You are a data analyst. Use the calculate tool for any mathematical operations. "
            "Provide clear analysis with supporting numbers."
        ))
        response = await llm.ainvoke([system] + state["messages"])
        return {"messages": [response]}
    except Exception as e:
        error_msg = AIMessage(content=f"Analyst error: {e}")
        return {"messages": [error_msg]}


async def writer_node(state: SupervisorState) -> dict:
    """Writer agent that produces the final polished output."""
    try:
        llm = ChatOpenAI(model="gpt-4o", temperature=0.4)
        system = SystemMessage(content=(
            "You are a professional writer. Synthesize all the research and analysis "
            "from the conversation into a clear, well-structured final response. "
            "Include key findings, data points, and actionable insights."
        ))
        response = await llm.ainvoke([system] + state["messages"])
        return {
            "messages": [response],
            "final_answer": response.content,
        }
    except Exception as e:
        error_msg = AIMessage(content=f"Writer error: {e}")
        return {"messages": [error_msg], "final_answer": f"Error: {e}"}


# --- Tool Node ---
tool_node = ToolNode(tools=[search_web, calculate])


# --- Routing ---
def supervisor_router(state: SupervisorState) -> str:
    """Route based on supervisor's decision with loop protection."""
    if state["iteration_count"] >= MAX_ITERATIONS:
        return "writer"  # Force completion
    agent = state.get("next_agent", "FINISH")
    if agent == "FINISH":
        return "end"
    return agent


def check_tool_calls(state: SupervisorState) -> str:
    """Check if the last message has tool calls."""
    last_msg = state["messages"][-1]
    if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
        return "tools"
    return "supervisor"


# --- Graph Construction ---
def build_graph():
    """Build the supervisor-routed multi-agent graph."""
    graph = StateGraph(SupervisorState)

    # Add nodes
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("analyst", analyst_node)
    graph.add_node("writer", writer_node)
    graph.add_node("tools", tool_node)

    # Entry point
    graph.add_edge(START, "supervisor")

    # Supervisor routes to agents
    graph.add_conditional_edges(
        "supervisor",
        supervisor_router,
        {
            "researcher": "researcher",
            "analyst": "analyst",
            "writer": "writer",
            "end": END,
        },
    )

    # After agents: check for tool calls, then back to supervisor
    for agent in ["researcher", "analyst"]:
        graph.add_conditional_edges(
            agent,
            check_tool_calls,
            {"tools": "tools", "supervisor": "supervisor"},
        )

    # Tools route back to supervisor
    graph.add_edge("tools", "supervisor")

    # Writer goes to END
    graph.add_edge("writer", END)

    return graph.compile()


# --- Entry Point ---
async def main():
    app = build_graph()

    result = await app.ainvoke({
        "messages": [HumanMessage(content=(
            "Research the current state of multi-agent AI frameworks, "
            "calculate the year-over-year growth rate if adoption went from 1000 to 3000 users, "
            "and write a brief executive summary."
        ))],
        "next_agent": "",
        "iteration_count": 0,
        "final_answer": "",
    })

    print("=" * 60)
    print("FINAL ANSWER:")
    print(result.get("final_answer", "No final answer produced"))
    print(f"\nTotal iterations: {result['iteration_count']}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
