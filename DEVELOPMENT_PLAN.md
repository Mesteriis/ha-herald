# Development scope

The implementation map is [docs/architecture.md](docs/architecture.md), with local
imports recorded in [docs/code_architecture.yaml](docs/code_architecture.yaml).
This file describes future work, not an instruction to create speculative modules.

The current focus is correctness of notification boundaries, queue scheduling,
policy enforcement, configuration lifecycle, diagnostics privacy, and reproducible
frontend delivery. Preserve the existing service contract and cover meaningful
behavior changes with focused tests.

Potential future features — durable delivery, generic transport plugins, richer
registry discovery, correlation/learning, webhooks, daily digests and clustering —
need separate requirements and designs. Their mention here is not a claim that they
exist. See [TODO.md](TODO.md) for validation gaps and remaining limitations.
