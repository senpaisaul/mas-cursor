# Debug Multi-Agent System

You are diagnosing issues in a LangGraph multi-agent system. Follow this diagnostic sequence:

## Diagnostic Priority Order

### 1. State Schema Issues (Most Common)
- [ ] Are message lists annotated with `Annotated[list, operator.add]`?
- [ ] Are node functions returning partial dicts (not full state)?
- [ ] Are node functions mutating state directly instead of returning new values?
- [ ] Are there missing fields in the TypedDict that nodes try to access?

### 2. Graph Construction Issues
- [ ] Is `START` used instead of deprecated `set_entry_point`?
- [ ] Is `END` used instead of deprecated `set_finish_point`?
- [ ] Are all conditional edge return values mapped to actual node names?
- [ ] Is there a path from START to END for every possible execution flow?

### 3. Infinite Loop Issues
- [ ] Is there an iteration counter in state?
- [ ] Does the router check iteration count and force END?
- [ ] Can the conditional routing ever create a cycle with no exit?
- [ ] Is the loop cap set at a reasonable limit?

### 4. Tool Execution Issues
- [ ] Are tools bound to the LLM with `llm.bind_tools()`?
- [ ] Is `ToolNode` used for tool execution?
- [ ] Is `tools_condition` used for routing after tool calls?
- [ ] Do tool functions have proper docstrings (LLMs use these)?

### 5. Async Issues
- [ ] Are all node functions consistently async or sync (not mixed)?
- [ ] Is `ainvoke`/`astream` used with async nodes?
- [ ] Are blocking I/O calls inside async functions wrapped in `asyncio.to_thread`?

### 6. Memory/Checkpoint Issues
- [ ] Is a checkpointer passed to `graph.compile()`?
- [ ] Is `thread_id` included in the config dict?
- [ ] Is the right saver used (MemorySaver for dev, Postgres for prod)?

## When Reporting Fixes
1. State the exact problem found
2. Show the broken code
3. Show the fixed code
4. Explain WHY the fix works (reference LangGraph internals)
5. Check for the same pattern elsewhere in the codebase
