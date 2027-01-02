import os,uuid,time,httpx
import pytest
pytestmark=pytest.mark.skipif(os.getenv("E2E")!="1",reason="Requires the running Compose stack")
def test_website_and_real_worker():
    base=os.getenv("API_URL","http://127.0.0.1:8000")
    with httpx.Client(base_url=base,timeout=75) as client:
        assert "AgentFlow AI" in client.get("/").text
        assert client.get("/api/health").json()["queue"]=="redis-streams"
        token=client.post("/api/session").json()["token"]
        other=client.post("/api/session").json()["token"]
        headers={"Authorization":"Bearer "+token,"Idempotency-Key":uuid.uuid4().hex}
        r=client.post("/api/runs",headers=headers,json={"query":"refund subscription"});assert r.status_code==202
        rid=r.json()["id"]
        assert client.post("/api/runs",headers=headers,json={"query":"refund subscription"}).json()["id"]==rid
        assert client.post("/api/runs",headers=headers,json={"query":"another question"}).status_code==409
        assert client.get("/api/runs/"+rid,headers={"Authorization":"Bearer "+other}).status_code==404
        with client.stream("GET",f"/api/runs/{rid}/events",headers=headers) as stream:
            assert stream.status_code==200
            raw="".join(stream.iter_text())
        assert "event: trace" in raw and "event: result" in raw
        r=client.get("/api/runs/"+rid,headers=headers).json()
        assert r["status"]=="pending"
        a=client.post(f"/api/runs/{rid}/review",headers=headers,json={"approve":True}).json()
        b=client.post(f"/api/runs/{rid}/review",headers=headers,json={"approve":False}).json()
        assert a["status"]==b["status"]=="approved" and a["result"]["receipt"]==b["result"]["receipt"]
        assert len(client.get("/api/evaluation").json()["rows"])==24
