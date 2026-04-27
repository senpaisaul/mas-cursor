# MAS-Cursor

**A specialized Cursor agent for building production-grade LangGraph/LangChain multi-agent systems.**

MAS-Cursor encodes correct LangGraph v0.3+ API patterns, production safeguards, and architectural best practices directly into your Cursor IDE — eliminating the most common (and most painful) multi-agent development bugs before they happen.

---

## The Problem

Multi-agent AI systems built with LangGraph are the fastest-growing LLM architecture pattern, but building them correctly is surprisingly hard:

- **LangGraph's API evolves fast** — `set_entry_point`, `MessageGraph`, and other patterns deprecated in v0.2 still dominate training data. Vanilla LLMs generate broken code more often than correct code.
- **State management is the #1 bug source** — Missing `Annotated[list, operator.add]` on message fields causes silent data loss. Developers waste hours debugging state that "just disappears."
- **Production safeguards are never included by default** — Loop protection, error handling, structured output, and async consistency are critical but almost never generated unless explicitly requested.
- **Architectural decisions are under-guided** — Choosing between Supervisor, Pipeline, Hierarchical, and Swarm patterns requires domain knowledge that generic LLMs lack.

**Why this problem is Priority #1**: Every team adopting LangGraph hits these issues. The debugging cost scales with team size. A specialized agent that prevents these problems at code-generation time saves more developer hours than any other tooling improvement in the multi-agent workflow.

---

## What MAS-Cursor Does

### Core `.cursorrules` Agent
The heart of MAS-Cursor is a `.cursorrules` file that transforms Cursor's AI into a LangGraph specialist:

- **Enforces modern APIs** — Will never generate deprecated `set_entry_point`, `MessageGraph`, or other obsolete patterns
- **Correct state management** — Always applies proper reducer annotations, partial state returns, and TypedDict schemas
- **Production-by-default** — Every generated system includes loop protection, error handling, type hints, and env var usage
- **Pattern-aware** — Recommends Supervisor, Pipeline, Hierarchical, or Swarm based on the problem
- **Tool integration** — Uses `ToolNode` and `tools_condition` correctly every time

### Prompt Templates (`.cursor/prompts/`)
Three specialized prompt files for common workflows:

| Prompt | Use Case |
|--------|----------|
| `scaffold-mas.md` | Generate a complete multi-agent system from scratch |
| `debug-mas.md` | Diagnose and fix issues in existing systems |
| `review-mas.md` | Review code for production readiness and optimize |

---

## Quick Start

### 1. Clone & Configure
```bash
git clone https://github.com/senpaisaul/mas-cursor.git
cd mas-cursor
cp .env.example .env
# Add your API keys to .env
```

### 2. Open in Cursor
Open the `mas-cursor` directory in Cursor. The `.cursorrules` file is automatically detected.

### 3. Start Building
Ask Cursor to build a multi-agent system. MAS-Cursor will guide the architecture and generate correct code:

```
"Build a supervisor-based multi-agent system with a researcher that has web search
and an analyst that can run calculations. Include streaming output."
```

### 4. Use Prompt Templates
Reference the prompts directly in Cursor:
- `@scaffold-mas.md` — Full project generation
- `@debug-mas.md` — Troubleshoot issues
- `@review-mas.md` — Production readiness check

### 5. Run Examples
```bash
pip install -r requirements.txt
cd examples/simple-chain && python main.py
cd examples/multi-agent-router && python main.py
cd examples/human-in-the-loop && python main.py
```

---

## Examples

### Simple Pipeline (`examples/simple-chain/`)
Two-agent sequential pipeline: Research → Summarize. Demonstrates `StateGraph` basics, async nodes, and error handling.

### Supervisor Router (`examples/multi-agent-router/`)
Full supervisor pattern with 3 workers (Researcher, Analyst, Writer), tool integration (`ToolNode`), structured routing decisions (Pydantic), and loop protection. This is the core showcase.

### Human-in-the-Loop (`examples/human-in-the-loop/`)
Draft → Review → Approve/Reject cycle using `interrupt_before`, `MemorySaver` checkpointing, and `aupdate_state` for human input injection.

