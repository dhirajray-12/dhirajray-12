// Local-only reference backend. No paid services, no credentials, no real support tools.
import http from 'node:http';
import {readFile} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {randomUUID} from 'node:crypto';
import {draftWithLocalModel} from './model.mjs';
import {run,resolve,evaluate} from '../docs/agentflow/engine.mjs';
const assets=new Map([['/','index.html'],['/index.html','index.html'],['/style.css','style.css'],['/engine.mjs','engine.mjs'],['/ui.mjs','ui.mjs']]);
const mime={"html":"text/html; charset=UTF-8","css":"text/css; charset=UTF-8","mjs":"text/javascript; charset=UTF-8"};
const root=new URL('../docs/agentflow/',import.meta.url);
export function createServer(){
 const records=new Map();
 const json=(res,status,data)=>{res.writeHead(status,{'content-type':'application/json','cache-control':'no-store','x-content-type-options':'nosniff'});res.end(JSON.stringify(data));};
 async function body(req){let bytes=0,parts=[];for await(const c of req){bytes+=c.length;if(bytes>8192)throw Object.assign(Error('Request too large'),{status:413});parts.push(c);}try{return JSON.parse(Buffer.concat(parts).toString('utf8'));}catch{throw Object.assign(Error('Invalid JSON'),{status:400});}}
 return http.createServer(async(req,res)=>{
 try{
  const u=new URL(req.url,'http://localhost');const path=u.pathname;
  // Browser-origin guard for loopback service; no CORS and no cross-site mutations.
  if(req.method==='POST'&&(req.headers['sec-fetch-site']==='cross-site'||(req.headers.origin&&req.headers.origin!=='http://'+req.headers.host)))return json(res,403,{error:'Cross-origin request denied'});
  if(req.method==='GET'&&assets.has(path)){const file=assets.get(path);res.writeHead(200,{'content-type':mime[file.split('.').at(-1)],'x-content-type-options':'nosniff','content-security-policy':"default-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"});return res.end(await readFile(new URL(file,root)));}
  if(req.method==='GET'&&path==='/api/health')return json(res,200,{mode:'local-reference',status:'ok'});
  if(req.method==='GET'&&path==='/api/evaluation')return json(res,200,evaluate());
  if(req.method==='POST'&&path==='/api/runs'){
   const input=await body(req);if(typeof input?.query!=='string'||!input.query.trim()||input.query.length>1200)return json(res,400,{error:'query must be 1–1200 characters'});
   const r=run(input.query,randomUUID());records.set(r.id,r);if(records.size>1000)records.delete(records.keys().next().value);
   if(req.headers.accept?.includes('text/event-stream')){
    res.writeHead(200,{'content-type':'text/event-stream','cache-control':'no-cache','x-content-type-options':'nosniff'});
    for(const event of r.events)res.write('event: trace\ndata: '+JSON.stringify(event)+'\n\n');
    return res.end('event: result\ndata: '+JSON.stringify(r)+'\n\n');
   }
   return json(res,201,r);
  }
  const draft=path.match(/^\/api\/runs\/([a-f0-9-]{36})\/draft$/);
  if(req.method==='POST'&&draft){const record=records.get(draft[1]);if(!record)return json(res,404,{error:'Unknown run'});return json(res,200,await draftWithLocalModel(record));}
  const m=path.match(/^\/api\/runs\/([a-f0-9-]{36})\/review$/);
  if(req.method==='POST'&&m){const record=records.get(m[1]);if(!record)return json(res,404,{error:'Unknown run'});const input=await body(req);if(typeof input?.approve!=='boolean')return json(res,400,{error:'approve must be boolean'});const current=records.get(m[1]);if(!current)return json(res,404,{error:'Unknown run'});const resolved=resolve(current,input.approve);records.set(m[1],resolved);return json(res,200,resolved);}
  return json(res,404,{error:'Not found'});
 }catch(e){if(!res.headersSent)json(res,e.status||500,{error:e.status?e.message:'Internal error'});else res.end();}
 });
}
if(process.argv[1]===fileURLToPath(import.meta.url)){const port=Number(process.env.PORT||8080);createServer().listen(port,'127.0.0.1',()=>console.log('AgentFlow local website: http://127.0.0.1:'+port));}
