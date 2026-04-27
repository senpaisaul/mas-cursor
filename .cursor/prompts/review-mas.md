# Review & Optimize Multi-Agent System

You are reviewing an existing LangGraph multi-agent system for production readiness.

## Review Checklist

### Architecture Review
- Is the chosen pattern (Supervisor/Pipeline/Hierarchical/Swarm) appropriate for the problem?
- Could any agents be merged to reduce latency?
- Could expensive LLM agents be replaced with cheaper models or deterministic code?
- Are there unnecessary agent hops that add latency without value?

### State Review
- Is the state schema minimal? Remove unused fields.
- Are reducers correct for every list field?
- Is there any state field that grows unboundedly? Add trimming.
- Could `RemoveMessage` be used to manage conversation length?

### Performance Optimization
- Replace supervisor routing with deterministic routing where the path is predictable
- Use `GPT-4o-mini` or `Claude Haiku` for worker agents that don't need full reasoning
- Parallelize independent agent nodes using LangGraph's built-in parallel execution
- Add caching for repeated tool calls (e.g., same search query)

### Cost Optimization
- Count total LLM calls per graph execution
- Identify agents that could use structured output instead of free-form generation
- Check if any agent's system prompt is unnecessarily long
- Consider if any agent could be a simple function (no LLM needed)

### Reliability
- Verify retry logic on transient LLM/API failures
- Check timeout configuration for long-running tool calls
- Verify graceful degradation when one agent fails
- Test with malformed/adversarial inputs

### Security
- Scan for hardcoded API keys or tokens
- Verify .env usage for all secrets
- Check that user input is not passed directly into system prompts (injection risk)
- Verify tool permissions are scoped correctly

## Output Format
Provide a structured review:
1. **Critical Issues** — Must fix before production
2. **Improvements** — Should fix for reliability
3. **Optimizations** — Nice to have for performance/cost
4. **Architecture Notes** — Long-term suggestions
