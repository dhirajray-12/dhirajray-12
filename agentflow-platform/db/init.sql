-- Local Docker initialization only; no alteration of an existing hosted database.
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS sessions (id uuid PRIMARY KEY, token_hash text UNIQUE NOT NULL, created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS knowledge (id text PRIMARY KEY, title text NOT NULL, body text NOT NULL, intent text NOT NULL, tags text NOT NULL, embedding vector(384) NOT NULL, embedding_provider text NOT NULL, search tsvector GENERATED ALWAYS AS (to_tsvector('english', title || ' ' || tags || ' ' || body)) STORED);
CREATE INDEX IF NOT EXISTS knowledge_search ON knowledge USING gin(search);
CREATE INDEX IF NOT EXISTS knowledge_vector ON knowledge USING hnsw (embedding vector_cosine_ops);
CREATE TABLE IF NOT EXISTS runs (id uuid PRIMARY KEY, session_id uuid NOT NULL REFERENCES sessions(id) ON DELETE CASCADE, request_key text NOT NULL, query text NOT NULL, status text NOT NULL CHECK (status IN ('queued','answered','pending','escalated','approved','rejected','failed')), result jsonb, created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now(), UNIQUE(session_id,request_key));
ALTER TABLE runs ADD COLUMN IF NOT EXISTS attempts integer NOT NULL DEFAULT 0;
CREATE INDEX IF NOT EXISTS runs_session ON runs(session_id, created_at DESC);
CREATE TABLE IF NOT EXISTS outbox (id bigserial PRIMARY KEY, run_id uuid UNIQUE NOT NULL REFERENCES runs(id) ON DELETE CASCADE, sent_at timestamptz);
CREATE TABLE IF NOT EXISTS receipts (run_id uuid PRIMARY KEY REFERENCES runs(id) ON DELETE CASCADE, action text NOT NULL, created_at timestamptz NOT NULL DEFAULT now());
