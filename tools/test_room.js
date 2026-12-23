// Runs the Test Room module against a stand-in for the game: two computers make the same map, enemies look for a way.
// usage: node test_room.js [file with the names a mod may use]
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert')
const DIR=path.join(__dirname,'..','Mods','ZS Overhaul - Test Room'),raw=fs.readFileSync(path.join(DIR,'init.script'),'utf8')
assert(raw.split('\n').every(l=>l.length<4095));const src=raw.replace(/--.*$/gm,'');assert(!/&&|\|\||\+\+|\?/.test(src))
if(process.argv[2]){const ok=new Set(fs.readFileSync(process.argv[2],'utf8').split(/\s+/))
 for(const[,f]of src.replace(/"[^"]*"/g,'').matchAll(/\b([A-Z]\w+)\b/g))assert(ok.has(f),'the game has no '+f)}
for(const l of src.split('\n'))if(/^let (\w+)/.test(l))assert(0,'only mod variables at the top: '+l)
const MW=300,MH=300,IH=600 // a map of 300 x 300 tiles with 300 more rows for the inside of buildings

function pc({owner=true,coop=false,area=3,doors=true,full=0,shared={}}={}){
 const P={live:[],solids:[],inter:{},notes:[],timers:[],text:[],ev:{},ob:{},raid:false,id:1,shared,lights:0,targets:[]}
 const T={indoor_floor:{},indoor_wall_below:{},indoor_wall_above:{}},nav=new Set()
 const mk=(obj,x=0,y=0,o={})=>{const m={id:P.id++,obj,object_index:'i_'+obj,x,y,...o};P.live.push(m);return m}
 P.mk=mk;P.T=T;P.nav=nav
 // an enemy made before the raid runs (stage 21) goes to sleep, and the game doesn't wake it any more after stage 18
 const born=s=>P.live.find(m=>m.obj==='obj_map_generator').state===21?s:'dummy'
 const tile=(l,x,y)=>{const c=Math.floor(x/16),r=Math.floor(y/16);assert(l in T,l);if(c<0||r<0||c>=MW||r>=IH)return -1;return T[l][c+','+r]??(l==='indoor_floor'&&r>=MH?(r<MH+full?842:32):0)}
 const g={ModApiGetVersion:()=>5,ShowMessage:s=>{throw Error(s)},ShowDebugMessage:s=>P.notes.push(s),Floor:Math.floor,String,ArrayLength:a=>a.length,ArrayContains:(a,v)=>a.includes(v),
  SpriteLoad:(n,f,c,rb,ox,oy)=>{const b=fs.readFileSync(path.join(DIR,f));assert(b.readUInt32BE(16)===24&&b.readUInt32BE(20)===24)},SpriteGet:n=>n,
  ObjectGetAllInstances:r=>{assert(r!==-1&&r!==undefined);return typeof r==='string'?P.live.filter(m=>m.obj===r):typeof r==='number'?P.live.filter(m=>m.id===r):[r]},
  GetInstanceOfObject:n=>(P.live.find(m=>m.obj===n)||{id:-1}).id,TileGet:tile,
  TileSet:(l,x,y,t)=>{assert(tile(l,x,y)!==-1&&t>=0&&t<3072);T[l][Math.floor(x/16)+','+Math.floor(y/16)]=t;return true},
  SolidAdd:(a,b,c,d)=>{assert(c>a&&d>b);P.solids.push([a,b,c,d]);return true},ObjectCreate:()=>{},
  ObjectAddScript:(o,e,f)=>{P.ob[o+e]=f},ObjectSetScript:(o,e,f)=>{P.ob[o+e]=f},ObjectSpawn:(o,x,y)=>{const m=mk(o,x,y);P.ob[o+'create_event'](m.id)},
  InstanceCreate:(x,y,o)=>{assert(o!==undefined);return mk(String(o).replace(/^i_/,''),x,y,{state:born('mutant_patrol')}).id},NpcSpawn:(n,x,y)=>mk('obj_npc_human_parent',x,y,{npc_id:n,state:born('human_general')}).id,
  InteractableAdd:(i,x,y,r,l,f)=>{P.inter[i]={x,y,f};return true},PlayerSetPosition:(x,y)=>{P.player.x=x;P.player.y=y},LightAdd:()=>{P.lights++},
  CollisionWalkable:(x,y)=>{const c=Math.floor(x/16),r=Math.floor(y/16);return r<MH&&!(r>=95&&r<=101)&&!nav.has(c+','+r)},// a strip of trees where the train stands
  Dcos:a=>Math.cos(a*Math.PI/180),Dsin:a=>Math.sin(a*Math.PI/180),EventAssignFunction:(e,f)=>{assert(!P.ev[e]);P.ev[e]=f},
  CoopStateSet:(k,v)=>{assert(owner);shared[k]=v},CoopStateGet:(k,d)=>k in shared?shared[k]:d,CoopIsAuthority:()=>owner,CoopIsActive:()=>coop,CoopGetPlayers:()=>[0],CoopGetPlayerInstance:()=>P.player.id,CoopNotice:s=>P.notes.push(s),
  NpcSetAiTarget:(n,t)=>{assert(owner&&t===P.player.id&&typeof n==='number');const m=P.live.find(m=>m.id===n);if(m.state!=='human_general')return false;P.targets.push(n);return true},GameIsInRaid:()=>P.raid,TimerExists:t=>t>0,TimerCreate:(s,f,r)=>P.timers.push(f),InventoryIsOpen:()=>false,
  DrawRectangle:()=>{},DrawText:(x,y,s)=>P.text.push(s),DrawSpriteExt:(...a)=>{assert(a.length===9);P.drawn=a[0]},
  obj_enemy_ghoul:'obj_enemy_ghoul',obj_npc_human_parent:'obj_npc_human_parent',MAP_forest:1,MAP_makeshift_camp:2,MAP_industrial_area:3,MAP_swamp:4}
 vm.createContext(g);g.__tick=t=>{assert(Date.now()-t<=1000,'loop over a second');return true}
 vm.runInContext('(function(){'+src.replace(/\bfunc\(/g,'function(').replace(/ and /g,' && ').replace(/ or /g,' || ').replace(/while \( (.*) \) \{/g,'while ( __tick(__t) && ($1) ) {').replace(/function\(([^)]*)\) \{/g,'function($1) { const __t=Date.now();')+'})()',g,{filename:'Test Room'})
 P.g=g
 // the game's own order of making a map: the player first, a step of the player between any two stages, stage 16 plans the enemies' ways
 P.raidStart=()=>{P.live=[];P.solids=[];nav.clear();for(const l in T)T[l]={};const map=mk('obj_map_generator',0,0,{state:0,area,g_indoor_w:MW,g_indoor_h:IH,train_stop_x:20,train_stop_y:16});P.player=mk('obj_player');P.ev.player_spawn()
  for(;map.state<20;map.state++){for(let i=0;i<3;i++)P.ob.obj_playerstep_normal_event(P.player.id)
   if(map.state===10&&doors)mk('obj_indoor',50,50)
   if(map.state===16)for(let r=0;r<IH;r++)for(let c=0;c<MW;c++)if(tile('indoor_floor',c*16,r*16)===32||P.solids.some(([a,b,x,y])=>c*16+15>a&&c*16<x&&r*16+15>b&&r*16<y))nav.add(c+','+r)
   if(map.state===17)P.live=P.live.filter(m=>m.obj!=='obj_indoor') // far doors go to sleep
   if(map.state===19)P.ev.map_generated(area,map.id,owner)}
  map.state=21;P.raid=true;P.ev.enter_raid();P.ev.exit_train();return P}
 P.sec=(n=1)=>{while(n--)P.timers[0]()}
 return P}
const way=(P,a,b)=>{const k=p=>Math.floor(p.x/16)+','+Math.floor(p.y/16),q=[k(a)],d={[q[0]]:0};while(q.length){const c=q.shift();if(c===k(b))return d[c];const[x,y]=c.split(',').map(Number);for(const[i,j]of[[1,0],[-1,0],[0,1],[0,-1]]){const n=(x+i)+','+(y+j);if(!(n in d)&&!P.nav.has(n)&&y+j<IH){d[n]=d[c]+1;q.push(n)}}}return -1}

// ---- alone ----
const A=pc().raidStart(),[down,up]=A.live.filter(m=>m.obj==='obj_indoor')
assert(A.g.zst_ready&&down&&up&&A.lights===6);assert(!Object.keys(A.inter).length)
assert.strictEqual(down.y<MH*16,true);assert(up.y>MH*16);assert(A.g.zst_inside(down.tele_x,down.tele_y));assert.deepStrictEqual([up.tele_x,up.tele_y],[A.g.zst_hatch_x,A.g.zst_hatch_y])
assert(Math.hypot(up.tele_x-20*96,up.tele_y-16*96-56)<500);assert(A.notes.some(n=>/open hatch/.test(n)))
const foes=A.live.filter(m=>['obj_enemy_ghoul','obj_npc_human_parent'].includes(m.obj)),room={x:down.tele_x,y:down.tele_y};assert.strictEqual(foes.length,3)
assert(foes.every(f=>f.state!=='dummy'),'asleep for the whole raid: '+foes.filter(f=>f.state==='dummy').map(f=>f.npc_id||f.obj))
const wall=(x,y)=>A.solids.some(([a,b,c,d])=>x>a&&x<c&&y>b&&y<d),blocked=(f,t)=>{for(let i=0;i<=400;i++)if(wall(f.x+(t.x-f.x)*i/400,f.y+(t.y-f.y)*i/400))return true;return false}
for(const f of foes){const d=way(A,f,room);assert(d>0,'no way to the ladder');assert(blocked(f,room),'a wall has to be in the way');console.log(f.obj,'has a wall in the way and a route of',d,'tiles')}
assert.strictEqual(way(A,room,{x:up.tele_x,y:up.tele_y}),-1,'the room is closed')
for(const f of [...foes,room])assert(!wall(f.x,f.y))
for(let c=0;c<A.g.zst_w;c++)for(const r of [0,A.g.zst_h-1])assert(wall(A.g.zst_x+c*16+8,A.g.zst_y+r*16+8));for(let r=0;r<A.g.zst_h;r++)for(const c of [0,A.g.zst_w-1])assert(wall(A.g.zst_x+c*16+8,A.g.zst_y+r*16+8))
A.sec(20);assert(foes.slice(0,2).every(f=>f.state==='mutant_patrol'),'nobody is called while the player is outside')
A.ev.draw_gui();assert(!A.text.length);A.player.x=room.x;A.player.y=room.y;A.sec(4);assert.strictEqual(foes[0].state,'mutant_patrol');A.sec();assert.strictEqual(foes[0].state,'mutant_alert');assert.strictEqual(foes[0].search_target_id,A.player.id);assert.strictEqual(A.targets.length,1);A.sec(15);assert.strictEqual(A.targets.length,2)
A.ev.draw_gui();assert(A.text.includes('Playing alone'));const marks=A.live.filter(m=>m.obj==='zst_mark');assert.deepStrictEqual(marks.map(m=>(A.ob.zst_markdraw_normal_event(m.id),A.drawn)),['zst_hatch','zst_ladder'])
const first=A.g.zst_code;A.raid=false;A.ev.enter_hub();assert(!A.g.zst_ready);A.raidStart();assert.strictEqual(A.g.zst_code,first);assert.strictEqual(A.timers.length,1)

// ---- two computers ----
const shared={},H=pc({coop:true,shared}).raidStart(),G=pc({coop:true,owner:false,shared}).raidStart()
assert.strictEqual(H.g.zst_code,G.g.zst_code);assert.deepStrictEqual([...H.nav],[...G.nav]);assert.deepStrictEqual(H.solids,G.solids)
assert.strictEqual(G.live.filter(m=>/ghoul|human/.test(m.obj)).length,0,'only the host makes enemies')
G.sec();assert.strictEqual(G.g.zst_twin,'yes');shared.code=5;G.sec();assert(/^NO/.test(G.g.zst_twin));delete shared.code;G.sec();assert(/waiting/.test(G.g.zst_twin))

// ---- odd maps ----
const B=pc({doors:false}).raidStart();assert.deepStrictEqual(Object.keys(B.inter),['zst_down','zst_up']);B.inter.zst_down.f();assert(B.g.zst_inside(B.player.x,B.player.y));B.inter.zst_up.f();assert.deepStrictEqual([B.player.x,B.player.y],[B.g.zst_hatch_x,B.g.zst_hatch_y])
const F=pc({full:300}).raidStart();assert(!F.g.zst_ready&&!F.solids.length&&!F.notes.some(n=>/open hatch/.test(n)))
const M=pc({area:6}).raidStart();assert(!M.g.zst_ready&&!M.solids.length)
console.log('room code',first,'- ALL TEST ROOM TESTS PASSED')
