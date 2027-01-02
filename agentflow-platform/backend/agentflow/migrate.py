"""One-off schema migration for an explicitly provisioned, new AgentFlow database."""
from pathlib import Path
import os
import psycopg
from .config import DATABASE_URL
def main():
    path=Path(os.getenv("SCHEMA_PATH","/app/db/init.sql"))
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(path.read_text())
if __name__=="__main__":main()
