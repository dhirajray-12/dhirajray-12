from agentflow.graph import make_graph,decision
from agentflow.retrieval import bm25,embedding
import math
def test_grounded():
    r=make_graph(bm25,model="").invoke({"query":"password reset email spam","events":[]})
    assert r["status"]=="answered" and "[KB-102]" in r["answer"]
    assert [e["sequence"] for e in r["events"]]==list(range(1,6))
def test_review_and_abstention():
    g=make_graph(bm25,model="")
    assert g.invoke({"query":"refund subscription","events":[]})["status"]=="pending"
    assert g.invoke({"query":"weather on Neptune","events":[]})["status"]=="escalated"
def test_hash_embedding():
    a=embedding("refund refund subscription")
    assert len(a)==384 and abs(math.sqrt(sum(t*t for t in a))-1)<1e-8
    assert a==embedding("refund refund subscription")
def test_mcp():
    from agentflow.mcp_server import search_support_policies,inspect_support_policy
    assert search_support_policies("password reset")[0]["id"]=="KB-102"
    assert inspect_support_policy("delete personal data")["action"]=="privacy_review"

def test_curated_evaluation():
    import json
    from pathlib import Path
    rows=json.loads((Path(__file__).parents[1]/"agentflow"/"evaluation.json").read_text())
    g=make_graph(bm25,model="")
    for query,expected,action in rows:
        r=g.invoke({"query":query,"events":[]})
        assert r["decision"]["action"]==action,query
        if expected:assert expected in [d["id"] for d in r["sources"]]
        else:assert r["status"]=="escalated"

def test_model_isolation_and_fallback(monkeypatch):
    import agentflow.graph as module
    def response(*args,**kwargs):
        raise RuntimeError("model unavailable")
    monkeypatch.setattr(module.httpx,"post",response)
    g=make_graph(bm25,model="local-test")
    assert g.invoke({"query":"password reset email","events":[]})["model_mode"]=="extractive-fallback"
    assert g.invoke({"query":"refund subscription","events":[]})["model_mode"]=="extractive"

def test_mcp_stdio_protocol():
    import asyncio,sys,os
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    async def verify():
        params=StdioServerParameters(command=sys.executable,args=["-m","agentflow.mcp_server"],env=dict(os.environ))
        async with stdio_client(params) as (read,write):
            async with ClientSession(read,write) as session:
                await session.initialize()
                tools=await session.list_tools()
                assert {t.name for t in tools.tools}=={"search_support_policies","inspect_support_policy"}
                result=await session.call_tool("search_support_policies",{"query":"password reset"})
                assert not result.isError
                assert "KB-102" in str(result.content)
    asyncio.run(verify())
