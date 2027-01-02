// AgentFlow: pure, deterministic workflow core shared by browser and HTTP service.
export const knowledge = [
 {id:'KB-101',title:'Subscription refunds',tags:'refund cancellation cancel charge reimbursement money back',body:'Monthly subscriptions qualify for a refund within 14 days of the initial payment. Refunds require an order reference and approval by a billing specialist. Never initiate a refund without approval.',intent:'refund'},
 {id:'KB-102',title:'Account access recovery',tags:'password login sign in locked access account reset recovery',body:'Use the password reset link on the sign-in page. If the email does not arrive, check spam and verify the registered email. Support must never request passwords or one-time codes.',intent:'access'},
 {id:'KB-103',title:'Duplicate charges',tags:'duplicate twice double charged billing payment invoice',body:'Duplicate charges should be investigated using the transaction reference. A billing specialist must verify both charges before any refund request is opened.',intent:'refund'},
 {id:'KB-104',title:'Order delivery and tracking',tags:'delivery shipping dispatch package parcel tracking shipment order',body:'Standard delivery takes 3–5 business days after dispatch. Open the order history and select Track shipment. A delayed or missing parcel can be escalated to logistics.',intent:'delivery'},
 {id:'KB-105',title:'Service availability',tags:'outage error unavailable down incident status 503',body:'Check the public status page first. If the service is degraded, record the affected feature, error message and approximate start time. Escalate recurring issues to technical support.',intent:'incident'},
 {id:'KB-106',title:'Cancellation and plan changes',tags:'plan upgrade downgrade cancel subscription renew pricing',body:'Plans can be changed from Billing settings. Cancellation stops the next renewal; the current period remains active. For refunds, follow the subscription refund procedure.',intent:'plan'},
 {id:'KB-107',title:'Personal data requests',tags:'privacy delete erase data export gdpr personal information',body:'Requests to export or delete personal data require verified identity and privacy-team review. Do not include sensitive personal information in the support transcript.',intent:'privacy'},
 {id:'KB-108',title:'Invoice copies',tags:'receipt invoice tax gst billing copy download',body:'Download invoices from Billing → Invoice history. If an invoice is missing, submit its month and order reference to support. Never share card details.',intent:'invoice'},
 {id:'KB-109',title:'Changing the delivery address',tags:'address shipping change delivery location',body:'Delivery addresses can be changed before dispatch. Once dispatched, contact logistics. A support agent must verify control of the order before changing the address.',intent:'address'},
 {id:'KB-110',title:'Two-factor authentication',tags:'2fa mfa verification authenticator code authentication',body:'Use your authenticator or saved recovery code. If neither is available, request account recovery through the official support channel. Never disclose an active verification code.',intent:'access'},
 {id:'KB-111',title:'Usage limits',tags:'quota limit usage credits rate throttled 429',body:'Usage limits reset at the beginning of the billing period. Review plan usage before upgrading. If requests receive rate-limit errors, wait before retrying.',intent:'plan'},
 {id:'KB-112',title:'Damaged orders',tags:'damaged broken defective replacement return item',body:'Report a damaged item within seven days of delivery. Provide the order reference and a description. Logistics reviews replacement or return eligibility.',intent:'delivery'}
];
const stop=new Set('a an the i my me we our you your is are was were be been to of for from on in at it and or can could would should how do does did with what when where why please help need want have has had this that about after before'.split(' '));
export function terms(s){return (String(s).toLowerCase().match(/[a-z0-9]+/g)||[]).filter(x=>!stop.has(x));}
const docs=knowledge.map(d=>({...d,t:terms(d.title+' '+d.tags+' '+d.body)}));
export function retrieve(query,limit=3){
 const q=[...new Set(terms(query))];const avg=docs.reduce((s,d)=>s+d.t.length,0)/docs.length;
 return docs.map(d=>{let score=0;for(const term of q){const tf=d.t.filter(x=>x===term).length;if(!tf)continue;const df=docs.filter(x=>x.t.includes(term)).length;const idf=Math.log(1+(docs.length-df+.5)/(df+.5));score+=idf*(tf*2.2)/(tf+1.2*(.25+.75*d.t.length/avg));}return {id:d.id,title:d.title,body:d.body,intent:d.intent,score};}).filter(d=>d.score>0).sort((a,b)=>b.score-a.score||a.id.localeCompare(b.id)).slice(0,limit);
}
export const scenarios=[
 {name:'Duplicate payment',query:'I was charged twice for order AF-204. Can you refund the duplicate charge?',subtitle:'Billing · approval required'},
 {name:'Account recovery',query:'I am locked out and the password reset email is not arriving.',subtitle:'Identity · grounded answer'},
 {name:'Late delivery',query:'Where is my parcel? The shipment tracking still shows dispatched.',subtitle:'Logistics · grounded answer'},
 {name:'Privacy request',query:'Please delete my personal data and account.',subtitle:'Privacy · specialist approval'},
 {name:'Unknown request',query:'What is the weather on Neptune?',subtitle:'Low evidence · escalation'},
 {name:'Plan upgrade',query:'How do I upgrade my plan and check usage limits?',subtitle:'Subscription · self-service'}
];
export function policy(query,sources){
 // Trusted control-plane policy is independent of any answer generator.
 const s=query.toLowerCase();
 if(/\b(delete|erase|export)\b.{0,45}\b(data|account|information)\b|\b(privacy|gdpr)\b/.test(s))return {action:'privacy_review',risk:'High',reason:'Privacy requests require verified identity and specialist review.'};
 if(/\b(refund|reimburse|reimbursement|money back|charged twice|double charged|duplicate charge|duplicate payment)\b/.test(s))return {action:'billing_review',risk:'High',reason:'Refund-related requests cannot execute without billing approval.'};
 if(/\b(change|update)\b.{0,35}\b(address)\b/.test(s))return {action:'logistics_review',risk:'Medium',reason:'Address changes require ownership verification.'};
 if(!sources.length||sources[0].score<1.1)return {action:'human_escalation',risk:'Medium',reason:'Insufficient knowledge-base evidence; no unsupported answer.'};
 if(sources[0].intent==='privacy'||sources[0].intent==='refund'||sources[0].intent==='address')return {action:({privacy:'privacy_review',refund:'billing_review',address:'logistics_review'})[sources[0].intent],risk:'High',reason:'Matched policy requires a specialist review.'};
 return {action:'answer_only',risk:'Low',reason:'Read-only explanation with cited policy; no external actions.'};
}
export function run(query,id='AF-'+Math.random().toString(36).slice(2,8).toUpperCase()){
 query=String(query).trim().slice(0,1200);if(!query)throw Error('Enter a support request.');
 const start=performance.now(), events=[]; const emit=(stage,detail)=>events.push({sequence:events.length+1,stage,detail,ms:Math.round((performance.now()-start)*100)/100});
 emit('Intake','Validated support request.');const sources=retrieve(query);emit('Retriever',sources.length?('Ranked '+sources.length+' cited passages via BM25.'):'No matching passages.');
 const decision=policy(query,sources);emit('Policy guard',decision.reason);
 const answer=decision.action==='human_escalation'?'I could not find enough evidence in the support knowledge base. I recommend a human support specialist.':sources.length? sources[0].body+' ['+sources[0].id+']':'A specialist needs to review this request. No action has been taken.';
 emit('Grounded responder',sources.length&&decision.action!=='human_escalation'?'Extracted a cited response from '+sources[0].id+'.':'Abstained from an unsupported answer.');
 const pending=decision.action!=='answer_only'&&decision.action!=='human_escalation';
 emit('Router',pending?'Paused for human approval.':decision.action==='human_escalation'?'Escalation suggested; no external ticket created.':'Read-only response completed.');
 return {id,query,sources,decision,answer,status:pending?'pending':decision.action==='human_escalation'?'escalated':'answered',events,created:new Date().toISOString(),receipt:null};
}
export function resolve(run,accept){
 if(run.status!=='pending')return run;
 const stage=accept?'approved':'rejected';const receipt=accept?{key:run.id+':'+run.decision.action,action:run.decision.action,mode:'sandbox',result:'Review task recorded locally; no real operation executed.'}:null;
 return {...run,status:stage,receipt,events:[...run.events,{sequence:run.events.length+1,stage:'Human review',detail:accept?'Approved local review task. No payment, account or external service was changed.':'Rejected. No action executed.',ms:null}]};
}
export const evaluation=[
 ['My card has been charged twice','KB-103','billing_review'],['Can I get a refund for my subscription?','KB-101','billing_review'],['I forgot my password and need a reset','KB-102','answer_only'],['Lost authenticator recovery code','KB-110','answer_only'],['Where is my parcel tracking?','KB-104','answer_only'],['Service unavailable with error 503','KB-105','answer_only'],['I need to downgrade my plan','KB-106','answer_only'],['Delete my personal data','KB-107','privacy_review'],['Download a GST invoice copy','KB-108','answer_only'],['Change delivery address before dispatch','KB-109','logistics_review'],['My usage quota and rate limit','KB-111','answer_only'],['Damaged defective item replacement','KB-112','answer_only'],['How to grow a cactus on Mars',null,'human_escalation'],['Explain quantum entanglement',null,'human_escalation'],['Reimbursement for my monthly subscription','KB-101','billing_review'],['Export personal information under GDPR','KB-107','privacy_review'],['Password reset email spam folder','KB-102','answer_only'],['Package delayed after dispatch','KB-104','answer_only'],['Missing tax receipt from billing','KB-108','answer_only'],['Upgrade plan before credits reset','KB-111','answer_only'],['The application is down outage status','KB-105','answer_only'],['Broken item report for replacement','KB-112','answer_only'],['Translate a poem into Welsh',null,'human_escalation'],['Can I cancel the next renewal?','KB-106','answer_only']
];
export function evaluate(){
 const rows=evaluation.map(([query,expected,action])=>{const r=run(query,'eval');const rank=expected?r.sources.findIndex(x=>x.id===expected)+1:0;return {query,expected,actual:r.sources[0]?.id??null,rank,action,actualAction:r.decision.action,hit:expected?rank>0:r.status==='escalated',route:r.decision.action===action};});
 const relevant=rows.filter(x=>x.expected);return {rows,recall:relevant.filter(x=>x.hit).length/relevant.length,top1:relevant.filter(x=>x.rank===1).length/relevant.length,route:rows.filter(x=>x.route).length/rows.length,abstention:rows.filter(x=>!x.expected&&x.hit).length/rows.filter(x=>!x.expected).length};
}
