"""
Human-in-the-Loop Example: Draft → Review → Approve/Reject Pipeline
Demonstrates: interrupt_before, checkpointing, human approval workflow,
              state persistence across interrupts.
Built with MAS-Cursor agent guidance.
"""

import operator
import os
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

load_dotenv()


# --- State ---
class ApprovalState(TypedDict):
    """State for the human-in-the-loop approval pipeline."""
    messages: Annotated[list[BaseMessage], operator.add]
    draft: str
    approval_status: str  # "pending", "approved", "rejected"
    revision_notes: str
    iteration_count: int


# --- Agent Nodes ---
async def drafter_node(state: ApprovalState) -> dict:
    """Generates or revises a draft based on the request."""
    try:
        llm = ChatOpenAI(model="gpt-4o", temperature=0.5)

        if state["approval_status"] == "rejected" and state["revision_notes"]:
            prompt = (
                f"Revise this draft based on feedback:\n\n"
                f"Original draft:\n{state['draft']}\n\n"
                f"Feedback:\n{state['revision_notes']}\n\n"
                f"Create an improved version addressing all feedback points."
            )
        else:
            prompt = state["messages"][-1].content if state["messages"] else "Write a draft."

        system = SystemMessage(content=(
            "You are a professional content writer. Create clear, well-structured content. "
            "If revision feedback is provided, carefully address every point."
        ))
        response = await llm.ainvoke([system, HumanMessage(content=prompt)])

        return {
            "messages": [response],
            "draft": response.content,
            "approval_status": "pending",
            "iteration_count": state["iteration_count"] + 1,
        }
    except Exception as e:
        error_msg = AIMessage(content=f"Drafter error: {e}")
        return {"messages": [error_msg], "draft": f"Error: {e}", "iteration_count": state["iteration_count"] + 1}


async def human_review_node(state: ApprovalState) -> dict:
    """
    Human review checkpoint.
    The graph INTERRUPTS here — the human provides approval/rejection
    by updating state before resuming.
    """
    # This node is a passthrough — the actual review happens via interrupt
    return {
        "messages": [AIMessage(content=f"Draft submitted for review:\n\n{state['draft'][:200]}...")],
    }


# --- Routing ---
def post_review_router(state: ApprovalState) -> str:
    """Route based on human's approval decision."""
    if state["iteration_count"] >= 5:
        return "force_end"  # Safety cap on revisions
    if state["approval_status"] == "approved":
        return "approved"
    if state["approval_status"] == "rejected":
        return "revise"
    return "force_end"  # Default: end if status is unknown


# --- Graph Construction ---
def build_graph():
    """Build the human-in-the-loop approval graph."""
    memory = MemorySaver()
    graph = StateGraph(ApprovalState)

    graph.add_node("drafter", drafter_node)
    graph.add_node("human_review", human_review_node)

    graph.add_edge(START, "drafter")
    graph.add_edge("drafter", "human_review")

    graph.add_conditional_edges(
        "human_review",
        post_review_router,
        {
            "approved": END,
            "revise": "drafter",
            "force_end": END,
        },
    )

    # Interrupt BEFORE human_review so the user can inject their decision
    return graph.compile(checkpointer=memory, interrupt_before=["human_review"])


# --- Demo ---
async def main():
    app = build_graph()
    config = {"configurable": {"thread_id": "review-session-001"}}

    # Step 1: Initial draft
    print("=== STEP 1: Generating initial draft ===")
    result = await app.ainvoke(
        {
            "messages": [HumanMessage(content="Write a product announcement for an AI code review tool.")],
            "draft": "",
            "approval_status": "",
            "revision_notes": "",
            "iteration_count": 0,
        },
        config=config,
    )
    print(f"Draft preview: {result['draft'][:300]}...\n")

    # Step 2: Human rejects with feedback (simulate)
    print("=== STEP 2: Human rejects with feedback ===")
    await app.aupdate_state(
        config,
        {
            "approval_status": "rejected",
            "revision_notes": "Make it more concise. Add a call-to-action. Remove jargon.",
        },
    )

    result = await app.ainvoke(None, config=config)
    print(f"Revised draft preview: {result['draft'][:300]}...\n")

    # Step 3: Human approves
    print("=== STEP 3: Human approves ===")
    await app.aupdate_state(config, {"approval_status": "approved"})

    result = await app.ainvoke(None, config=config)
    print("FINAL APPROVED DRAFT:")
    print(result["draft"])
    print(f"\nTotal iterations: {result['iteration_count']}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
