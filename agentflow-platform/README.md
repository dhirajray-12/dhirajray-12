> **Archived reference snapshot:** Active development and verification now live in [the standalone AgentFlow AI repository](https://github.com/dhirajray-12/agentflow-ai). The public prototype remains independent.

# AgentFlow AI — full-stack website (v2)

A local, browser-only support operations platform. This implementation is deliberately separate from the original public no-login browser sandbox. **No new deployment has been created and no paid account or API key is required.**

## Phased implementation

1. **Foundation** — PostgreSQL 16 + pgvector, session-scoped persisted runs, unique request IDs and receipts, transactional outbox, Redis Streams + persistent queue.
2. **Agent workflow** — LangGraph intake, retrieval, policy gate, responder/abstention, router. Hybrid reciprocal-rank-fusion over BM25 and vector candidates; optional Ollama draft and semantic embedding model. Default signed-hash vectors are lexical, not semantic. High-risk review never calls a model. MCP stdio tools expose read-only retrieval and policy inspection, not real actions.
3. **Website** — React 19 + TypeScript + Vite, session history, execute/reconnect/review controls, citations, SSE trace, export JSON, knowledge library and labelled evaluation. No mobile or desktop native app.
4. **Verification** — Python tests, TypeScript production build, Docker integration and HTTP/worker checks in GitHub Actions. No external deployment.
5. **Cloud engineering** — AWS CloudFormation ECS Fargate + RDS + ElastiCache reference blueprint, private data subnets, IAM/secrets, HTTPS ALB, CloudWatch and rollback. [AWS plan](infra/aws/README.md) is validation-only; no hosting or AWS spending.

## Run the complete platform

Install Docker Engine/Desktop with Compose v2, then from this directory:

```sh
docker compose up --build -d --wait
```

Open http://127.0.0.1:8000 in a web browser. API docs: http://127.0.0.1:8000/docs. PostgreSQL and Redis are private Compose services; only the website/API is published on loopback. Stop without deleting data: `docker compose down`.

No model downloads by default. To enable actual local generation (requires sufficient RAM and disk), use the optional Ollama service:

```sh
docker compose --profile models up -d ollama
docker compose exec ollama ollama pull qwen2.5:1.5b
OLLAMA_MODEL=qwen2.5:1.5b docker compose up -d --build api worker
```

An optional embedding model must support 384 output dimensions via Ollama /api/embed; set EMBED_MODEL and recreate API and worker together. API startup reindexes the fictional corpus. The default engine works without a model. Model output is a draft with citation-ID validation, not verified entailment. Unavailable/invalid generation falls back to extractive evidence.

## Architecture

Browser → FastAPI → PostgreSQL runs + outbox (same transaction) → Redis Streams worker → LangGraph → pgvector + BM25 → persisted result → SSE to React. Pending review transitions use row locks and a uniqueness constraint on receipts. Redis Streams pending messages are reclaimable after 60 seconds. Transport is at-least-once; row state prevents duplicate synthetic review receipt. Three failed attempts mark a run failed rather than retrying forever. SSE sends persisted graph events when the result becomes available, not token-level live model output.

Session tokens are random, stored server-side by hash, scoped to persisted runs. The browser keeps the token in sessionStorage. The API enforces ownership and rate limits. This is a local educational platform, not production auth or tenancy infrastructure. Data stays in local volumes. Use fictional messages only.

### MCP

With backend requirements installed and PYTHONPATH=backend, run `python -m agentflow.mcp_server` as a stdio MCP server. Its two read-only tools are search_support_policies and inspect_support_policy. It is not an autonomous external tool runner.

### Validation

```sh
PYTHONPATH=backend pytest -q backend/tests/test_graph.py
cd frontend && npm ci && npm run build
# from agentflow-platform again, after Compose starts:
docker compose exec -T -e INTEGRATION=1 api pytest -q tests/test_integration.py
E2E=1 PYTHONPATH=backend pytest -q backend/tests/test_http.py
```

Evaluation is curated fictional BM25 baseline, not held-out model or hybrid quality. No production reliability or security claims. Model integration requires local Ollama; real model inference not covered by automated CI. There is no real refund, deletion, payment, messaging or external CRM operation. No cloud deployment in this phase.