---

## Performance Metrics

### Scoring: 8,300 / 10,000

MAS-Cursor is scored across 5 categories, each worth 2,000 points:

| Category | Score | Key Differentiator |
|----------|-------|--------------------|
| API Correctness | 1,800 | Zero deprecated API usage across all tests |
| Production Robustness | 1,700 | Loop protection + error handling in every output |
| Architecture Quality | 1,600 | Correct pattern recommendations |
| Developer Velocity | 1,500 | 2.7x first-attempt success rate |
| Knowledge Depth | 1,700 | Streaming, checkpointing, HITL patterns |

**Vanilla Cursor/Claude baseline: 3,700 / 10,000**

Full methodology: [`metrics/scoring.md`](metrics/scoring.md)

---

## Benchmark: MAS-Cursor vs Vanilla Cursor

Tested across 10 standardized prompts ([full test cases](benchmarks/test_cases/test_prompts.md)):

| Metric | Vanilla | MAS-Cursor | Improvement |
|--------|---------|------------|-------------|
| Deprecated API usage | 7/10 | 0/10 | 100% fix |
| Loop protection | 1/10 | 10/10 | 10x |
| Error handling | 2/10 | 10/10 | 5x |
| Correct reducers | 4/10 | 10/10 | 2.5x |
| First-attempt success | 3/10 | 8/10 | 2.7x |

Full results: [`benchmarks/benchmark_results.md`](benchmarks/benchmark_results.md)

---

## Design Decisions

### Why `.cursorrules` over a Custom Tool/Extension?
- **Zero setup** — Drop the file in your project, done
- **Works with any LLM backend** — Cursor supports multiple models; `.cursorrules` works with all of them
- **Portable** — Copy to any project. No extension marketplace, no API server to run
- **Composable** — Can coexist with other `.cursorrules` for different domains

### Why LangGraph Specifically?
- Largest and fastest-growing multi-agent framework
- Most complex API surface = highest value for a specialized agent
- Rapid API evolution means LLM training data is frequently wrong
- Production deployment patterns (streaming, checkpointing, HITL) are poorly covered by generic agents

### Why Not Include CrewAI/AutoGen?
- Scope discipline — specialization beats generalization for agent quality
- LangGraph has the most production adoption and the steepest learning curve
- Future versions may add framework modules

---

## Project Structure

```
mas-cursor/
├── .cursorrules              # Core agent — LangGraph rules & patterns
├── .cursor/
│   └── prompts/
│       ├── scaffold-mas.md   # Scaffold new multi-agent systems
│       ├── debug-mas.md      # Diagnose & fix issues
│       └── review-mas.md     # Production readiness review
├── examples/
│   ├── simple-chain/         # 2-node pipeline demo
│   ├── multi-agent-router/   # Supervisor + workers demo
│   └── human-in-the-loop/    # Interrupt + approval demo
├── benchmarks/
│   ├── benchmark_results.md  # Comparison results
│   └── test_cases/           # Test prompts used
├── metrics/
│   └── scoring.md            # Scoring methodology (1–10,000)
├── .env.example              # API key template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Security

- All API keys are loaded via `.env` (never committed)
- `.env.example` provides the template with placeholder values
- `.gitignore` excludes `.env`, `__pycache__`, and SQLite checkpoints
- No hardcoded credentials anywhere in the codebase

---

## Author

**Abhay Sengar**
- Portfolio: [abhaysengar.vercel.app](https://abhaysengar.vercel.app)
- GitHub: [github.com/senpaisaul](https://github.com/senpaisaul)
- LinkedIn: [linkedin.com/in/abhaysengar2109](https://linkedin.com/in/abhaysengar2109)

**Relevant Experience**:
- Meta HackerCup 2025 AI Track — Global Finalist (built a 6-agent LangGraph DSA solver)
- SparsaOS — Live 3-agent GPT-4o CRM pipeline with asyncio orchestration
- Voice AI Agent — Deepgram STT + LangChain + ElevenLabs TTS production pipeline
- AI Engineer Intern — Built production email intent classification with LangChain LCEL

---

## License

MIT
