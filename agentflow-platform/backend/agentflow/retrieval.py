"""Hybrid lexical + vector ranking. Hash embeddings are lexical, never called semantic."""
import hashlib, re, math, json
from pathlib import Path
from collections import Counter
import httpx
from .config import OLLAMA_URL, EMBED_MODEL
DATA = json.loads(Path(__file__).with_name("knowledge.json").read_text())
STOP = set("a an the i my me we our you your is are was were be been to of for from on in at it and or can could would should how do does did with what when where why please help need want have has had this that about after before".split())
def tokens(s): return [t for t in re.findall(r"[a-z0-9]+", s.lower()) if t not in STOP]
def embedding(text):
    if EMBED_MODEL:
        r = httpx.post(OLLAMA_URL+"/api/embed", json={"model":EMBED_MODEL,"input":text,"dimensions":384}, timeout=20)
        r.raise_for_status()
        v = r.json()["embeddings"][0]
        if len(v)!=384 or not all(math.isfinite(x) for x in v): raise ValueError("Expected 384 finite float dimensions")
        return v
    v = [0.0]*384
    for t,n in Counter(tokens(text)).items():
        h=hashlib.blake2b(t.encode(),digest_size=8).digest()
        v[int.from_bytes(h[:4],"big")%384] += (1 if h[4]&1 else -1)*(1+math.log(n))
    norm=math.sqrt(sum(x*x for x in v))
    return [x/norm for x in v] if norm else v
PROVIDER = "ollama:"+EMBED_MODEL if EMBED_MODEL else "hash-lexical-384"
def seed(conn):
    for d in DATA:
        conn.execute("""INSERT INTO knowledge(id,title,body,intent,tags,embedding,embedding_provider) VALUES (%s,%s,%s,%s,%s,%s::vector,%s)
        ON CONFLICT(id) DO UPDATE SET title=excluded.title,body=excluded.body,intent=excluded.intent,tags=excluded.tags,embedding=excluded.embedding,embedding_provider=excluded.embedding_provider""",
        (d["id"],d["title"],d["body"],d["intent"],d["tags"],str(embedding(d["title"]+" "+d["tags"]+" "+d["body"])),PROVIDER))
def bm25(query, corpus=DATA):
    terms=set(tokens(query)); docs=[(d,tokens(d["title"]+" "+d["tags"]+" "+d["body"])) for d in corpus]
    avg=sum(len(t) for d,t in docs)/max(1,len(docs)); out=[]
    for d,t in docs:
        score=0
        for term in sorted(terms):
            tf=t.count(term)
            if tf:
                df=sum(term in x for _,x in docs); score+=math.log(1+(len(docs)-df+.5)/(df+.5))*tf*2.2/(tf+1.2*(.25+.75*len(t)/avg))
        if score>0: out.append({**d,"score":round(score,4)})
    return sorted(out,key=lambda d:(-d["score"],d["id"]))[:3]
def hybrid(conn,query):
    lexical=bm25(query)
    # No lexical evidence in hash mode -> abstain rather than treating hash collisions as evidence.
    if not lexical and not EMBED_MODEL: return []
    q=embedding(query)
    if not any(q): return lexical
    vector=conn.execute("""SELECT id,title,body,intent,tags,1-(embedding <=> %s::vector) AS similarity
      FROM knowledge WHERE embedding_provider=%s ORDER BY embedding <=> %s::vector LIMIT 5""",(str(q),PROVIDER,str(q))).fetchall()
    scores={}; items={}; lex={d["id"]:d["score"] for d in lexical}
    for weight,rows in [(2,lexical),(1,[dict(x) for x in vector if x["similarity"] is not None and x["similarity"]>=.25 and (EMBED_MODEL or x["id"] in lex)])]:
        for i,d in enumerate(rows):
            items[d["id"]]=d; scores[d["id"]]=scores.get(d["id"],0)+weight/(10+i+1)
    return [{**items[k],"score":round(scores[k],4),"lexical_score":lex.get(k,0)} for k in sorted(scores,key=lambda k:(-scores[k],k))[:3]]
