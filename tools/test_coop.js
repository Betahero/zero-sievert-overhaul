// Runs the Co-op module on several stand-in computers that share a clock the way the game does it (coop_hub, coop_raid, obj_sleep_fade).
// usage: node test_coop.js [file with the names a mod may use] [--without: show what the plain game does]
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert')
const args=process.argv.slice(2),bare=args.includes('--without'),names=args.find(a=>!a.startsWith('--'))
const FILE=path.join(__dirname,'..','Mods','ZS Overhaul - Co-op','init.script'),raw=bare?'':fs.readFileSync(FILE,'utf8')
assert(raw.split('\n').every(l=>l.length<4095));const src=raw.replace(/--.*$/gm,'');assert(!/&&|\|\||\+\+|\?/.test(src.replace(/"[^"]*"/g,"")))
if(names){const ok=new Set(fs.readFileSync(names,'utf8').split(/\s+/));for(const[,f]of src.replace(/"[^"]*"/g,'').matchAll(/\b([A-Z]\w+)\b/g))assert(ok.has(f),'the game has no '+f)}
const js=src.replace(/\bfunc\(/g,'function(').replace(/ and /g,' && ').replace(/ or /g,' || ')
const MIN=60000,LAG=6 // 6 frames for a message to arrive

function squad(n,{start='2018-06-10T22:00:00Z',module=()=>true}={}){
 const S={frame:0,mail:[],pcs:[]}
 const later=f=>S.mail.push([S.frame+LAG,f])
 for(let slot=0;slot<n;slot++){
  const P={slot,host:slot===0,t:Date.parse(start),raid:false,fade:null,timers:[],ev:{},calls:{},chan:{},notes:[],errors:[],online:true};S.pcs.push(P)
  const d=()=>new Date(P.t),host=()=>S.pcs.find(p=>p.host)
  const g={ModApiGetVersion:()=>5,ShowMessage:s=>{throw Error(s)},Floor:Math.floor,Max:Math.max,String,CoopIsActive:()=>P.online&&n>1,CoopIsAuthority:()=>P.host||!P.online,CoopGetLocalSlot:()=>slot,
   CoopGetPlayerName:s=>'Player'+s,CoopNotice:s=>P.notes.push(s),GameIsInRaid:()=>P.raid,TimerExists:t=>t>0,TimerCreate:(s,f,r)=>{assert(r);return P.timers.push({every:Math.ceil(s*60),f})},
   GetInstanceOfObject:o=>{assert.strictEqual(o,'obj_sleep_fade');return P.fade?100:-1},
   TimeGetYear:()=>d().getUTCFullYear(),TimeGetMonth:()=>d().getUTCMonth()+1,TimeGetDay:()=>d().getUTCDate(),TimeGetHour:()=>d().getUTCHours()+d().getUTCMinutes()/60,TimeGetMinute:()=>d().getUTCMinutes(),
   TimeAdvance:s=>{if(!g.CoopIsAuthority())return false;assert(s>=0&&s<=2592000);P.t+=s*1000;return true},EventAssignFunction:(e,f)=>{assert(!P.ev[e]);P.ev[e]=f},
   CoopHandleCall:(k,f)=>{P.calls[k]=f},CoopChannelRegister:k=>{P.chan[k]=null},CoopOnMessage:(k,f)=>{assert(k in P.chan);P.chan[k]=f},
   CoopSend:(k,v)=>{const s=JSON.stringify(v);for(const q of S.pcs)if(q!==P&&q.chan[k])later(()=>q.chan[k](slot,JSON.parse(s)));return true},
   CoopCallHost:(k,a,cb)=>{assert(!P.host);const s=JSON.stringify(a);later(()=>{const h=host();let r,ok=false;if(h.calls[k]){r=h.calls[k](slot,JSON.parse(s));ok=true}later(()=>cb(ok?JSON.parse(JSON.stringify(r)):undefined,ok))});return true}}
  vm.createContext(g);if(!bare&&module(slot))vm.runInContext('(function(){'+js+'})()',g,{filename:'Co-op'});P.g=g;if(P.ev.enter_hub)P.ev.enter_hub()
 }
 S.sleep=(slot,m)=>{S.pcs[slot].fade={a:.015,alpha:.001,black:-1,m,t0:S.pcs[slot].t,done:false}}
 // one frame of the game
 S.run=(frames=1)=>{while(frames--){S.frame++
  for(const P of S.pcs){P.t+=300 // 0.3 game seconds a frame
   for(const T of P.timers)if(S.frame%T.every===0)T.f()
   const f=P.fade;if(f){f.alpha+=f.a
    if(f.black>0&&--f.black===0){f.a=-f.a;f.done=true;if(P.host||!P.online)P.t+=P.online&&n>1?Math.max(0,Math.round((f.t0+f.m*MIN-P.t)/MIN))*MIN:f.m*MIN}
    if(f.alpha>=1&&f.black<0)f.black=60
    if(f.alpha<=0){P.fade=null;if(f.done&&f.m>0&&P.ev.sleep_completed)P.ev.sleep_completed(1,f.m)}
    f.alpha=Math.min(1,Math.max(0,f.alpha))}}
  const due=S.mail.filter(m=>m[0]<=S.frame);S.mail=S.mail.filter(m=>m[0]>S.frame);due.forEach(m=>m[1]())
  if(S.frame%60===0){const h=S.pcs.find(p=>p.host),t=h.t;for(const P of S.pcs)if(P!==h&&P.online)later(()=>{P.t=Math.floor(t/1000)*1000})}}}
 S.same=()=>{const t=S.pcs.filter(p=>p.online).map(p=>p.t);assert(Math.max(...t)-Math.min(...t)<MIN,'the clocks differ: '+t.map(x=>new Date(x).toISOString()))}
 S.clock=()=>new Date(S.pcs[0].t).toISOString().slice(5,16)
 S.passed=()=>(S.pcs[0].t-Date.parse(start)-S.frame*300)/MIN
 S.run(60);return S}
// falling asleep and waking up takes about a game minute, which is part of the sleep
const near=(a,b,sleeps=1)=>assert(Math.abs(a-b)<=1+sleeps,`${a} minutes slept, wanted ${b}`)

let S=squad(2);S.sleep(1,480);S.run(400);S.same();console.log('a guest slept 8 h from 22:00, the clock says',S.clock());near(S.passed(),480)
if(bare)process.exit()
assert(S.pcs[0].notes.join().includes('Player1 slept')&&S.pcs[0].notes.join().includes('06:0'));assert(S.pcs[1].notes.length===1&&/clock is now 06:0/.test(S.pcs[1].notes[0]))
S.sleep(1,60);S.run(400);near(S.passed(),540,2);S.sleep(0,60);S.run(400);near(S.passed(),600,3);S.same() // one after the other adds up
S=squad(2);S.sleep(0,480);S.run(400);S.same();near(S.passed(),480);assert(!S.pcs[1].notes.length) // the host's own sleep is the game's work
for(const[a,b,gap]of[[480,480,0],[480,480,40],[480,480,100],[300,480,60],[480,300,90],[300,480,120],[480,480,150]])for(const first of[0,1]){ // both in bed at once: the longest sleep counts, not the sum
 S=squad(2);S.sleep(first,a);S.run(gap);S.sleep(1-first,b);S.run(500);S.same();near(S.passed(),Math.max(a,b))}
S=squad(3);S.sleep(1,480);S.sleep(2,420);S.run(500);S.same();near(S.passed(),480);assert(S.pcs[0].notes.length===1)
S=squad(3);S.sleep(2,120);S.run(500);near(S.passed(),120);assert.deepStrictEqual(S.pcs.map(p=>p.notes.length),[1,1,1])
S=squad(2,{start:'2018-12-31T22:00:00Z'});S.sleep(1,1440);S.run(500);near(S.passed(),1440);S=squad(2,{start:'2020-02-28T23:30:00Z'});S.sleep(1,600);S.run(500);near(S.passed(),600)
S=squad(2);S.pcs[0].raid=true;S.sleep(1,480);S.run(500);S.same();near(S.passed(),0);assert(/in a raid/.test(S.pcs[1].notes[0]))
S=squad(2,{module:s=>s===1});S.sleep(1,480);S.run(500);S.same();near(S.passed(),0);assert(/didn't answer/.test(S.pcs[1].notes[0]))
S=squad(1);S.sleep(0,480);S.run(400);near(S.passed(),480);assert(!S.pcs[0].notes.length)
S=squad(2);S.sleep(1,480);S.run(150);S.pcs[1].online=false;S.run(400);assert(!S.pcs[1].notes.length) // left while asleep: nobody to ask
S=squad(2);const h=S.pcs[0].calls.slept,t=S.pcs[0].t;for(const bad of[{m:-5,from:1,raid:false},{m:99999,from:1e12,raid:false},{m:600,from:1e12,raid:false}]){assert.strictEqual(h(1,bad).moved,false)}assert.strictEqual(S.pcs[0].t,t)
console.log('ALL CO-OP TESTS PASSED')
