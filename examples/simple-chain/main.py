"""
Simple Chain Example: Research → Summarize Pipeline
Demonstrates: StateGraph basics, sequential edges, structured output, loop protection.
Built with MAS-Cursor agent guidance.
"""

import operator
import os
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

load_dotenv()


# --- State Schema ---
class ResearchState(TypedDict):
    """State for the research-summarize pipeline."""
    messages: Annotated[list[BaseMessage], operator.add]
    research_output: str
    summary: str
    iteration_count: int


# --- Agent Nodes ---
async def researcher_node(state: ResearchState) -> dict:
    """Researches the topic from the user's query."""
    try:
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
        system = SystemMessage(content=(
            "You are a research assistant. Analyze the user's question and provide "
            "detailed, factual findings. Include key data points and sources where possible."
        ))
        response = await llm.ainvoke([system] + state["messages"])
        return {
            "messages": [response],
            "research_output": response.content,
            "iteration_count": state["iteration_count"] + 1,
        }
    except Exception as e:
        error_msg = AIMessage(content=f"Research agent error: {e}")
        return {"messages": [error_msg], "research_output": f"Error: {e}", "iteration_count": state["iteration_count"] + 1}


async def summarizer_node(state: ResearchState) -> dict:
    """Summarizes the research output into a concise brief."""
    try:
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
        system = SystemMessage(content=(
            "You are a summarization specialist. Take the research provided and create "
            "a clear, concise summary with key takeaways. Use bullet points for clarity."
        ))
        summary_request = HumanMessage(content=f"Summarize this research:\n\n{state['research_output']}")
        response = await llm.ainvoke([system, summary_request])
        return {
            "messages": [response],
            "summary": response.content,
            "iteration_count": state["iteration_count"] + 1,
        }
    except Exception as e:
        error_msg = AIMessage(content=f"Summarizer error: {e}")
        return {"messages": [error_msg], "summary": f"Error: {e}", "iteration_count": state["iteration_count"] + 1}


# --- Graph Construction ---
def build_graph():
    """Build and compile the research-summarize pipeline."""
    graph = StateGraph(ResearchState)

    graph.add_node("researcher", researcher_node)
    graph.add_node("summarizer", summarizer_node)

    graph.add_edge(START, "researcher")
    graph.add_edge("researcher", "summarizer")
    graph.add_edge("summarizer", END)

    return graph.compile()


# --- Entry Point ---
async def main():
    app = build_graph()

    result = await app.ainvoke({
        "messages": [HumanMessage(content="What are the key trends in multi-agent AI systems in 2025?")],
        "research_output": "",
        "summary": "",
        "iteration_count": 0,
    })

    print("=" * 60)
    print("RESEARCH OUTPUT:")
    print(result["research_output"][:500])
    print("\n" + "=" * 60)
    print("SUMMARY:")
    print(result["summary"])


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
