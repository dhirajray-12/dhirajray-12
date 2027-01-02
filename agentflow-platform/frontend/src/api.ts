export type Event={sequence:number;stage:string;detail:string;at_ms?:number};
export type Source={id:string;title:string;body:string;score:number;lexical_score?:number};
export type Decision={action:string;risk:string;reason:string};
export type Result={query:string;sources:Source[];decision:Decision;answer:string;status:string;events:Event[];model_mode:string;receipt?:{key:string;result:string}};
export type Run={id:string;query:string;status:string;result:Result|null;created_at:string};
export type Health={status:string;engine:string;embedding_provider:string;queue:string;store:string;worker:string};
export type EvalRow={query:string;expected:string|null;rank:number;actual:string|null;expectedAction:string;actualAction:string};
let token:string|null=sessionStorage.getItem('agentflow:v2:token');
const headers=()=>({'Content-Type':'application/json',...(token?{Authorization:'Bearer '+token}:{})});
async function request<T>(path:string,init:RequestInit={}):Promise<T>{
 const response=await fetch('/api'+path,{...init,headers:{...headers(),...init.headers}});
 if(!response.ok){const body=await response.json().catch(()=>({detail:response.statusText}));throw Error(typeof body.detail==='string'?body.detail:'Request failed: '+response.status)}
 return response.json() as Promise<T>;
}
export async function openSession(){
 if(token){try{await request('/runs');return;}catch{token=null;sessionStorage.removeItem('agentflow:v2:token');}}
 const r=await request<{token:string}>('/session',{method:'POST'});token=r.token;sessionStorage.setItem('agentflow:v2:token',token);
}
export const health=()=>request<Health>('/health');
export const history=()=>request<Run[]>('/runs');
export const detail=(id:string)=>request<Run>('/runs/'+id);
export const submit=(query:string,key:string)=>request<Run>('/runs',{method:'POST',headers:{'Idempotency-Key':key},body:JSON.stringify({query})});
export const review=(id:string,approve:boolean)=>request<Run>('/runs/'+id+'/review',{method:'POST',body:JSON.stringify({approve})});
export const evaluate=()=>request<{rows:EvalRow[];note:string}>('/evaluation');
export async function stream(id:string,onTrace:(event:Event)=>void,signal:AbortSignal){
 const res=await fetch('/api/runs/'+id+'/events',{headers:headers(),signal});if(!res.ok||!res.body)throw Error('Could not connect to trace stream');
 const reader=res.body.getReader(),decoder=new TextDecoder();let buffer='';
 try{for(;;){const {done,value}=await reader.read();if(done)break;buffer+=decoder.decode(value,{stream:true});let i:number;
  while((i=buffer.indexOf('\n\n'))>=0){const frame=buffer.slice(0,i);buffer=buffer.slice(i+2);const kind=frame.match(/^event: (.+)$/m)?.[1],data=frame.match(/^data: (.+)$/m)?.[1];if(!data)continue;if(kind==='trace')onTrace(JSON.parse(data));if(kind==='result')return JSON.parse(data) as Run;if(kind==='timeout')throw Error('Still queued. Select the run in history to reconnect.');}
 }}finally{await reader.cancel().catch(()=>{});}
 return detail(id);
}
