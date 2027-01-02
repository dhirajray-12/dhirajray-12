import os,uuid
import pytest
from agentflow.store import pool,redis_client,new_session,session_id,create_run,get_run,process,review,dispatch
from agentflow.retrieval import seed,hybrid
pytestmark=pytest.mark.skipif(os.getenv("INTEGRATION")!="1",reason="Requires PostgreSQL/pgvector and Redis")
def test_persistence_queue_and_idempotency():
    p=pool();p.open(wait=True);r=redis_client()
    try:
        with p.connection() as c:
            seed(c); a=session_id(c,new_session(c)); b=session_id(c,new_session(c)); key=uuid.uuid4().hex
            row=create_run(c,a,"refund subscription",key);rid=row["id"]
            assert create_run(c,a,"refund subscription",key)["id"]==rid
            assert get_run(c,b,rid) is None
            assert hybrid(c,"password reset")[0]["id"]=="KB-102"
            assert dispatch(c,r)>=1
        with p.connection() as c:
            process(c,rid);process(c,rid); row=get_run(c,a,rid)
            assert row["status"]=="pending"
            assert review(c,b,rid,True) is None
            accepted=review(c,a,rid,True)
            assert accepted["status"]=="approved"
            assert review(c,a,rid,False)["status"]=="approved"
            assert c.execute("SELECT count(*) AS c FROM receipts WHERE run_id=%s",(rid,)).fetchone()["c"]==1
    finally:p.close();r.close()
