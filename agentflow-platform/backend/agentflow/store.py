import hashlib,secrets,uuid
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from psycopg_pool import ConnectionPool
from redis import Redis
from .config import DATABASE_URL, REDIS_URL
from .retrieval import seed,hybrid
from .graph import make_graph
def pool():return ConnectionPool(DATABASE_URL,min_size=1,max_size=5,kwargs={"row_factory":dict_row},open=False)
def redis_client():return Redis.from_url(REDIS_URL,decode_responses=True,socket_connect_timeout=3,socket_timeout=5)
def digest(token):return hashlib.sha256(token.encode()).hexdigest()
def new_session(conn):
    token=secrets.token_urlsafe(32); sid=uuid.uuid4()
    conn.execute("INSERT INTO sessions(id,token_hash) VALUES(%s,%s)",(sid,digest(token)))
    return token
def session_id(conn,token):
    r=conn.execute("SELECT id FROM sessions WHERE token_hash=%s",(digest(token),)).fetchone()
    return r["id"] if r else None
def create_run(conn,sid,query,key):
    ident=uuid.uuid4()
    row=conn.execute("""INSERT INTO runs(id,session_id,query,request_key,status) VALUES(%s,%s,%s,%s,'queued')
      ON CONFLICT(session_id,request_key) DO NOTHING RETURNING id,query,status,result,created_at""",(ident,sid,query,key)).fetchone()
    if row:
        conn.execute("INSERT INTO outbox(run_id) VALUES(%s)",(ident,));return row
    row=conn.execute("SELECT id,query,status,result,created_at FROM runs WHERE session_id=%s AND request_key=%s",(sid,key)).fetchone()
    if row["query"]!=query:raise ValueError("Idempotency key already used for another request")
    return row
def get_run(conn,sid,rid):
    return conn.execute("SELECT id,query,status,result,created_at FROM runs WHERE session_id=%s AND id=%s",(sid,rid)).fetchone()
def process(conn,rid):
    row=conn.execute("SELECT id,query,status FROM runs WHERE id=%s FOR UPDATE",(rid,)).fetchone()
    if not row or row["status"]!="queued":return
    try:
        result=make_graph(lambda q:hybrid(conn,q)).invoke({"query":row["query"],"events":[]})
    except Exception as exc:
        # Transaction rolls back on storage failure; worker retries rather than silently losing the request.
        raise RuntimeError("workflow execution failed") from exc
    conn.execute("UPDATE runs SET status=%s,result=%s,updated_at=now() WHERE id=%s",(result["status"],Jsonb(result),rid))
def review(conn,sid,rid,approve):
    row=conn.execute("SELECT id,query,status,result,created_at FROM runs WHERE session_id=%s AND id=%s FOR UPDATE",(sid,rid)).fetchone()
    if not row:return None
    if row["status"] not in ("pending","approved","rejected"):raise ValueError("Only pending reviews can be resolved")
    if row["status"]!="pending":return row
    result=row["result"];status="approved" if approve else "rejected"
    if approve:
        conn.execute("INSERT INTO receipts(run_id,action) VALUES(%s,%s) ON CONFLICT DO NOTHING",(rid,result["decision"]["action"]))
        result["receipt"]={"key":str(rid)+":"+result["decision"]["action"],"result":"Synthetic specialist review recorded; no external operation."}
    result["status"]=status
    result["events"].append({"sequence":len(result["events"])+1,"stage":"Human review","detail":"Approved sandbox task" if approve else "Rejected; no operation."})
    conn.execute("UPDATE runs SET status=%s,result=%s,updated_at=now() WHERE id=%s",(status,Jsonb(result),rid))
    return {**row,"status":status,"result":result}
def dispatch(conn,redis):
    jobs=conn.execute("SELECT id,run_id FROM outbox WHERE sent_at IS NULL ORDER BY id LIMIT 50 FOR UPDATE SKIP LOCKED").fetchall()
    for j in jobs:
        redis.xadd("agentflow:jobs",{"run_id":str(j["run_id"])})
        conn.execute("UPDATE outbox SET sent_at=now() WHERE id=%s",(j["id"],))
    return len(jobs)

def record_failure(conn,rid):
    row=conn.execute("SELECT status,attempts FROM runs WHERE id=%s FOR UPDATE",(rid,)).fetchone()
    if not row or row["status"]!="queued":return True
    attempts=row["attempts"]+1
    if attempts>=3:
        result={"query":"","sources":[],"decision":{"action":"human_escalation","risk":"Medium","reason":"Workflow failed after three attempts."},"answer":"Workflow unavailable. Submit a new request later.","status":"failed","events":[{"sequence":1,"stage":"Failure","detail":"Retry budget exhausted."}],"model_mode":"unavailable"}
        conn.execute("UPDATE runs SET status='failed',attempts=%s,result=%s,updated_at=now() WHERE id=%s",(attempts,Jsonb(result),rid))
        return True
    conn.execute("UPDATE runs SET attempts=%s,updated_at=now() WHERE id=%s",(attempts,rid))
    return False
