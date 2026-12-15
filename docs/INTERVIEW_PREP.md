# Interview Preparation — `prompt-engineering-benchmark`

- **Category:** LLM Evaluation and AI Training
- **Target Role:** Prompt Engineer
- **Architecture:** Template variable rendering and v1 vs v2 regression delta.
- **Key Design Decision:** Running deterministic mock providers in CI so prompt regressions are caught without API costs.
- **Testing & Quality:** Automated unit/integration tests run offline without paid API keys (`2/2` passing).
- **Limitations:** Baseline deterministic heuristics are designed for reproducible benchmarking and should be paired with human expert review in production.
- **Common Interview Question:** *How would you extend `prompt-engineering-benchmark` for production scale?* Add persistent storage (PostgreSQL), async worker queues, configurable rubric weights, and human-in-the-loop audit logs.
