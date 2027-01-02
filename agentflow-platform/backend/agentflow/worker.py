"""Redis Streams worker with transactional outbox, pending claim and idempotent DB updates."""
import os,time,uuid,logging
from redis.exceptions import ResponseError
from .store import pool,redis_client,dispatch,process,record_failure
log=logging.getLogger("agentflow.worker")
def ensure_group(r):
    try:r.xgroup_create("agentflow:jobs","workers","0",mkstream=True)
    except ResponseError as e:
        if "BUSYGROUP" not in str(e):raise
def handle(p,r,mid,data):
    try:
        with p.connection() as conn:process(conn,uuid.UUID(data["run_id"]))
        r.xack("agentflow:jobs","workers",mid)
        r.xdel("agentflow:jobs",mid)
    except Exception:
        log.exception("Job failed; retry budget tracked")
        try:
            with p.connection() as conn:terminal=record_failure(conn,uuid.UUID(data["run_id"]))
            if terminal:
                r.xack("agentflow:jobs","workers",mid)
                r.xdel("agentflow:jobs",mid)
        except Exception:log.exception("Failure record could not be persisted; leaving pending")
def main():
    logging.basicConfig(level=logging.INFO);p=pool();p.open(wait=True);r=redis_client();ensure_group(r);consumer=os.getenv("HOSTNAME",uuid.uuid4().hex)
    cursor="0-0"
    while True:
        try:
            r.set("agentflow:worker:heartbeat",str(time.time()),ex=120)
            with p.connection() as conn:dispatch(conn,r)
            claimed=r.xautoclaim("agentflow:jobs","workers",consumer,60000,cursor,count=10)
            cursor=claimed[0]
            for mid,data in claimed[1]:handle(p,r,mid,data)
            for _,jobs in r.xreadgroup("workers",consumer,{"agentflow:jobs":">"},count=5,block=1000):
                for mid,data in jobs:handle(p,r,mid,data)
        except Exception:log.exception("Worker retry");time.sleep(2)
if __name__=="__main__":main()
