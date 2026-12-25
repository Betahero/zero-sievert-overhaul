// Runs the Last Train module against a stand-in for the game: alone, as two computers, and in odd cases.
// usage: node test_last_train.js [file with the names a mod may use] [game gamedata folder]
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert')
const DIR=path.join(__dirname,'..','Mods','ZS Overhaul - Last Train'),raw=fs.readFileSync(path.join(DIR,'init.script'),'utf8')
assert(raw.split('\n').every(l=>l.length<4095));const src=raw.replace(/--.*$/gm,'');assert(!/&&|\|\||\+\+|\?/.test(src.replace(/"[^"]*"/g,'')))
if(process.argv[2]){const ok=new Set(fs.readFileSync(process.argv[2],'utf8').split(/\s+/))
 for(const[,f]of src.replace(/"[^"]*"/g,'').matchAll(/\b([A-Z]\w+)\b/g))assert(ok.has(f),'the game has no '+f)}
const GD=process.argv[3],load=f=>JSON.parse(fs.readFileSync(path.join(GD,f),'utf8').replace(/^\uFEFF/,'').replace(/^\s*\/\/.*$/gm,'').replace(/,(\s*[}\]])/g,'$1')).data
const ITEMS=GD?Object.assign({},...['weapon','armor','backpack','injector'].map(f=>load(f+'.json'))):null,CHESTS=GD?load('chest.json'):null,NPCS=GD?load('npc.json'):null
// functions stored in the module may use only mod variables: a top level "let" seen from inside one is a bug
const lets=[...src.matchAll(/^let (\w+)/gm)].map(m=>m[1]);for(const l of lets){const b=src.replace(new RegExp('^let '+l+' .*$','m'),'');for(const f of b.matchAll(/^(zsl_\w+ = func|EventAssignFunction|ObjectSetScript|ObjectAddScript|FilterAssignFunction|CoopHandleCall)[\s\S]*?^\}/gm))assert(!new RegExp('\\b'+l+'\\(').test(f[0]),l+' used in '+f[1])}
const MW=300,MH=300,IH=600 // a map of 300 x 300 tiles with 300 more rows for the inside of buildings

function pc({owner=true,coop=false,area=3,doors=true,full=0,shared={},others=true,host=null,gates=2,hatch=true,rnd=Math.random,island=false}={}){
 const P={live:[],solids:[],inter:{},notes:[],timers:[],ev:{},ob:{},raid:false,id:1,shared,lights:{},targets:[],kept:[],calls:{},bag:[],dark:undefined,sounds:0,items:{},chests:{},traders:{},markers:0,drawn:[],texts:[],storm:false,storms:0,chance:undefined,filters:{},stop:20,peers:null}
 const T={indoor_floor:{},indoor_wall_below:{},indoor_wall_above:{}},nav=new Set();P.nav=nav;P.T=T
 const mk=(obj,x=0,y=0,o={})=>{const mine=/^zs._thing$/.test(obj),m={id:P.id++,obj,object_index:mine?'obj_mod_generic':'i_'+obj,x,y,...(mine?{object_id:obj}:{}),...o};P.live.push(m);return m};P.mk=mk
 const gen=()=>P.live.find(m=>m.obj==='obj_map_generator'),born=s=>gen().state===21?s:'dummy'
 const tile=(l,x,y)=>{const c=Math.floor(x/16),r=Math.floor(y/16);assert(l in T,l);if(c<0||r<0||c>=MW||r>=IH)return -1;return T[l][c+','+r]??(l==='indoor_floor'&&r>=MH?(r<MH+full||(r<MH+20&&c<P.stop*2)?842:32):0)}
 const npc=n=>/^zso_/.test(n)?others:!NPCS||n in NPCS,item=i=>i in P.items||(/^zso_bp/.test(i)?others:!ITEMS||i in ITEMS),chest=c=>c in P.chests||(/^zso_/.test(c)?others&&c.startsWith('zso_drop'):!CHESTS||c in CHESTS)
 const player=slot=>slot===0?P.player:P.guests&&P.guests[slot]
 const g={ModApiGetVersion:()=>5,ShowMessage:s=>{throw Error(s)},ShowDebugMessage:s=>P.notes.push(s),Floor:Math.floor,Abs:Math.abs,Min:Math.min,String,ArrayLength:a=>{assert(Array.isArray(a));return a.length},ArrayPush:(a,v)=>{a.push(v)},ArrayContains:(a,v)=>a.includes(v),
  StructSet:(o,k,v)=>{o[k]=v},StructGet:(o,k)=>{assert(k in o,k);return o[k]},StructExists:(o,k)=>k in o,Random:n=>rnd()*n,PointDistance:(a,b,c,d)=>Math.hypot(a-c,b-d),
  SpriteLoad:(n,f,c,rb,ox,oy)=>{const b=fs.readFileSync(path.join(DIR,f)),w=b.readUInt32BE(16),h=b.readUInt32BE(20);assert(c===1&&ox<=w&&oy<=h)},SpriteGet:n=>n,SoundLoad:(n,f)=>assert(fs.readFileSync(path.join(DIR,f)).toString('latin1',0,4)==='OggS'),SoundPlay:()=>{P.sounds++},
  ItemExists:item,ItemKeyCreate:(i,one)=>{assert(one===true);P.items[i]={}},ItemSetName:(i,v)=>{P.items[i].name=v},ItemSetDescription:()=>{},ItemSetPriceValue:(i,v)=>{P.items[i].value=v},ItemSetWeight:()=>{},ItemSetSpriteInventory:()=>{},ItemSetSpriteIngame:()=>{},
  TraderAddItem:(t,i,n)=>{P.traders[t]=i},ChestExists:chest,ChestCreate:c=>{P.chests[c]={items:[],special:[]}},ChestSetName:()=>{},ChestSetSprite:(c,s)=>assert(/^s_/.test(s)),ChestSetItemCount:(c,a,b)=>assert(a<=b),ChestSetItemDropChance:(...a)=>assert(a.length===5),
  ChestAddItem:(c,i,r)=>{assert(item(i)&&['common','uncommon','rare','epic'].includes(r),i);P.chests[c].items.push([i,r])},ChestAddSpecialItem:(c,i,p)=>{assert(chest(c)&&item(i)&&p>0&&p<=100);(P.chests[c]??={items:[],special:[]}).special.push([i,p])},
  ObjectGetAllInstances:r=>{assert(r!==-1&&r!==undefined);return typeof r==='string'?P.live.filter(m=>m.object_index===r||m.obj===r):typeof r==='number'?P.live.filter(m=>m.id===r):[r]},
  GetInstanceOfObject:n=>(assert(!/^zs._thing$/.test(n),'the game stops when it looks for a thing of a mod'),P.live.find(m=>m.obj===n)||{id:-1}).id,TileGet:tile,
  TileSet:(l,x,y,t)=>{assert(tile(l,x,y)!==-1&&t>=0&&t<3072);T[l][Math.floor(x/16)+','+Math.floor(y/16)]=t;return true},
  SolidAdd:(a,b,c,d)=>{assert(c>a&&d>b);P.solids.push([a,b,c,d]);assert(P.solids.length<400);return true},SolidRemove:(a,b,c,d)=>{const n=P.solids.length;P.solids=P.solids.filter(([x,y,u,v])=>!((x+u)/2>=a&&(x+u)/2<=c&&(y+v)/2>=b&&(y+v)/2<=d));assert.strictEqual(n-P.solids.length,1);return 1},
  ObjectCreate:()=>{},ObjectAddScript:(o,e,f)=>{P.ob[o+e]=f},ObjectSetScript:(o,e,f)=>{P.ob[o+e]=f},ObjectSpawn:(o,x,y)=>mk(o,x,y).id,
  InstanceCreate:(x,y,o)=>{assert(o!==undefined);const n=String(o).replace(/^i_/,'');if(/chest/.test(n))assert(owner);if(n==='obj_extraction_point')return mk(n,x,y,{minimum_dis_exit:96,draw_smoke:true,draw_timer:true,timer_exit:0}).id;if(/enemy/.test(n))assert(owner);return mk(n,x,y,/enemy/.test(n)?{state:born('mutant_patrol')}:{}).id},NpcSpawn:(n,x,y)=>{assert(owner&&npc(n),n);return mk('obj_npc_human_parent',x,y,{npc_id:n,state:born('human_general')}).id},NpcExists:npc,NpcKeepActive:(n,v)=>{P.kept.push(n);assert(P.kept.length<=64)},
  InteractableAdd:(i,x,y,r,l,f)=>{assert(l.length<=64);P.inter[i]={x,y,r,l,f};return true},InteractableRemove:i=>{assert(i in P.inter);delete P.inter[i]},PlayerSetPosition:(x,y)=>{P.player.x=x;P.player.y=y},LightAdd:(x,y,l)=>{P.lights[l]=(P.lights[l]||0)+1},
  CollisionWalkable:(x,y)=>{const c=Math.floor(x/16),r=Math.floor(y/16);if(island)return c>40&&c<80&&r>95&&r<112;return c>=0&&r>=0&&c<MW&&r<MH&&!(r>=P.stop*6-6&&r<=P.stop*6)&&!(c>200&&c<206)&&!nav.has(c+','+r)},// trees where the train stands, and a river
  Dsin:a=>Math.sin(a*Math.PI/180),EventAssignFunction:(e,f)=>{assert(!P.ev[e]);P.ev[e]=f},NightSetDarkness:v=>{P.dark=v},CameraShake:()=>{},
  CoopStateSet:(k,v)=>{assert(owner);shared[k]=v},CoopStateGet:(k,d)=>k in shared?shared[k]:d,CoopIsAuthority:()=>owner,CoopIsActive:()=>coop,CoopGetPlayers:()=>P.guests?[0,1]:[0],CoopGetPlayerCount:()=>coop?2:1,CoopGetPlayerInstance:s=>player(s).id,CoopNotice:s=>{assert(s.length<=200);P.notes.push(s)},
  CoopHandleCall:(n,f)=>{P.calls[n]=f},CoopCallHost:(n,a,cb)=>{const r=(host||P).calls[n](owner?0:1,a);if(cb)cb(r,true)},CoopMarkerAdd:()=>++P.markers,CoopMarkerRemove:()=>{P.markers--},
  InventoryIsOpen:()=>false,InventoryItemExists:i=>P.bag.some(b=>b.item===i),InventoryGetItems:()=>P.bag,InventoryRemove:b=>{P.bag=P.bag.filter(x=>x!==b)},
  NpcSetAiTarget:(n,t)=>{assert(owner&&typeof t==='number'&&typeof n==='number');const m=P.live.find(m=>m.id===n);if(m.state!=='human_general')return false;P.targets.push([n,t]);return true},GameIsInRaid:()=>P.raid,TimerExists:t=>t>0,TimerCreate:(s,f,r)=>P.timers.push(f),
  DrawRectangle:()=>{},DrawText:(x,y,t,c,a,z,ha,va)=>{assert(a===1&&z===1&&ha===1&&va===1);P.texts.push(t)},fa_center:1,fa_middle:1,Max:Math.max,FilterAssignFunction:(n,f)=>{assert(!P.filters[n]);P.filters[n]=f},
  EmissionSetChance:v=>{assert(owner);P.chance=v},EmissionIsActive:()=>P.storm,EmissionStart:()=>{assert(owner);if(P.storm)return false;P.storm=true;P.storms++;return true},DrawSpriteExt:(...a)=>{assert(a.length===9);P.drawn.push(a[0])},MAP_forest:1,MAP_makeshift_camp:2,MAP_industrial_area:3,MAP_swamp:4}
 for(const o of ['obj_enemy_ghoul','obj_enemy_ghoul_2','obj_enemy_zombie','obj_enemy_spider','obj_enemy_big','obj_npc_human_parent','obj_mod_generic'])g[o]=o
 vm.createContext(g);g.__tick=t=>{assert(Date.now()-t<=1000,'loop over a second');return true}
 const js=src.replace(/\bfunc\(/g,'function(').replace(/ and /g,' && ').replace(/ or /g,' || ').replace(/while \( (.*) \) \{/g,'while ( __tick(__t) && ($1) ) {').replace(/function\(([^)]*)\) \{/g,'function($1) { const __t=Date.now();')
 vm.runInContext('(function(){'+js+'})()',g,{filename:'Last Train'});P.g=g
 // the game's own order of making a map: the player first, a step of the player between any two stages, stage 16 plans the enemies' ways
 P.raidStart=()=>{P.live=[];P.solids=[];P.inter={};P.lights={};P.kept=[];P.targets=[];P.notes=[];nav.clear();for(const l in T)T[l]={};const map=mk('obj_map_generator',0,0,{state:0,area,g_indoor_w:MW,g_indoor_h:IH,map_height:MH*16,train_stop_x:P.stop,train_stop_y:P.stop});P.player=mk('obj_player',P.stop*96,P.stop*96);P.ev.player_spawn()
  for(;map.state<20;map.state++){for(let i=0;i<3;i++)P.ob.obj_playerstep_normal_event(P.player.id)
   if(map.state===10){if(doors){mk('obj_indoor',50,50);for(let i=0;i<8;i++)mk('obj_indoor',P.stop*96+300*Math.cos(i*.8)*(1+i%3),P.stop*96+300*Math.sin(i*.8)*(1+i%3))}mk('obj_chest_tool_box',70,70)}
   if(map.state===13)for(let i=0;i<gates;i++)mk('obj_extraction_point',i?1000:4400,i?1000:4500,{gate:true})
   if(map.state===16)for(let r=MH;r<IH;r++)for(let c=0;c<MW;c++)if(tile('indoor_floor',c*16,r*16)===32||P.solids.some(([a,b,x,y])=>c*16+15>a&&c*16<x&&r*16+15>b&&r*16<y))nav.add(c+','+r)
   if(map.state===17)P.live=P.live.filter(m=>m.obj!=='obj_indoor'&&m.obj!=='obj_chest_tool_box'&&!m.gate) // far things go to sleep
   if(map.state===19&&hatch)P.hatch=mk('zsk_thing',P.stop*96+300,P.stop*96+300),mk('zsk_thing',900,MH*16+900);if(map.state===19)P.ev.map_generated(area,map.id,owner)}
  map.state=21;P.raid=true;P.ev.enter_raid();P.train=mk('obj_train',P.stop*96+48,P.stop*96+56,{state:9,stop_x:P.stop*96+48,spd:9,spd_now:0,hold_x:P.stop*96+118});P.ev.exit_train();P.train.stop_x=-300;P.train.state=6;P.train.x=-400;P.player.y+=90;return P}
 P.sec=(n=1)=>{while(n--){P.timers[0]();for(let i=0;i<60;i++)P.ob.obj_playerstep_normal_event(P.player.id)}}
 P.men=()=>P.live.filter(m=>m.obj==='obj_npc_human_parent');P.at=(x,y)=>{P.player.x=g.zsl_x+x*16+8;P.player.y=g.zsl_y+y*16+8}
 P.draw=()=>{P.drawn=[];for(const m of P.live)if(m.obj==='zsl_thing')P.ob.zsl_thingdraw_normal_event(m.id);return P.drawn}
 return P}
const wall=(P,x,y)=>P.solids.some(([a,b,c,d])=>x>a&&x<c&&y>b&&y<d),doorsOf=P=>P.live.filter(m=>m.obj==='obj_indoor'),exits=P=>P.live.filter(m=>m.obj==='obj_extraction_point'),ghouls=P=>P.live.filter(m=>/ghoul/.test(m.obj)),boxesOf=P=>P.live.filter(m=>/chest/.test(m.obj)),hud=P=>{P.texts=[];P.ev.draw_gui();return P.texts.join('|')}
const flood=(P,a)=>{const k=p=>Math.floor(p.x/16)+','+Math.floor(p.y/16),seen=new Set([k(a)]),q=[...seen];while(q.length){const[x,y]=q.shift().split(',').map(Number);for(const[i,j]of[[1,0],[-1,0],[0,1],[0,-1]]){const n=(x+i)+','+(y+j);if(!seen.has(n)&&!P.nav.has(n)&&y+j<IH&&y+j>=MH){seen.add(n);q.push(n)}}}return p=>seen.has(k(p))}
const near=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
function checkYard(P){const z=P.g;for(const b of z.zsl_busy)for(const[p,w]of[[z.zsl_yard.depot,104],[z.zsl_yard.signal,72],...z.zsl_yard.wagons.map(w=>[w,84])])assert(near(p,b)>=w,'in front of a door or a hatch');const y=z.zsl_yard,all=[['depot',y.depot,56],['signal',y.signal,24],['phone',y.phone,8],...y.wagons.map((w,i)=>['wagon'+i,w,36])]
 for(const[n,p,w]of all){assert(P.g.CollisionWalkable(p[0],p[1]+16),n);assert(p[1]-20>z.zsl_home_y||p[1]+40<z.zsl_home_y||n==='phone','on the track: '+n);for(const[m,q]of all)if(m!==n&&n!=='phone'&&m!=='phone')assert(near(p,q)>=110,n+' on '+m)}
 for(const b of boxesOf(P))assert(!wall(P,b.x,b.y),'a container in a wall');return y}

// ---- alone: a normal raid until the phone is used ----
const A=pc().raidStart(),z=A.g;assert(z.zsl_ready);const y=checkYard(A);assert(y.has_depot&&y.wagons.length>=4,y.wagons.length);assert.strictEqual(z.zsl_gates.length,2);assert.strictEqual(y.more.length,0)
const ladder={x:z.zsl_x+z.zsl_ladder[0]*16+8,y:z.zsl_y+z.zsl_ladder[1]*16+8},route=flood(A,ladder);for(const b of boxesOf(A)){if(CHESTS)assert(b.tipo in CHESTS||b.tipo in A.chests,b.tipo);if(b.y>MH*16)assert(route(b),'no way to '+b.tipo)}
assert.strictEqual(boxesOf(A).length,y.wagons.length+z.zsl_chests.length)
A.sec(600);assert(A.notes.filter(n=>/station phone/.test(n)).length===1);assert(!ghouls(A).length&&!A.men().length&&!A.storms&&A.dark===undefined&&A.chance===undefined&&hud(A)===''&&!exits(A).length,'nothing happens without the phone');assert.strictEqual(A.train.x,-400)
const can=A.filters.container_can_open,w0=y.wagons[0];assert.strictEqual(can(true,'x',w0[0],w0[1]+12),false);assert.strictEqual(can(true,'x',w0[0]+90,w0[1]),undefined)
A.inter.zsl_depot.f();assert(/locked/.test(A.notes.at(-1)));A.inter.zsl_signal.f();assert.strictEqual(z.zsl_power,0)
// the call
const ph=A.inter.zsl_phone;ph.f();ph.f();assert(!A.inter.zsl_phone&&A.chance===0&&A.markers===3);assert.strictEqual(can(true,'x',w0[0],w0[1]+12),undefined)
const crew=A.men();assert.strictEqual(crew.length,6+z.zsl_people.reduce((n,p)=>n+p[2].length,0));for(const m of crew){if(m.y>MH*16){assert(route(m)&&!wall(A,m.x,m.y));assert(near([m.x,m.y],[ladder.x,ladder.y])>250)}else assert(z.zsl_gates.some(g=>near(g,[m.x,m.y])<150))}
A.sec();assert.strictEqual(A.dark,.75);assert(/ARRIVES IN 4:59/.test(hud(A)),hud(A))
// the depot: power runs out unless somebody stays at the switch
A.inter.zsl_depot.f();assert(/No power/.test(A.notes.at(-1)));[A.player.x,A.player.y]=[y.signal[0],y.signal[1]+20];A.inter.zsl_signal.f();A.sec(20);assert.strictEqual(z.zsl_power,45);assert(/Depot power: 45/.test(hud(A)))
A.player.x=y.depot[0];A.player.y=y.depot[1]+20;A.sec(44);assert.strictEqual(z.zsl_power,1);A.sec();const dep=A.inter.zsl_depot;dep.f();assert(!z.zsl_opened);z.CoopCallHost('power',z.zsl_code);dep.f();dep.f();assert(z.zsl_opened&&doorsOf(A).length===2&&!A.inter.zsl_depot&&A.draw().includes('zsl_depot_open'))
const[down,up]=doorsOf(A);assert.deepStrictEqual([down.tele_x,down.tele_y,up.tele_x,up.tele_y],[ladder.x,ladder.y,y.depot[0],y.depot[1]+14])
A.player.x=ladder.x;A.player.y=ladder.y;A.sec();assert.strictEqual(A.dark,.55);A.player.x=16;A.player.y=MH*16+400;A.dark='other';A.sec();assert.strictEqual(A.dark,'other','another place under the map keeps its light');[A.player.x,A.player.y]=[z.zsl_home_x,z.zsl_home_y+60]
const till=t=>{while(z.zsl_clock<t)A.sec()}
till(239);assert(!ghouls(A).length);till(240);assert.strictEqual(ghouls(A).length,4);assert(ghouls(A).every(g=>g.state==='mutant_alert'&&g.search_target_id===A.player.id)&&A.kept.length===4&&ghouls(A).every(g=>near([g.x,g.y],[A.player.x,A.player.y])>360&&near([g.x,g.y],[A.player.x,A.player.y])<500));assert(/horn/.test(A.notes.at(-1)));ghouls(A)[0].state='mutant_patrol';A.sec(5);assert(ghouls(A).every(g=>g.state==='mutant_alert'),'one that lost you comes again')
till(299);assert(!exits(A).length);till(301);assert.strictEqual(z.zsl_train,1);assert(A.train.x<z.zsl_home_x+2400);let last=1e9;while(z.zsl_train===1){A.sec();assert(A.train.x<=last);last=A.train.x;assert(z.zsl_clock<330,'the train takes too long')}
assert.strictEqual(A.train.x,z.zsl_home_x);assert.strictEqual(exits(A).length,1);const ex=exits(A)[0];assert.deepStrictEqual([ex.x,ex.y],[A.train.hold_x-8,A.train.y+16]);assert(/LEAVES IN/.test(hud(A)));const came=z.zsl_clock
till(359);assert.strictEqual(A.storms,0);till(361);assert.strictEqual(A.storms,1);assert.strictEqual(ghouls(A).length,9);till(419);assert.strictEqual(ghouls(A).length,15)
// somebody is boarding at the last moment
ex.timer_exit=200;A.sec(3);assert.strictEqual(z.zsl_train,2);assert.strictEqual(ex.minimum_dis_exit,96);ex.timer_exit=0;A.sec();assert.strictEqual(z.zsl_train,3);assert.deepStrictEqual([A.train.state,A.train.stop_x],[6,-300]);assert.strictEqual(ex.minimum_dis_exit,0);assert(!ex.draw_smoke);assert(/GONE/.test(hud(A)))
A.sec(120);assert.strictEqual(hud(A),'');assert.strictEqual(A.storms,1);assert.strictEqual(exits(A).length,1)
// next raid: all quiet again
const code=z.zsl_code;A.raid=false;A.ev.enter_hub();assert(A.dark===undefined&&A.chance===undefined&&A.markers===0);A.stop=21;A.storm=false;A.raidStart();A.sec(400);assert(z.zsl_ready&&!z.zsl_called&&z.zsl_code!==code&&A.inter.zsl_phone&&!ghouls(A).length&&A.timers.length===1)

// ---- two computers: the guest calls the train, the host holds the switch ----
const shared={called:7},H=pc({coop:true,shared}).raidStart(),Gu=pc({coop:true,owner:false,shared,host:H}).raidStart(),q=Gu.g
assert.strictEqual(H.g.zsl_code,q.zsl_code);assert(!boxesOf(Gu).length);H.guests={1:H.mk('obj_player_puppet',0,0)};const sync=(n=1)=>{while(n--){H.guests[1].x=Gu.player.x;H.guests[1].y=Gu.player.y;H.sec();Gu.sec()}}
sync();assert.deepStrictEqual(q.zsl_yard,H.g.zsl_yard);assert.strictEqual(H.solids.length,Gu.solids.length);const hy=H.g.zsl_yard;Gu.inter.zsl_phone.f();sync();assert(H.g.zsl_called&&q.zsl_called&&!Gu.men().length&&H.men().length>6)
;[H.player.x,H.player.y]=[hy.signal[0],hy.signal[1]+20];[Gu.player.x,Gu.player.y]=[hy.depot[0],hy.depot[1]+20];H.inter.zsl_signal.f();sync(60);assert.strictEqual(q.zsl_power,45,'one holds, the other goes in');Gu.inter.zsl_depot.f();sync();assert.strictEqual(doorsOf(H).length,2);assert.strictEqual(doorsOf(Gu).length,2)
while(H.g.zsl_clock<340)sync();assert.strictEqual(ghouls(H).length,6+7,'two more for the second player');assert.strictEqual(ghouls(Gu).length,0);assert(H.g.zsl_train===2&&q.zsl_train===2);assert.strictEqual(exits(Gu).length,1);assert.strictEqual(exits(H).length,1);assert.strictEqual(q.zsl_clock,H.g.zsl_clock)
while(H.g.zsl_clock<425)sync();assert(H.g.zsl_train===3&&q.zsl_train===3&&exits(Gu)[0].minimum_dis_exit===0);for(const P of[H,Gu])assert.strictEqual(P.notes.filter(n=>/train is gone/.test(n)).length,1)
const X=pc({coop:true,owner:false,shared:{raid:12345}}).raidStart();X.sec(40);assert(X.notes.filter(n=>/same version/.test(n)).length===1&&!X.inter.zsl_phone)

// ---- odd cases ----
for(const n of[0,1]){const O=pc({gates:n}).raidStart();if(n===0){assert(!O.g.zsl_ready);continue}
 assert.strictEqual(O.g.zsl_gates.length,2,'a second far exit');assert(near(O.g.zsl_gates[0],O.g.zsl_gates[1])>1000&&near(O.g.zsl_gates[1],[O.g.zsl_home_x,O.g.zsl_home_y])>500);assert.strictEqual(exits(O).length,1)}
const V=pc({others:false}).raidStart();V.sec();V.inter.zsl_phone.f();assert(V.men().length>6&&V.men().every(m=>!/^zso/.test(m.npc_id)))
const B=pc({doors:false}).raidStart();B.sec();B.inter.zsl_phone.f();B.inter.zsl_signal.f();B.inter.zsl_depot.f();B.inter.zsl_in.f();assert(B.g.zsl_inside(B.player.x,B.player.y));B.inter.zsl_out.f();assert.strictEqual(B.player.x,B.g.zsl_yard.depot[0])
const S=pc({island:true}).raidStart();S.sec();if(S.g.zsl_ready){S.inter.zsl_phone.f();while(S.g.zsl_clock<430)S.sec();assert.strictEqual(S.g.zsl_train,3)}
for(const o of[{full:300},{area:1}]){const F=pc(o).raidStart();F.sec(3);assert(!F.g.zsl_ready&&!F.solids.length&&!F.live.some(m=>/chest|zsl/.test(m.obj)))}
for(let i=0;i<25;i++){const P=pc({hatch:i%2>0}).raidStart();checkYard(P);assert.strictEqual(P.g.zsl_busy.length,i%2?12:11)}
console.log(crew.length,'guards,',y.wagons.length,'wagons, train in at',came,'s - ALL LAST TRAIN TESTS PASSED')
