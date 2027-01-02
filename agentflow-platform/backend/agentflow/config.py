import os
from urllib.parse import quote
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://agentflow:agentflow@localhost:5432/agentflow")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
if os.getenv("DB_HOST"):
    DATABASE_URL = "postgresql://agentflow:"+quote(os.environ["DB_PASSWORD"],safe="")+"@"+os.environ["DB_HOST"]+":5432/agentflow?sslmode="+os.getenv("DB_SSLMODE","require")
if os.getenv("REDIS_HOST"):
    REDIS_URL = ("rediss" if os.getenv("REDIS_TLS")=="1" else "redis")+"://:"+quote(os.environ["REDIS_PASSWORD"],safe="")+"@"+os.environ["REDIS_HOST"]+":6379/0"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "")
EMBED_MODEL = os.getenv("EMBED_MODEL", "")
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
