# Scaffold Multi-Agent System

You are scaffolding a new LangGraph multi-agent system. Follow this exact sequence:

## Step 1: Gather Requirements
Ask the user:
1. What problem does this multi-agent system solve?
2. How many agents are needed and what does each one do?
3. Which orchestration pattern? (Supervisor / Pipeline / Hierarchical / Swarm)
4. What LLM provider? (OpenAI / Anthropic / Both)
5. Does it need persistence (checkpointing)?
6. Does it need human-in-the-loop approval steps?

## Step 2: Generate State Schema
Create `src/graph/state.py` with:
- TypedDict with ALL fields needed across all agents
- Proper `Annotated[list, operator.add]` for message fields
- Iteration counter for loop protection
- Clear docstrings for every field

## Step 3: Build Agent Nodes
For each agent, create `src/agents/{name}.py` with:
- Async node function accepting state, returning partial dict
- Try/except wrapping all LLM calls
- Dedicated system prompt loaded from `src/prompts/{name}.md`
- Type hints on everything

## Step 4: Define Routing Logic
Create `src/graph/routes.py` with:
- Router function that checks iteration_count
- Clear string return values matching node names
- Fallback to END on max iterations

## Step 5: Assemble Graph
Create `src/graph/builder.py` with:
- `build_graph()` function that returns compiled graph
- All nodes registered
- All edges (including conditional) connected
- Checkpointer attached if needed

## Step 6: Create Entry Point
Create `main.py` with:
- dotenv loading
- Graph compilation
- Example invocation
- Streaming output support

## Step 7: Generate Config & Docs
- `.env.example` with all required API keys
- `requirements.txt` with pinned versions
- Basic `README.md`

IMPORTANT: Generate ALL files in one pass. The user should be able to `pip install -r requirements.txt && python main.py` immediately.
