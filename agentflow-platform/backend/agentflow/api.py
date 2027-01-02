import asyncio,json,uuid,os
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI,HTTPException,Header,Request,Depends
from fastapi.encoders import jsonable_encoder
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel,Field
from .store import pool,redis_client,new_session,session_id,create_run,get_run,review
from .retrieval import seed,PROVIDER,bm25
from .graph import make_graph
from .config import FRONTEND_ORIGIN
p=pool();r=redis_client()
@asynccontextmanager
async def lifespan(app):
    p.open(wait=True)
    with p.connection() as conn:seed(conn)
    r.ping()
    yield
    p.close();r.close()
app=FastAPI(title="AgentFlow API",version="2.0.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=[FRONTEND_ORIGIN],allow_methods=["GET","POST"],allow_headers=["Authorization","Content-Type","Idempotency-Key"])
def limiter(key,limit,seconds):
    n=r.eval("local n=redis.call('INCR',KEYS[1]); if n==1 then redis.call('EXPIRE',KEYS[1],ARGV[1]) end; return n",1,"agentflow:limit:"+key,seconds)
    if n>limit:raise HTTPException(429,"Rate limit; try later")
def auth(authorization:str|None=Header(None)):
    if not authorization or not authorization.startswith("Bearer ") or len(authorization)>200:raise HTTPException(401,"Session required")
    with p.connection() as conn:sid=session_id(conn,authorization[7:])
    if not sid:raise HTTPException(401,"Invalid session")
    return sid
class RunInput(BaseModel):
    query:str=Field(min_length=1,max_length=1200)
class ReviewInput(BaseModel):
    approve:bool
@app.get("/api/health")
def health():
    with p.connection() as conn:conn.execute("SELECT 1")
    r.ping();return {"status":"ok","engine":"langgraph","embedding_provider":PROVIDER,"queue":"redis-streams","store":"postgresql","worker":"online" if r.exists("agentflow:worker:heartbeat") else "not-seen"}
@app.post("/api/session",status_code=201)
def session(request:Request):
    limiter("session:"+(request.client.host if request.client else "unknown"),20,60)
    with p.connection() as conn:token=new_session(conn)
    return {"token":token}
@app.post("/api/runs",status_code=202)
def submit(data:RunInput,sid=Depends(auth),idempotency_key:str=Header(min_length=8,max_length=100)):
    limiter(str(sid),30,60)
    try:
        with p.connection() as conn:
            query=data.query.strip()
            if not query:raise ValueError("Blank query")
            return create_run(conn,sid,query,idempotency_key)
    except ValueError as exc:raise HTTPException(409,str(exc))
@app.get("/api/runs")
def history(sid=Depends(auth)):
    with p.connection() as conn:return conn.execute("SELECT id,query,status,result,created_at FROM runs WHERE session_id=%s ORDER BY created_at DESC LIMIT 30",(sid,)).fetchall()
@app.get("/api/runs/{rid}")
def detail(rid:uuid.UUID,sid=Depends(auth)):
    with p.connection() as conn:row=get_run(conn,sid,rid)
    if not row:raise HTTPException(404,"Run not found")
    return row
@app.get("/api/runs/{rid}/events")
async def events(rid:uuid.UUID,request:Request,sid=Depends(auth)):
    def read():
        with p.connection() as conn:return get_run(conn,sid,rid)
    if not await asyncio.to_thread(read):raise HTTPException(404,"Run not found")
    async def stream():
        last=0
        for _ in range(60):
            if await request.is_disconnected():return
            row=await asyncio.to_thread(read)
            for e in (row["result"] or {}).get("events",[])[last:]:
                yield "event: trace\ndata: "+json.dumps(e)+"\n\n";last+=1
            if row["status"]!="queued":
                yield "event: result\ndata: "+json.dumps(jsonable_encoder(row))+"\n\n";return
            yield ": waiting\n\n";await asyncio.sleep(1)
        yield 'event: timeout\ndata: {"status":"queued"}\n\n'
    return StreamingResponse(stream(),media_type="text/event-stream",headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"})
@app.post("/api/runs/{rid}/review")
def approve(rid:uuid.UUID,data:ReviewInput,sid=Depends(auth)):
    try:
        with p.connection() as conn:row=review(conn,sid,rid,data.approve)
    except ValueError as exc:raise HTTPException(409,str(exc))
    if not row:raise HTTPException(404,"Run not found")
    return row
@app.get("/api/evaluation")
def evaluation():
    cases=json.loads(Path(__file__).with_name("evaluation.json").read_text()); g=make_graph(bm25,model="")
    rows=[]
    for query,expected,action in cases:
        x=g.invoke({"query":query,"events":[]}); ids=[s["id"] for s in x["sources"]]
        rows.append({"query":query,"expected":expected,"rank":ids.index(expected)+1 if expected in ids else 0,"actual":ids[0] if ids else None,"expectedAction":action,"actualAction":x["decision"]["action"]})
    return {"rows":rows,"note":"Curated BM25 baseline, not hybrid or model validation."}
static_dir=Path(os.getenv("STATIC_DIR","/app/web"))
if static_dir.is_dir():app.mount("/",StaticFiles(directory=static_dir,html=True),name="website")
