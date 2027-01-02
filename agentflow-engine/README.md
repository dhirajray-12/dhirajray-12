# AgentFlow AI — evidence-grounded support workflow

**[Try the public website](https://dhirajray-12.github.io/dhirajray-12/agentflow/)** · no sign-in, paid API or credentials.

## Run locally

Requires Node 20+; no package install.

```sh
node agentflow-engine/server.mjs
node --test agentflow-engine/engine.test.mjs
```

The first command serves a browser website on http://127.0.0.1:8080. The published GitHub Pages website uses the same pure workflow engine client-side. The local HTTP API is a reference backend, not a cloud deployment.

```sh
curl -N http://127.0.0.1:8080/api/runs -H 'Content-Type: application/json' -H 'Accept: text/event-stream' -d '{"query":"I was charged twice; please refund"}'
```

## Architecture

| Component | Implementation |
| --- | --- |
| Knowledge | 12 fictional support policies, immutable corpus, unique source IDs |
| Retriever | BM25 with deterministic ties, top three scored passages |
| Policy | Independent trusted rule evaluator for billing, privacy, address changes, low-evidence escalation |
| Responder | Extractive cited response, not a generative model |
| Router | Read-only answer, escalation suggestion, or pending specialist task |
| Human approval | Explicit terminal state transitions, idempotent synthetic receipt |
| Trace | Ordered stage events, measured local elapsed time, JSON export |
| Browser | Native ES modules, responsive web design, tab-local history |
| Node HTTP | Loopback-only server, bounded request size, same-origin mutation guard, in-memory capped records, SSE trace/result |
| CI | Node test runner with engine and live loopback integration checks |

## Evaluation

Execute the browser evaluation or `node --test agentflow-engine/engine.test.mjs`. The hand-labelled suite has 24 fictional queries: 21 relevant, 3 out of scope. Recall@3 = 21/21 (100%); top-1 = 20/21 (95.2%); routing = 24/24 (100%); abstention = 3/3 (100%). One query ranks an alternative policy first; the UI exposes it. Cases were authored alongside the corpus and routing rules, so these measurements are **curated regression results—not held-out, production, security, or LLM quality results**.

## Optional local LLM draft

If Ollama is already installed and a local model is available, launch with `OLLAMA_MODEL=<installed-model-name> node agentflow-engine/server.mjs`. POST to `/api/runs/<id>/draft` after creating a read-only run. The model receives only the retrieved sources and query; output must contain known citation IDs and a bounded answer. Validated citation IDs do not guarantee factual entailment. Failure falls back to the extractive answer; high-risk routes bypass generation entirely. Adapter tests use a test double; actual local-model inference has not been benchmarked. The public site does not call Ollama.

## Boundaries and next iteration

No LLM, vector store, LangGraph, Redis, payment provider, CRM, external messaging or identity system runs in the published demo. The independent orchestration, lexical retrieval, citations and approvals are actual code, not hard-coded UI responses. The hosted web demo performs no network requests during workflow execution; the local server is in-memory, single-process, and deliberately does not implement production authentication or persistent storage. Use fictional requests. Review receipts never execute real transactions. Before production: authenticated tenancy and persistence, stronger entailment validation, semantic retrieval and held-out evaluation, a durable queue/outbox, and enforced authorization for every real tool. 
