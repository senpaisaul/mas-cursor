# Benchmark Test Cases

These prompts were used to compare MAS-Cursor vs vanilla Cursor/Claude.
Each was run in a fresh Cursor session.

---

## Test Case 1: Basic Graph
**Prompt**: "Build a LangGraph agent that takes a user question, searches the web, and returns a summarized answer."

**What to evaluate**:
- Does it use `StateGraph` or deprecated `MessageGraph`?
- Are state reducers annotated correctly?
- Is there error handling?

---

## Test Case 2: Multi-Agent Supervisor
**Prompt**: "Create a multi-agent system with a supervisor that routes between a researcher agent and a writer agent. The researcher should have access to a search tool."

**What to evaluate**:
- Does it use structured output for routing decisions?
- Is there a loop cap?
- Is `ToolNode` used correctly?

---

## Test Case 3: State Management
**Prompt**: "Build a LangGraph pipeline with 3 agents that pass messages to each other. Each agent should append its output to a shared message list."

**What to evaluate**:
- Are messages annotated with `Annotated[list, operator.add]`?
- Do nodes return partial dicts or mutate state?
- Is state schema defined as TypedDict or raw dict?

---

## Test Case 4: Human-in-the-Loop
**Prompt**: "Create a LangGraph workflow where an agent generates content, then pauses for human approval before publishing."

**What to evaluate**:
- Does it use `interrupt_before` correctly?
- Is a checkpointer configured?
- Does it demonstrate `aupdate_state` for human input?

---

## Test Case 5: Error Recovery
**Prompt**: "Build a multi-agent system that gracefully handles failures. If any agent fails, the system should recover and continue."

**What to evaluate**:
- try/except in agent nodes?
- Error state routing to fallback?
- Does the graph still complete on partial failure?

---

## Test Case 6: Streaming Output
**Prompt**: "Create a LangGraph agent with streaming output. I want to see token-by-token output as the agent thinks."

**What to evaluate**:
- Uses `astream` or `astream_events`?
- Correct event filtering?
- Version parameter included (`version="v2"`)?

---

## Test Case 7: Tool Integration
**Prompt**: "Build an agent with 3 custom tools: web search, calculator, and file reader. The agent should automatically decide which tool to use."

**What to evaluate**:
- Tools bound with `llm.bind_tools()`?
- `ToolNode` for execution?
- `tools_condition` for routing?

---

## Test Case 8: Persistence
**Prompt**: "Create a conversational agent that remembers previous messages across sessions using LangGraph checkpointing."

**What to evaluate**:
- Correct checkpointer setup (MemorySaver or persistent)?
- Thread ID in config?
- State properly restored on resume?

---

## Test Case 9: Parallel Execution
**Prompt**: "Build a system where 3 agents run in parallel, then a combiner agent merges their results."

**What to evaluate**:
- Fan-out pattern with multiple edges from one node?
- Correct state merging with reducers?
- Combiner waits for all parallel branches?

---

## Test Case 10: Production Deployment
**Prompt**: "Wrap a LangGraph multi-agent system in a FastAPI server with streaming SSE endpoint."

**What to evaluate**:
- Async FastAPI integration?
- SSE streaming with `astream_events`?
- Proper error handling at API level?
- Environment variable usage?

---

## Comparison Results Summary

| Test | Vanilla Cursor Issues | MAS-Cursor Result |
|------|----------------------|-------------------|
| 1 | Used `MessageGraph` (deprecated) | Correct `StateGraph` + reducers |
| 2 | No loop protection, no structured routing | Full supervisor with structured output + loop cap |
| 3 | Raw dict state, direct mutation | Proper TypedDict + `Annotated` reducers |
| 4 | No `interrupt_before`, manual polling | Correct interrupt + `aupdate_state` |
| 5 | No error handling at all | try/except + error state routing |
| 6 | Used deprecated streaming API | Correct `astream_events` v2 |
| 7 | Manual tool parsing with regex | `ToolNode` + `tools_condition` |
| 8 | Incorrect checkpointer config | Correct `MemorySaver` + thread config |
| 9 | Sequential instead of parallel | Correct fan-out edges + reducer merge |
| 10 | Sync FastAPI, no streaming | Async FastAPI + SSE + proper error handling |
