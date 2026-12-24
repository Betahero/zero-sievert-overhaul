// Runs the Bunker module against a stand-in for the game: alone, as two computers, with other parts of the overhaul off.
// usage: node test_bunker.js [file with the names a mod may use] [game gamedata folder]
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert')
const DIR=path.join(__dirname,'..','Mods','ZS Overhaul - Bunker'),raw=fs.readFileSync(path.join(DIR,'init.script'),'utf8')
assert(raw.split('\n').every(l=>l.length<4095));const src=raw.replace(/--.*$/gm,'');assert(!/&&|\|\||\+\+|\?/.test(src.replace(/"[^"]*"/g,'')))
if(process.argv[2]){const ok=new Set(fs.readFileSync(process.argv[2],'utf8').split(/\s+/))
 for(const[,f]of src.replace(/"[^"]*"/g,'').matchAll(/\b([A-Z]\w+)\b/g))assert(ok.has(f),'the game has no '+f)}
const GD=process.argv[3],load=f=>JSON.parse(fs.readFileSync(path.join(GD,f),'utf8').replace(/^\uFEFF/,'').replace(/^\s*\/\/.*$/gm,'').replace(/,(\s*[}\]])/g,'$1')).data
const ITEMS=GD?Object.assign({},...['weapon','armor','backpack','injector'].map(f=>load(f+'.json'))):null,CHESTS=GD?load('chest.json'):null,NPCS=GD?load('npc.json'):null
// functions stored in the module may use only mod variables: a top level "let" seen from inside one is a bug
const lets=[...src.matchAll(/^let (\w+)/gm)].map(m=>m[1]);for(const l of lets){const b=src.replace(new RegExp('^let '+l+' .*$','m'),'');for(const f of b.matchAll(/^(zsk_\w+ = func|EventAssignFunction|ObjectSetScript|ObjectAddScript|CoopHandleCall)[\s\S]*?^\}/gm))assert(!new RegExp('\\b'+l+'\\(').test(f[0]),l+' used in '+f[1])}
const MW=300,MH=300,IH=600 // a map of 300 x 300 tiles with 300 more rows for the inside of buildings

function pc({owner=true,coop=false,area=3,doors=true,full=0,shared={},others=true,keycard=true,host=null,rnd=Math.random,island=false}={}){
 const P={live:[],solids:[],inter:{},notes:[],timers:[],ev:{},ob:{},raid:false,id:1,shared,lights:{},targets:[],kept:[],calls:{},bag:[],dark:undefined,sounds:0,items:{},chests:{},traders:{},markers:0,red:0,day:1,drawn:[],stop:20,peers:null}
 const T={indoor_floor:{},indoor_wall_below:{},indoor_wall_above:{}},nav=new Set();P.nav=nav;P.T=T
 const mk=(obj,x=0,y=0,o={})=>{const m={id:P.id++,obj,object_index:'i_'+obj,x,y,...o};P.live.push(m);return m};P.mk=mk
 const gen=()=>P.live.find(m=>m.obj==='obj_map_generator'),born=s=>gen().state===21?s:'dummy'
 const tile=(l,x,y)=>{const c=Math.floor(x/16),r=Math.floor(y/16);assert(l in T,l);if(c<0||r<0||c>=MW||r>=IH)return -1;return T[l][c+','+r]??(l==='indoor_floor'&&r>=MH?(r<MH+full||(r<MH+20&&c<P.stop*2)?842:32):0)}
 const npc=n=>/^zso_/.test(n)?others:!NPCS||n in NPCS,item=i=>i in P.items||(/^zso_bp/.test(i)?others:!ITEMS||i in ITEMS),chest=c=>c in P.chests||(/^zso_/.test(c)?others&&c.startsWith('zso_drop'):!CHESTS||c in CHESTS)
 const player=slot=>slot===0?P.player:P.guests&&P.guests[slot]
 const g={ModApiGetVersion:()=>5,ShowMessage:s=>{throw Error(s)},ShowDebugMessage:s=>P.notes.push(s),Floor:Math.floor,Abs:Math.abs,Min:Math.min,String,ArrayLength:a=>{assert(Array.isArray(a));return a.length},ArrayPush:(a,v)=>{a.push(v)},ArrayContains:(a,v)=>a.includes(v),
  StructSet:(o,k,v)=>{o[k]=v},StructGet:(o,k)=>{assert(k in o,k);return o[k]},StructExists:(o,k)=>k in o,Random:n=>rnd()*n,PointDistance:(a,b,c,d)=>Math.hypot(a-c,b-d),
  SpriteLoad:(n,f,c,rb,ox,oy)=>{const b=fs.readFileSync(path.join(DIR,f)),w=b.readUInt32BE(16),h=b.readUInt32BE(20);assert(c===1&&ox<=w&&oy<=h)},SpriteGet:n=>n,SoundLoad:(n,f)=>assert(fs.readFileSync(path.join(DIR,f)).toString('latin1',0,4)==='OggS'),SoundPlay:()=>{P.sounds++},
  ItemExists:item,ItemKeyCreate:(i,one)=>{assert(one===true);P.items[i]={}},ItemSetName:(i,v)=>{P.items[i].name=v},ItemSetDescription:()=>{},ItemSetPriceValue:(i,v)=>{P.items[i].value=v},ItemSetWeight:()=>{},ItemSetSpriteInventory:()=>{},ItemSetSpriteIngame:()=>{},
  TraderAddItem:(t,i,n)=>{assert(!(t in P.traders));P.traders[t]=[i,...[1,2,5,8.75].map(m=>Math.ceil(m*n))]},TraderRemoveItem:(t,i)=>{assert(t in P.traders);delete P.traders[t]},TimeGetDay:()=>P.day,ChestExists:chest,ChestCreate:c=>{P.chests[c]={items:[],special:[]}},ChestSetName:()=>{},ChestSetSprite:(c,s)=>assert(/^s_/.test(s)),ChestSetItemCount:(c,a,b)=>assert(a<=b),ChestSetItemDropChance:(...a)=>assert(a.length===5),
  ChestAddItem:(c,i,r)=>{assert(item(i)&&['common','uncommon','rare','epic'].includes(r),i);P.chests[c].items.push([i,r])},ChestAddSpecialItem:(c,i,p)=>{assert(chest(c)&&item(i)&&p>0&&p<=100);(P.chests[c]??={items:[],special:[]}).special.push([i,p])},
  ObjectGetAllInstances:r=>{assert(r!==-1&&r!==undefined);return typeof r==='string'?P.live.filter(m=>m.obj===r):typeof r==='number'?P.live.filter(m=>m.id===r):[r]},
  GetInstanceOfObject:n=>(P.live.find(m=>m.obj===n)||{id:-1}).id,TileGet:tile,
  TileSet:(l,x,y,t)=>{assert(tile(l,x,y)!==-1&&t>=0&&t<3072);T[l][Math.floor(x/16)+','+Math.floor(y/16)]=t;return true},
  SolidAdd:(a,b,c,d)=>{assert(c>a&&d>b);P.solids.push([a,b,c,d]);assert(P.solids.length<400);return true},SolidRemove:(a,b,c,d)=>{const n=P.solids.length;P.solids=P.solids.filter(([x,y,u,v])=>!((x+u)/2>=a&&(x+u)/2<=c&&(y+v)/2>=b&&(y+v)/2<=d));assert.strictEqual(n-P.solids.length,1);return 1},
  ObjectCreate:()=>{},ObjectAddScript:(o,e,f)=>{P.ob[o+e]=f},ObjectSetScript:(o,e,f)=>{P.ob[o+e]=f},ObjectSpawn:(o,x,y)=>mk(o,x,y).id,
  InstanceCreate:(x,y,o)=>{assert(o!==undefined);const n=String(o).replace(/^i_/,'');if(/chest/.test(n))assert(owner);if(/enemy/.test(n))assert(owner);return mk(n,x,y,/enemy/.test(n)?{state:born('mutant_patrol')}:{}).id},NpcSpawn:(n,x,y)=>{assert(owner&&npc(n),n);return mk('obj_npc_human_parent',x,y,{npc_id:n,state:born('human_general')}).id},NpcExists:npc,NpcKeepActive:(n,v)=>{P.kept.push(n);assert(P.kept.length<=64)},
  InteractableAdd:(i,x,y,r,l,f)=>{assert(l.length<=64);P.inter[i]={x,y,r,l,f};return true},InteractableRemove:i=>{assert(i in P.inter);delete P.inter[i]},PlayerSetPosition:(x,y)=>{P.player.x=x;P.player.y=y},LightAdd:(x,y,l)=>{P.lights[l]=(P.lights[l]||0)+1},
  CollisionWalkable:(x,y)=>{const c=Math.floor(x/16),r=Math.floor(y/16);if(island)return c>40&&c<80&&r>95&&r<112;return c>=0&&r>=0&&c<MW&&r<MH&&!(r>=P.stop*6-6&&r<=P.stop*6)&&!(c>200&&c<206)&&!nav.has(c+','+r)},// trees where the train stands, and a river
  Dsin:a=>Math.sin(a*Math.PI/180),EventAssignFunction:(e,f)=>{assert(!P.ev[e]);P.ev[e]=f},NightSetDarkness:v=>{P.dark=v},CameraShake:()=>{},
  CoopStateSet:(k,v)=>{assert(owner);shared[k]=v},CoopStateGet:(k,d)=>k in shared?shared[k]:d,CoopIsAuthority:()=>owner,CoopIsActive:()=>coop,CoopGetPlayers:()=>P.guests?[0,1]:[0],CoopGetPlayerCount:()=>coop?2:1,CoopGetPlayerInstance:s=>player(s).id,CoopNotice:s=>{assert(s.length<=200);P.notes.push(s)},
  CoopHandleCall:(n,f)=>{P.calls[n]=f},CoopCallHost:(n,a,cb)=>{const r=(host||P).calls[n](owner?0:1,a);if(cb)cb(r,true)},CoopMarkerAdd:()=>++P.markers,CoopMarkerRemove:()=>{P.markers--},
  InventoryIsOpen:()=>false,InventoryItemExists:i=>P.bag.some(b=>b.item===i),InventoryGetItems:()=>P.bag,InventoryRemove:b=>{P.bag=P.bag.filter(x=>x!==b)},
  NpcSetAiTarget:(n,t)=>{assert(owner&&typeof t==='number'&&typeof n==='number');const m=P.live.find(m=>m.id===n);if(m.state!=='human_general')return false;P.targets.push([n,t]);return true},GameIsInRaid:()=>P.raid,TimerExists:t=>t>0,TimerCreate:(s,f,r)=>P.timers.push(f),
  DrawRectangle:()=>{P.red++},DrawSpriteExt:(...a)=>{assert(a.length===9);P.drawn.push(a[0])},MAP_forest:1,MAP_makeshift_camp:2,MAP_industrial_area:3,MAP_swamp:4}
 for(const o of ['obj_enemy_ghoul','obj_enemy_ghoul_2','obj_enemy_zombie','obj_enemy_spider','obj_enemy_big','obj_npc_human_parent'])g[o]=o
 vm.createContext(g);g.__tick=t=>{assert(Date.now()-t<=1000,'loop over a second');return true}
 const js=(keycard?src:src.replace('zsk_keycard = true','zsk_keycard = false')).replace(/\bfunc\(/g,'function(').replace(/ and /g,' && ').replace(/ or /g,' || ').replace(/while \( (.*) \) \{/g,'while ( __tick(__t) && ($1) ) {').replace(/function\(([^)]*)\) \{/g,'function($1) { const __t=Date.now();')
 vm.runInContext('(function(){'+js+'})()',g,{filename:'Bunker'});P.g=g
 // the game's own order of making a map: the player first, a step of the player between any two stages, stage 16 plans the enemies' ways
 P.raidStart=()=>{P.live=[];P.solids=[];P.inter={};P.lights={};P.kept=[];P.targets=[];P.notes=[];nav.clear();for(const l in T)T[l]={};const map=mk('obj_map_generator',0,0,{state:0,area,g_indoor_w:MW,g_indoor_h:IH,train_stop_x:P.stop,train_stop_y:P.stop});P.player=mk('obj_player',P.stop*96,P.stop*96);P.ev.player_spawn()
  for(;map.state<20;map.state++){for(let i=0;i<3;i++)P.ob.obj_playerstep_normal_event(P.player.id)
   if(map.state===10){if(doors)mk('obj_indoor',50,50);mk('obj_chest_tool_box',70,70)}
   if(map.state===16)for(let r=MH;r<IH;r++)for(let c=0;c<MW;c++)if(tile('indoor_floor',c*16,r*16)===32||P.solids.some(([a,b,x,y])=>c*16+15>a&&c*16<x&&r*16+15>b&&r*16<y))nav.add(c+','+r)
   if(map.state===17)P.live=P.live.filter(m=>m.obj!=='obj_indoor'&&m.obj!=='obj_chest_tool_box') // far things go to sleep
   if(map.state===19)P.ev.map_generated(area,map.id,owner)}
  map.state=21;P.raid=true;P.ev.enter_raid();P.ev.exit_train();return P}
 P.sec=(n=1)=>{while(n--)P.timers[0]()}
 P.men=()=>P.live.filter(m=>m.obj==='obj_npc_human_parent');P.at=(x,y)=>{P.player.x=g.zsk_x+x*16+8;P.player.y=g.zsk_y+y*16+8}
 P.draw=()=>{P.drawn=[];for(const m of P.live)if(m.obj==='zsk_thing')P.ob.zsk_thingdraw_normal_event(m.id);return P.drawn}
 return P}
const flood=(P,a)=>{const k=p=>Math.floor(p.x/16)+','+Math.floor(p.y/16),q=[k(a)],d={[q[0]]:0};while(q.length){const c=q.shift(),[x,y]=c.split(',').map(Number);for(const[i,j]of[[1,0],[-1,0],[0,1],[0,-1]]){const n=(x+i)+','+(y+j);if(!(n in d)&&!P.nav.has(n)&&y+j<IH&&y+j>=MH){d[n]=d[c]+1;q.push(n)}}}return p=>d[k(p)]??-1}
const wall=(P,x,y)=>P.solids.some(([a,b,c,d])=>x>a&&x<c&&y>b&&y<d),doorsOf=P=>P.live.filter(m=>m.obj==='obj_indoor'),guards=P=>P.men().length

// ---- alone, with the key ----
const A=pc({rnd:()=>.2}).raidStart(),z=A.g;assert(z.zsk_ready&&A.inter.zsk_hatch&&!doorsOf(A).length)
assert.deepStrictEqual(A.traders,{});{const at={};for(let d=1;d<=31;d++){A.ev.day_changed(d-1,d);if(A.traders.bar)at[d]=A.traders.bar}assert.deepStrictEqual(Object.keys(at),['7','14','21','28']);assert.deepStrictEqual(at[7],['zsk_keycard',1,1,1,1],'never more than one');A.ev.day_changed(31,1)}
for(const c in A.chests)for(const[i,p]of A.chests[c].special)if(i==='zsk_keycard')assert(p<=(c==='safe'?.3:c==='zso_drop_warden'?5:3),c)
assert.strictEqual(A.items.zsk_keycard.value,45000)
assert(A.chests.zso_vault_guns.items.length>=19&&A.chests.zso_vault_gear.special.length===10)
const far=Math.hypot(z.zsk_hatch_x-20*96,z.zsk_hatch_y-20*96);assert(far>200&&far<1600,far);assert(z.zsk_hatch_x<200*16,'not across the river')
const foes=A.live.filter(m=>/enemy|human/.test(m.obj)),boxes=A.live.filter(m=>/chest/.test(m.obj)),ladder={x:z.zsk_x+z.zsk_ladder[0]*16+8,y:z.zsk_y+z.zsk_ladder[1]*16+8},route=flood(A,ladder)
assert(foes.every(f=>f.state!=='dummy'),'asleep for the whole raid');assert.strictEqual(boxes.length,z.zsk_chests.length);if(CHESTS)for(const b of boxes)assert(b.tipo in CHESTS||b.tipo in A.chests,b.tipo)
for(const o of [...foes,...boxes]){assert(route(o)>0,'no way to '+JSON.stringify(o));assert(!wall(A,o.x,o.y))}
for(const s of [...z.zsk_arrivals,z.zsk_boss])assert(route({x:z.zsk_x+s[0]*16+8,y:z.zsk_y+s[1]*16+8})>0)
for(const f of foes)assert(Math.hypot(f.x-ladder.x,f.y-ladder.y)>250,'an enemy right at the ladder')
for(let c=0;c<z.zsk_w;c++)for(const r of [0,z.zsk_h-1])assert(wall(A,z.zsk_x+c*16+8,z.zsk_y+r*16+8));for(let r=0;r<z.zsk_h;r++)for(const c of [0,z.zsk_w-1])assert(wall(A,z.zsk_x+c*16+8,z.zsk_y+r*16+8))
A.sec();assert(A.notes.some(n=>/sealed hatch lies (north|south|east|west)/.test(n)));assert.strictEqual(A.markers,0);assert(A.draw().includes('zsk_hatch')&&A.drawn.includes('zsk_door'))
A.inter.zsk_hatch.f();assert(/locked/.test(A.notes.at(-1)));A.sec();assert(!doorsOf(A).length)
A.bag=[{item:'akm'},{item:'zsk_keycard'},{item:'zsk_keycard'}];const press=A.inter.zsk_hatch.f;press();press();assert.deepStrictEqual(A.bag.map(b=>b.item),['akm','zsk_keycard'],'one card, once');A.sec()
const[down,up]=doorsOf(A);assert(down&&up&&!A.inter.zsk_hatch&&A.draw().includes('zsk_hatch_open'));assert.deepStrictEqual([down.tele_x,down.tele_y,up.tele_x,up.tele_y],[ladder.x,ladder.y,z.zsk_hatch_x,z.zsk_hatch_y])
assert.strictEqual(A.dark,undefined);A.at(...z.zsk_ladder);A.sec();assert.strictEqual(A.dark,.85)
const gate=z.zsk_gate,mid=[(gate[0]+gate[2])/2,(gate[1]+gate[3])/2];assert(wall(A,z.zsk_x+mid[0]*16,z.zsk_y+mid[1]*16),'the vault is shut');const before=guards(A);A.sec(100);assert.strictEqual(guards(A),before,'no alarm yet')
A.at(gate[0]-1,mid[1]);const v=A.inter.zsk_vault;assert(Math.hypot(v.x-A.player.x,v.y-A.player.y)<v.r);v.f();v.f();assert.strictEqual(guards(A),before+2);assert(A.men().some(m=>m.npc_id==='zso_warden'));A.sec()
assert(!wall(A,z.zsk_x+mid[0]*16,z.zsk_y+mid[1]*16)&&!A.draw().includes('zsk_door')&&!A.inter.zsk_vault);assert(/ALARM/.test(A.notes.at(-1)));A.ev.draw_gui();assert.strictEqual(A.red,1)
A.targets=[];A.at(65,25);const seen=[];for(let s=0;s<100;s++){const n=guards(A);A.sec();if(guards(A)>n){seen.push([s,guards(A)-n]);for(const m of A.men().slice(n))assert(Math.hypot(m.x-A.player.x,m.y-A.player.y)>340,'a guard appears in sight')}}
assert.deepStrictEqual(seen.map(s=>s[1]),[2,3,2]);assert(seen[0][0]>=17&&seen[2][0]<=70);assert(A.men().some(m=>m.npc_id==='zso_juggernaut'));assert.strictEqual(A.targets.length,0,'time to loot inside the vault');assert.strictEqual(A.kept.length,7)
A.at(47,24);A.sec(2);assert(A.targets.length>=7&&A.targets.every(t=>t[1]===A.player.id));const t1=A.targets.length;A.sec(5);assert.strictEqual(A.targets.length,t1);A.sec(12);assert(A.targets.length>t1);assert(A.sounds>15)
A.sec(60);const quiet=A.sounds;A.sec(30);assert.strictEqual(A.sounds,quiet,'the siren stops')
A.player.x=z.zsk_hatch_x;A.player.y=z.zsk_hatch_y;A.sec();assert.strictEqual(A.dark,undefined);const t2=A.targets.length;A.sec(40);assert.strictEqual(A.targets.length,t2)
// next raid on the same map: everything is shut again
const code=z.zsk_code;A.raid=false;A.ev.enter_hub();assert(!z.zsk_ready);A.stop=21;A.raidStart();A.sec(3);assert.notStrictEqual(z.zsk_code,code);assert(A.inter.zsk_hatch&&!doorsOf(A).length&&!z.zsk_unlocked&&A.timers.length===1);assert.strictEqual(A.markers,1,'the way is marked when you carry the card')
A.raid=false;A.ev.enter_hub();assert.strictEqual(A.markers,0);A.raidStart();A.sec(3);assert(A.inter.zsk_hatch&&!z.zsk_opened,'the same map twice')

// ---- two computers, the guest does everything ----
const shared={open:7,vault:7},H=pc({coop:true,shared,rnd:()=>.8}).raidStart(),Gu=pc({coop:true,owner:false,shared,host:H}).raidStart(),q=Gu.g
assert.strictEqual(H.g.zsk_code,q.zsk_code);assert.deepStrictEqual([...H.nav],[...Gu.nav]);assert(!Gu.live.some(m=>/enemy|human|chest/.test(m.obj)),'only the host makes enemies and containers')
Gu.sec();assert.deepStrictEqual([q.zsk_hatch_x,q.zsk_hatch_y],[H.g.zsk_hatch_x,H.g.zsk_hatch_y]);H.guests={1:H.mk('obj_player_puppet',0,0)};const sync=()=>{H.sec();Gu.sec();H.guests[1].x=Gu.player.x;H.guests[1].y=Gu.player.y}
Gu.bag=[{item:'zsk_keycard'}];H.bag=[{item:'zsk_keycard'}];Gu.inter.zsk_hatch.f();H.inter.zsk_hatch.f();assert(!Gu.bag.length&&H.bag.length===1,'only one of two cards is used');sync()
assert.strictEqual(doorsOf(H).length,2);assert.strictEqual(doorsOf(Gu).length,2);Gu.at(54,24);sync();assert.strictEqual(Gu.dark,.85);assert.strictEqual(H.dark,undefined)
Gu.inter.zsk_vault.f();sync();assert(H.g.zsk_unlocked&&q.zsk_unlocked);const mum=H.live.find(m=>m.npc_id==='zso_broodmother');assert(mum&&mum.obj==='obj_enemy_spider'&&mum.hp===900);assert.strictEqual(H.solids.length,Gu.solids.length)
const n0=guards(H);for(let i=0;i<80;i++)sync();assert.strictEqual(guards(H)-n0,10,'one more guard in each wave');assert(H.targets.length&&H.targets.every(t=>t[1]===H.guests[1].id));assert.strictEqual(H.sounds,0);assert(Gu.sounds>10)
const X=pc({coop:true,owner:false,shared:{raid:12345}}).raidStart();X.sec(40);assert(X.notes.filter(n=>/same version/.test(n)).length===1&&!X.inter.zsk_hatch)

// ---- odd cases ----
const N=pc({keycard:false}).raidStart();N.ev.day_changed(6,7);assert.deepStrictEqual(N.traders,{});N.sec();assert.strictEqual(N.markers,1);N.inter.zsk_hatch.f();N.sec();assert.strictEqual(doorsOf(N).length,2,'no key needed when switched off')
for(const r of [.2,.8]){const O=pc({others:false,rnd:()=>r}).raidStart();O.bag=[{item:'zsk_keycard'}];O.inter.zsk_hatch.f();O.sec();O.at(54,24);O.inter.zsk_vault.f();O.sec(80);assert(O.men().length>10&&O.men().every(m=>!/^zso/.test(m.npc_id)))}
const B=pc({doors:false}).raidStart();B.bag=[{item:'zsk_keycard'}];B.inter.zsk_hatch.f();B.sec();B.inter.zsk_down.f();assert(B.g.zsk_inside(B.player.x,B.player.y));B.inter.zsk_up.f();assert.deepStrictEqual([B.player.x,B.player.y],[B.g.zsk_hatch_x,B.g.zsk_hatch_y])
const F=pc({full:300}).raidStart();F.sec(3);assert(!F.g.zsk_ready&&!F.solids.length&&!F.live.some(m=>/enemy|human|chest/.test(m.obj)))
const S=pc({island:true}).raidStart();S.sec(3);assert(!S.inter.zsk_hatch&&!S.live.some(m=>/enemy|human|chest/.test(m.obj)))
const M=pc({area:1}).raidStart();M.sec(3);assert(!M.g.zsk_ready&&!M.solids.length)
console.log(foes.length,'enemies,',boxes.length,'containers, hatch',Math.round(far/16),'tiles from the train - ALL BUNKER TESTS PASSED')
