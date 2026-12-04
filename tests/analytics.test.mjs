import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import vm from 'node:vm';
const root=new URL('../',import.meta.url);
const buttonsText=await fs.readFile(new URL('contact-buttons.js',root),'utf8');
const BUTTONS=JSON.parse(buttonsText.match(/= (\[.*\]);/)[1]);
async function load(path) {
 let src=await fs.readFile(new URL(path,root),'utf8');
 src=src.replace("import { BUTTONS } from '../../contact-buttons.js';",`const BUTTONS = ${JSON.stringify(BUTTONS)};`);
 return import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
}
const {onRequest:count}=await load('functions/api/contact-count.js');
const {onRequest:beacon}=await load('functions/api/web-analytics.js');
const client=await fs.readFile(new URL('analytics-events.js',root),'utf8');
const origin='https://unit.invalid';
function req(body=BUTTONS[0],headers={},method='POST',path='/api/contact-count') {
 return new Request(origin+path,{method,headers:{Origin:origin,'Content-Type':'text/plain','Sec-Fetch-Site':'same-origin',...headers},...(method==='POST'?{body}:{})});
}
function db() {
 const calls=[];
 return {calls,prepare(sql){return {bind(...values){calls.push({sql,values});return {async run(){return {success:true}}}}}}};
}
test('valid event writes only UTC day/button; never identity or request metadata',async()=>{
 const store=db();const res=await count({request:req(BUTTONS[0],{'Cookie':'test=never-stored','User-Agent':'never-stored','Referer':origin+'/private?x=never-stored','CF-Connecting-IP':'192.0.2.1'}),env:{CONTACT_COUNTER_ENABLED:'true',CONTACT_COUNTS:store}});
 assert.equal(res.status,204);assert.equal(store.calls.length,1);
 assert.deepEqual(store.calls[0].values,[new Date().toISOString().slice(0,10),BUTTONS[0]]);
 assert.match(store.calls[0].sql,/ON CONFLICT\(day, button\) DO UPDATE SET count = count \+ 1/);
 assert.equal(res.headers.get('Set-Cookie'),null);assert.equal(await res.text(),'');assert.equal(res.headers.get('Cache-Control'),'no-store');
});
test('fail closed without logging or configured database',async()=>{
 assert.equal((await count({request:req(),env:{}})).status,503);
 assert.equal((await count({request:req(),env:{CONTACT_COUNTER_ENABLED:'true',CONTACT_COUNTS:{prepare(){throw Error('private data')}}}})).status,503);
});
test('reject all read methods, foreign/missing origins, query data, unknown/oversized payloads',async()=>{
 const store=db(),env={CONTACT_COUNTER_ENABLED:'true',CONTACT_COUNTS:store};
 for(const [request,status] of [
 [req('',{},'GET'),404],[req('',{},'OPTIONS'),404],[req('',{},'HEAD'),404],
 [req(BUTTONS[0],{Origin:'https://other.invalid'}),403],[req(BUTTONS[0],{Origin:''}),403],
 [req(BUTTONS[0],{'Sec-Fetch-Site':'cross-site'}),403],[req(BUTTONS[0],{},'POST','/api/contact-count?ip=bad'),403],
 [req('arbitrary-user-data'),400],[req(''),400],[req('x'.repeat(129)),400],
 [req('x',{'Content-Length':'129'}),413],[req(BUTTONS[0],{'Content-Type':'application/json'}),415]
 ]) assert.equal((await count({request,env})).status,status,request.url);
 assert.equal(store.calls.length,0);
});
test('each generated button ID is valid',async()=>{
 const store=db();for(const id of BUTTONS)assert.equal((await count({request:req(id),env:{CONTACT_COUNTER_ENABLED:'true',CONTACT_COUNTS:store}})).status,204);
 assert.equal(store.calls.length,BUTTONS.length);
});
test('web analytics absent unless valid explicit runtime settings',async()=>{
 for(const env of [{},{WEB_ANALYTICS_ENABLED:'true'},{WEB_ANALYTICS_ENABLED:'true',CF_WEB_ANALYTICS_TOKEN:'invalid'}])assert.equal((await beacon({request:new Request(origin+'/api/web-analytics'),env})).status,204);
 // Deliberate local unit fixture, not an actual site token; no network request.
 const env={WEB_ANALYTICS_ENABLED:'true',CF_WEB_ANALYTICS_TOKEN:'0'.repeat(32)};
 const res=await beacon({request:new Request(origin+'/api/web-analytics'),env});assert.equal(res.status,200);
 const source=await res.text(),scripts=[];
 const document={querySelector(){return scripts.length>0},createElement(){return {setAttribute(k,v){this[k]=v}}},head:{appendChild(s){scripts.push(s)}}};
 vm.runInNewContext(source,{document});vm.runInNewContext(source,{document});
 assert.equal(scripts.length,1);assert.equal(scripts[0].src,'https://static.cloudflareinsights.com/beacon.min.js');
 assert.deepEqual(JSON.parse(scripts[0]['data-cf-beacon']),{token:'0'.repeat(32),spa:false});
 assert.equal(scripts[0].referrerPolicy,'no-referrer');
 assert.equal((await beacon({request:new Request(origin+'/api/web-analytics?x=bad'),env})).status,404);
});
test('client never blocks navigation, sends only fixed ID, omits cookies/referrer, ignores failures',async()=>{
 for(const fail of [false,true]){
  let listener;const calls=[];const document={addEventListener(_,fn){listener=fn}};
  vm.runInNewContext(client,{document,fetch(...args){calls.push(args);if(fail)throw Error('offline');return Promise.reject(Error('offline'))}});
  let prevented=false;
  listener({target:{closest(){return {getAttribute(){return BUTTONS[0]}}}},preventDefault(){prevented=true}});
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal(prevented,false);assert.equal(calls.length,1);assert.equal(calls[0][1].body,BUTTONS[0]);
  assert.equal(calls[0][1].credentials,'omit');assert.equal(calls[0][1].referrerPolicy,'no-referrer');assert.equal(calls[0][1].keepalive,true);
  listener({target:{closest(){return null}}});assert.equal(calls.length,1);
 }
});
