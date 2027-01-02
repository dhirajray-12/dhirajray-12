# Dhiraj Kumar (Dhiraj Ray)

**Full Stack AI / MERN Engineer · Node.js / React / TypeScript / Python**

I work on the parts of a product where a small mistake becomes a production incident: financial transactions, real-time account balances, external integrations, database performance and background processing.

**2 years 10 months of professional experience · Available immediately**  
[Live portfolio](https://dhirajray-12.github.io/dhirajray-12/) · [Launch CareerForge AI](https://careerforge-demo-demo.up.railway.app/) · [AgentFlow browser prototype](https://dhirajray-12.github.io/dhirajray-12/agentflow/) · [Interactive demos](https://dhirajray-12.github.io/dhirajray-12/demos/) · [AI engineering case study](https://dhirajray-12.github.io/dhirajray-12/ai/) · [LinkedIn](https://www.linkedin.com/in/dhiraj-ray-849084189/) · [Projects](#engineering-portfolio)

## Applied AI engineering

**[AgentFlow AI — live support automation website](https://dhirajray-12.github.io/dhirajray-12/agentflow/)**: evidence retrieval, independent policy routing, approval idempotency, JSON trace export and measured evaluation. The browser workflow runs without an API key or login. The 24-case curated evaluation measures 100% Recall@3 (21/21), 95.2% top-1 (20/21) and 100% routing (24/24). These are fictional regression cases, not production or LLM quality results. The optional local Node HTTP/SSE backend and local-model draft adapter are documented in [the implementation](/agentflow-engine). The hosted site uses extractive responses, not a live LLM.

[Explore the interactive AI case study](https://dhirajray-12.github.io/dhirajray-12/ai/): CareerForge AI demonstrates retrieval-augmented generation, owner-scoped retrieval, structured model integration, LangGraph practice workflows and offline evaluation. The labelled 37-query evaluation measures 96.97% Recall@5 with variant fusion versus 81.82% with raw BM25 on a curated fictional corpus; five deliberately alias-only cases exercise the expansion dictionary. This is retrieval evidence, not a production or model-accuracy benchmark.

**[AgentFlow AI — multi-workspace workflow studio](https://github.com/dhirajray-12/agentflow-ai)**. React/TypeScript, FastAPI, LangGraph, PostgreSQL + pgvector, Redis Streams, optional Ollama, read-only MCP, versioned drag-and-drop LangGraph pipelines, workspace-isolated document retrieval, owner/editor/viewer access, expiring invitations, execution and approval audit, persistent evaluation, operational telemetry, Docker Compose and AWS CloudFormation. [Architecture](https://github.com/dhirajray-12/agentflow-ai/blob/main/docs/architecture.md) · [Verification](https://github.com/dhirajray-12/agentflow-ai/actions). Local-first full-stack website; AWS infrastructure is not deployed. The public browser prototype above stays independent.

## Production engineering

| Problem | Engineering approach | Reported outcome |
| --- | --- | --- |
| Protecting customer funds | Withdrawal caps, fund locks and auditable approval workflows | Used across 15 live CRM deployments |
| Slow API responses | MongoDB aggregation and compound-index optimization | Selected endpoints improved from ~120 ms to 15–20 ms |
| Stale trading-account balances | Socket.IO / MT5 synchronization with scheduled fallback | More responsive account updates |
| Duplicate transactions and unreliable jobs | Idempotency, atomic database operations, Redis/BullMQ workers and retries | More reliable transaction and background processing |

The figures above describe my professional experience, not benchmarks of my public repositories.

## Engineering portfolio

Try seven [interactive browser sandboxes](https://dhirajray-12.github.io/dhirajray-12/demos/) using fictional data. They are local workflow simulations, not deployments of the production services. No credentials, API keys or payment required.

| Demo | Explore |
| --- | --- |
| CareerForge AI | [Deployed web app](https://careerforge-demo-demo.up.railway.app/) · [No-login sandbox](https://dhirajray-12.github.io/dhirajray-12/demos/#careerforge) |
| Forex CRM | [Web dashboard](https://dhirajray-12.github.io/dhirajray-12/demos/#crm-web) · [Backend approval](https://dhirajray-12.github.io/dhirajray-12/demos/#crm-api) · [Mobile client](https://dhirajray-12.github.io/dhirajray-12/demos/#crm-mobile) |
| Relaya | [Webhook queue and retry](https://dhirajray-12.github.io/dhirajray-12/demos/#relaya) |
| Relaya SDKs | [Local handler playground](https://dhirajray-12.github.io/dhirajray-12/demos/#sdks) |
| MarketNest | [Catalog, cart, mock orders](https://dhirajray-12.github.io/dhirajray-12/demos/#marketnest) |


### 01 — [CareerForge AI](https://github.com/dhirajray-12/careerforge-ai)

**[Launch the deployed CareerForge AI web app](https://careerforge-demo-demo.up.railway.app/).** Account creation/sign-in is required for the workspace. The demo is hosted on Railway trial credits, so availability may change. The no-login browser sandbox remains available independently.

A shared career workspace for web and mobile. The interesting part is not the chatbot: it is how the application converts resume evidence into practice plans and keeps document answers grounded in cited passages.

- React/TypeScript client and Flutter app share a Node.js REST API and validation contracts.
- MongoDB stores application data; Redis/BullMQ handles background tasks.
- Optional FastAPI/LangGraph service ranks passages and builds practice plans while the API controls document ownership and validation.

[Watch the two short demos](https://github.com/dhirajray-12/careerforge-ai#watch-the-demos) · [Architecture](https://github.com/dhirajray-12/careerforge-ai#architecture) · [Verification](https://github.com/dhirajray-12/careerforge-ai/actions)

### 02 — [Forex CRM suite](https://github.com/dhirajray-12/AppBackend)

A multi-role brokerage system with separate client, admin, agent and super-admin capabilities. Backend responsibilities include account synchronization, permission-aware workflows, transfers, commissions, support and payment integrations.

- **Backend:** Express, MongoDB, Socket.IO, background synchronization and audit-oriented workflows.
- **Frontend:** React/TypeScript dashboards, TanStack Query, live account events and role-specific navigation.
- **Mobile:** Flutter client using the shared CRM API.

[Backend code](https://github.com/dhirajray-12/AppBackend) · [Frontend code](https://github.com/dhirajray-12/crmFrontend) · [Mobile app](https://github.com/dhirajray-12/App) · [Frontend build checks](https://github.com/dhirajray-12/crmFrontend/actions)

### 03 — [Relaya](https://github.com/dhirajray-12/relaya) and [SDKs](https://github.com/dhirajray-12/relaya-sdks)

An integration platform designed around failure recovery: webhook events are verified, persisted, queued for delivery, inspected and replayed. PostgreSQL tracks delivery work; Go workers handle retries; the React dashboard helps operators understand an event's lifecycle.

[Platform](https://github.com/dhirajray-12/relaya) · [SDKs and CLI](https://github.com/dhirajray-12/relaya-sdks) · [SDK test runs](https://github.com/dhirajray-12/relaya-sdks/actions)

### 04 — [MarketNest](https://github.com/dhirajray-12/MarketNest)

Multi-vendor marketplace with separate customer, seller and administrator workflows. React/TypeScript connects to a Spring Boot service backed by MySQL. Includes catalog management, order workflows and payment integrations.

[Repository and storefront preview](https://github.com/dhirajray-12/MarketNest#preview)

## Performance engineering case studies

| Experiment | Selected local result | Reproduce |
| --- | --- | --- |
| CareerForge lexical ranking | 51.377 → 36.064 ms median at 2,400 synthetic passages; identical ranked IDs for 80 scaling queries | [Methodology and source](https://github.com/dhirajray-12/careerforge-ai/blob/main/docs/retrieval-scaling.md) |
| CRM pagination | 1,196 requests/sec, p95 50.864 ms at 32 local HTTP clients; 2,400 responses validated across all trials | [Methodology and source](https://github.com/dhirajray-12/AppBackend/blob/main/docs/pagination-performance.md) |

These are sample local benchmarks, not production service performance. Retrieval recall decreased on large near-duplicate corpora (60% at 2,400 passages for both methods); the pagination benchmark uses an in-memory database stub.

## Engineering verification

Review the automated checks and their current status directly on GitHub. The scopes below distinguish offline checks from integration and build verification.

| Project | What is verified | Workflow |
| --- | --- | --- |
| CareerForge AI | Retrieval benchmark, Python AI tests, API integration | [View CI](https://github.com/dhirajray-12/careerforge-ai/actions/workflows/ai-lab.yml) |
| CareerForge web and API | Type checks, lint, tests and production build | [View CI](https://github.com/dhirajray-12/careerforge-ai/actions/workflows/ci.yml) |
| Forex CRM backend | JavaScript syntax and offline middleware regression tests | [View CI](https://github.com/dhirajray-12/AppBackend/actions/workflows/syntax.yml) |
| Forex CRM web | Live data regression tests and production frontend build | [View CI](https://github.com/dhirajray-12/crmFrontend/actions/workflows/build.yml) |
| Forex CRM mobile | Dashboard back-navigation widget suite | [View CI](https://github.com/dhirajray-12/App/actions/workflows/widget-checks.yml) |
| Relaya SDKs | Cross-language SDK test matrix | [View CI](https://github.com/dhirajray-12/relaya-sdks/actions/workflows/test.yml) |
| MarketNest | Storefront regression tests and production bundle | [View CI](https://github.com/dhirajray-12/MarketNest/actions/workflows/storefront.yml) |

## Technical toolkit

| Core stack | Engineering practices |
| --- | --- |
| Node.js, Express, React, TypeScript, JavaScript | REST API design, WebSockets, role-based access |
| MongoDB, Redis, PostgreSQL, MySQL | Query optimization, indexing, background jobs, idempotency |
| Docker, GitHub Actions, Nginx, PM2 | Build verification, deployments, debugging and performance tuning |
| Python, FastAPI, LangGraph, Go, Flutter | Integration services, applied AI and cross-platform applications |

**Open to Full Stack AI, MERN, Backend and Software Engineer roles across India and remote.**  
[Connect on LinkedIn](https://www.linkedin.com/in/dhiraj-ray-849084189/)
