// Runs the Bosses module against a stand-in for the game, filled with its real data.
// usage: node test_bosses.js <game gamedata folder> <file with the names a mod may use, one per line>
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert')
const GD=process.argv[2],DIR=path.join(__dirname,'..','Mods','ZS Overhaul - Bosses')
const parse=s=>JSON.parse(s.replace(/^\uFEFF/,'').replace(/^\s*\/\/.*$/gm,'').replace(/,(\s*[}\]])/g,'$1')).data
const game=f=>parse(fs.readFileSync(path.join(GD,f),'utf8')),mine=f=>parse(fs.readFileSync(path.join(DIR,'gamedata',f),'utf8'))
const N=game('npc.json'),NEW=mine('npc.json'),C=game('chest.json'),CN=mine('chest.json'),RO=game('roaming.json').spawning,RN=mine('roaming.json').spawning,PRE=game('npc_preset.json')
const items=new Set(['weapon','w_mod','barter','medication','consumable','injector','grenade','armor','ammo','backpack'].flatMap(f=>Object.keys(game(f+'.json'))))
for(const c of Object.values(C))for(const i of [c.items].flat())if(i&&i.item)items.add(i.item) // repair kits are only listed there

// ---- data ----
for(const[k,v]of Object.entries(NEW)){
 assert(!(k in N),k);if(v.copy_from)assert(N[v.copy_from]);else assert(PRE[v.npc_preset],k)
 if(v.chest_dropped)assert(CN[v.chest_dropped],k)
 for(const i of [v.arma,v.armor].flat().filter(Boolean))assert(items.has(i),i)
 const known=new Set([...Object.keys(N.big),...Object.keys(N.killa),'copy_from']);for(const f in v)assert(known.has(f),k+' '+f)}
for(const[k,c]of Object.entries(CN)){const like=Object.keys(C.killa);for(const f in c)assert(like.includes(f),k+f);for(const i of c.items)assert(items.has(i.item),i.item)
 for(const r of ['uncommon','rare','epic','legendary'])assert.strictEqual(c['chance_'+r]>0,c.items.some(i=>i.rarity===r),k+' '+r)}
for(const t of Object.values(RN.templates))assert(NEW[t.npc_id]);for(const[m,v]of Object.entries(RN.maps)){assert(RO.maps[m]);for(const t in v.weights)assert(RN.templates[t]||(RO.templates[t]&&v.weights[t]===0&&v.forced_first_group===''))}
for(const[m,v]of Object.entries(RO.maps))if(v.forced_first_group)assert.strictEqual(RN.maps[m].forced_first_group,'',m+' still forces its boss')
for(const b of Object.values(RN.quest_boosts)){assert(b.guaranteed_groups===0&&b.weight_multiplier===1);for(const k of b.kill_ids)assert(N[k],k);for(const m of b.maps)assert(RO.maps[m].weights[b.template]>0,m+': the game skips a boost whose squad cannot come')}

// ---- pictures: real size of every strip, and as many frames as the game's own pose ----
const size=f=>{const b=fs.readFileSync(path.join(DIR,f));return[b.readUInt32BE(16),b.readUInt32BE(20)]}
const FR={s_big_idle:4,s_big_move:6,s_big_attack1:5,s_big_aggro:4,s_big_ruggito:2,s_enemy_spider_idle:2,s_enemy_spider_move:6},own={}

// ---- the stand-in game ----
let clock=0,live=[],id=1,roll=[],raid=true,host=true,coop=false,map={id:9000,area:3,train_stop_x:10,train_stop_y:2},SMALL=(x,y)=>x>=-2100&&x<1900&&y>=-300&&y<1100&&(x<1000||y>200),walk=(x,y)=>SMALL(x,y),seen=[],notices=[],groups=[],alerts=[],mods={},drawn=[],traits=[],boss=[],special=[]
let things=[],lights=0,state={},gone=[],made=[],quests=[],done=[],roamOn=true,variants=true,blocked=0
const EXTRA={zso_bandit_breacher:1,zso_bandit_marksman:1,zso_watcher_zealot:1},ev={},fl={},ob={},timers=[]
const mk=(obj,npc,x=0,y=0,o={})=>{const d={...N[(NEW[npc]||{}).copy_from],...N[npc],...NEW[npc]};const m={id:id++,obj,npc_id:npc,npc_name:d.name,hp:d.hp,x,y,faction:d.faction||'Bandits',state:'mutant_patrol',target:-4,sprite_index:'s_x_idle',sprite_idle:'s_x_idle',sprite_dead:'s_dead',mask_index:-1,image_alpha:1,image_xscale:1,image_index:0,hspd:1,vspd:1,unstuck_counter_timer:9,weapon_pointing_direction:0,draw_weapon:true,...o};live.push(m);return m}
const sets={}
const g={ModApiGetVersion:()=>5,ShowMessage:s=>{throw Error(s)},ShowDebugMessage:()=>{},Floor:Math.floor,String:String,StringStartsWith:(a,b)=>a.startsWith(b),Dcos:a=>Math.cos(a*Math.PI/180),Dsin:a=>Math.sin(a*Math.PI/180),ObjectCreate:n=>{ob[n]={}},ObjectSetScript:(n,e,f)=>{ob[n][e]=f},ObjectSpawn:(n,x,y)=>{assert(ob[n]);const t={id:id++,obj:n,x,y};things.push(t);return t},LightAdd:(x,y,l)=>{assert(l==='fire_barrel');lights++},CoopStateSet:(k,v)=>{assert(host,'only the host');state[k]=v},CoopStateGet:(k,d)=>k in state?state[k]:d,Abs:Math.abs,ArrayLength:a=>a.length,ArrayPush:(a,v)=>{a.push(v)},
 StructExists:(o,k)=>{assert(o);return k in o},StructGet:(o,k)=>{assert(typeof k==='string'&&k!=='');return o[k]},StructSet:(o,k,v)=>{o[k]=v},
 SpriteLoad:(n,f,c,rb,ox,oy)=>{const[w,h]=size(f);assert(w%c===0,f);own[n]={c,w:w/c,h};assert(ox>0&&ox<w/c&&oy>0&&oy<h);return n},
 SpriteGet:n=>{assert(own[n]||/^s_/.test(n),n);return n},ItemExists:()=>true,ChestExists:c=>c in CN,ChestAddSpecialItem:(c,i,p)=>special.push([c,i,p]),NpcSetBoss:(n,b)=>{assert(NEW[n]&&b);boss.push(n)},
 ObjectGetAllInstances:r=>r===-1||r===undefined?[{}]:r===-88?[{x:1500,y:700}]:typeof r==='string'?live.filter(n=>n.obj===r&&!n.asleep):typeof r==='number'?live.filter(n=>n.id===r):r&&r.id?[r]:[],
 ObjectAddScript:(o,e,f)=>{(ob[o]=ob[o]||{})[e]=f},EventAssignFunction:(e,f)=>{assert(!ev[e],'the game keeps one function per event');ev[e]=f},FilterAssignFunction:(e,f)=>{assert(!fl[e]);fl[e]=f},
 DrawSpriteExt:(...a)=>{assert(a.length===9&&a.slice(1).every(n=>typeof n==='number'&&!isNaN(n)));drawn.push(a)},CoopIsActive:()=>coop,CoopIsAuthority:()=>host,CoopGetPlayers:()=>[0],CoopGetPlayerInstance:()=>pl,
 CoopSettingRegister:(k,o)=>{assert(o.values.includes(o.default)&&o.values.length===o.labels.length);sets[k]=o.default},CoopGetSetting:k=>{assert(k in sets,k);return sets[k]},GameIsInRaid:()=>raid,Random:n=>{const r=roll.length?roll.shift():0;return Math.min(r,n)},CollisionWalkable:(x,y)=>walk(x,y),PointDistance:(a,b,c,d)=>Math.hypot(a-c,b-d),
 PointDirection:(a,b,c,d)=>(Math.atan2(b-d,c-a)*180/Math.PI+360)%360,AngleDifference:(a,b)=>((a-b+540)%360+360)%360-180,
 InstanceCreate:(x,y,o)=>{assert(Number.isFinite(x)&&Number.isFinite(y),'a place on the map');return o===777?mk('box','?',x,y):mk(o,{obj_enemy_big:'big',obj_enemy_spider:'spider',obj_enemy_ghoul:'ghoul'}[o],x,y)},InstanceExists:t=>!!(t&&t.id&&live.includes(t)),GetInstanceOfObject:o=>o==='obj_map_generator'?map:o==='obj_player'?pl:o==='obj_chest_bag'?{id:-7,object_index:777}:o==='obj_extraction_point'?{id:-8,object_index:-88}:live.find(m=>m.obj===o)||-1,ArrayContains:(a,v)=>a.includes(v),NpcExists:n=>variants&&n in EXTRA||n in N,NpcObjectDestroy:i=>{assert(typeof i==='number','destroys something that is there');gone.push(live.find(m=>m.id===i).npc_id);live=live.filter(m=>m.id!==i)},NpcSpawn:(n,x,y)=>{assert(Number.isFinite(x)&&Number.isFinite(y),'a place on the map');assert(g.NpcExists(n),n);made.push([n,x,y]);return mk('obj_mod_npc',n,x,y)},
 RoamingGetRaidInfo:()=>({roaming_on:roamOn,character_detail:quests.map(q=>'quest boost: zsb_quest_'+q+';').join(', ')}),StringPos:(a,b)=>b.indexOf(a)+1,QuestIsComplete:q=>done.includes(q),
 GrenadeSpawn:(i,x,y,dir,dist)=>{assert(items.has(i)&&dist>=0);const z={id:id++,obj:'grenade',i,x,y,dir,dist};seen.push(z);return z},
 NpcSetAiTrait:(n,t,v)=>{assert(['aggression','risk_tolerance'].includes(t));traits.push([n.id,t,v])},NpcAlert:(n,x,y,t)=>alerts.push([n,x,y]),CoopNotice:s=>notices.push(s),
 RoamingSpawnGroup:t=>{const T=RN.templates[t]||RO.templates[t];assert(T);if(blocked>0){blocked--;return undefined}groups.push(t);for(let i=0;i<T.members;i++)mk('obj_npc_human_parent',T.npc_id||t.replace('boss_',''));return{}},RoamingAddNoise:()=>{},
 PlayerAddModifier:(k,s,v)=>{mods[k]=v},PlayerRemoveModifier:k=>{delete mods[k]},TimerExists:t=>t>0,TimerCreate:(s,f,r)=>{assert(s===1&&r);timers.push(f);return timers.length}}
for(const o of ['obj_enemy_big','obj_enemy_spider','obj_enemy_ghoul','obj_enemy_blink','obj_enemy_boar','obj_enemy_wolf_brown','obj_npc_human_parent'])g[o]=o
const MAPS={MAP_forest:1,MAP_makeshift_camp:2,MAP_industrial_area:3,MAP_swamp:4,MAP_city:8,MAP_mall:6,MAP_npp_outskirts:11};Object.assign(g,MAPS)
const raw=fs.readFileSync(path.join(DIR,'init.script'),'utf8');assert(raw.split('\n').every(l=>l.length<4095))
const src=raw.replace(/--.*$/gm,'')
assert(!/&&|\|\||\+\+|\?/.test(src))
if(process.argv[3]){const ok=new Set(fs.readFileSync(process.argv[3],'utf8').split(/\s+/)),bare=src.replace(/"[^"]*"/g,'')
 for(const[,f]of bare.matchAll(/\b([A-Z]\w+)\b/g))assert(ok.has(f),'the game has no '+f)}
// every callback may only use its own lets and mod variables
for(const l of src.split('\n'))if(/^let (\w+)/.test(l)){const n=l.match(/^let (\w+)/)[1];assert(!new RegExp('^    .*\\b'+n+'\\(','m').test(src),n+' used inside a function')}
const pl={id:500,x:-2000,y:0,obj:'player'}
vm.createContext(g);g.__now=()=>Date.now();g.__tick=t=>{assert(Date.now()-t<=1000,'loop over a second');return true}
vm.runInContext('(function(){'+src.replace(/\bfunc\(/g,'function(').replace(/ and /g,' && ').replace(/ or /g,' || ').replace(/while \( (.*) \) \{/g,'while ( __tick(__t) && ($1) ) {').replace(/function\(([^)]*)\) \{/g,'function($1) { const __t=__now();')+'})()',g,{filename:'Bosses'})
live.push(pl)
assert.deepStrictEqual(boss,['zso_behemoth','zso_broodmother','zso_warden']);for(const[c]of special)assert(CN[c])
for(const id of ['zso_brute','zso_behemoth','zso_broodmother'])for(const[a,b]of g.zsb_skins[id])assert.strictEqual(own[b].c,FR[a],b)
for(const n of ['jugg','warden','wardenb'])assert.deepStrictEqual([own['zso_'+n+'_idle'].c,own['zso_'+n+'_move'].c],[2,3])
const tick=(n=1)=>{while(n--)timers[0]()},clear=()=>{live=[pl];seen=[]},near=(m,d=60)=>{pl.x=m.x+d;pl.y=m.y;m.target=pl;m.state='mutant_alert'}

// ---- is there a boss? One raid from making the map to 90 seconds in ----
const HOME={1:[['obj_enemy_human_bandit_boss','bandit_boss']],2:[['obj_enemy_human_bandit_boss_outpost','bandit_boss_outpost']],3:[['obj_horizon_commander_voss','horizon_commander_voss']],4:[],
 6:[['obj_boss_killa','killa'],['obj_watcher_devil','watcher_devil'],['obj_boss_rotking','rotking']],8:[['obj_boss_city','bandit_boss_city'],['obj_boss_condo','boss_condo']],11:[]}
const BOSS=new Set([...Object.values(HOME).flat().map(h=>h[1]),'arman','phantom','zso_behemoth','zso_broodmother','zso_warden'])
g.ev=ev;const frame=st=>{map.state=st;ob.obj_player.step_normal_event(pl)}
const raidOn=(area,rolls=[],home=HOME[area],mark=false)=>{clear();gone=[];made=[];groups=[];pl.x=-2000;pl.y=0;map.area=area
 mk('obj_enemy_ghoul','ghoul',0,0);mk('obj_enemy_ghoul','ghoul',-1900,0);home.forEach(([o,n],i)=>mk(o,n,500+100*i,40,{quest_contract_is_me:mark}))
 ev.player_spawn();roll=rolls;state={old:1};things=[];lights=0;for(const st of [14,16,17])frame(st);assert.strictEqual(gone.length,0,'not before the quests have marked their targets');frame(18);frame(18);ev.map_generated(area,map,host);frame(19);for(let i=0;i<700&&g.zsb_nest_step>0&&g.zsb_nest_step<3;i++)frame(20);frame(21);pl.x=968;pl.y=248;live.forEach(m=>{m.asleep=Math.hypot(m.x-pl.x,m.y-pl.y)>600});ev.enter_raid();const here=live.slice(1).filter(m=>BOSS.has(m.npc_id)).map(m=>m.npc_id);tick(90);roll=[]
 return{here,all:live.filter(m=>BOSS.has(m.npc_id)).map(m=>m.npc_id),brute:live.filter(m=>m.npc_id==='zso_brute').length}}
ev.enter_raid();ev.enter_raid();assert.strictEqual(timers.length,1)
// the tiny test map marks itself: nobody of ours comes, and the map's own enemies stay
map.zso_small=true;{const q=raidOn(1,[0,0,0,0]);assert.deepStrictEqual([q.all,gone,q.brute,things.length],[['bandit_boss'],[],0,0])}delete map.zso_small
// no boss: every spot is filled, by enemies that exist
let r=raidOn(1,[25]);assert.deepStrictEqual([r.all,gone,made.map(m=>m[1])],[[],['bandit_boss'],[500,508]])
// the settings page: never, or in every raid
sets.boss_chance=0;r=raidOn(1,[0]);assert.deepStrictEqual(r.all,[]);sets.boss_chance=100;r=raidOn(1,[99.9]);assert.notDeepStrictEqual(r.all,[]);sets.boss_chance=25
r=raidOn(6,[99]);assert.deepStrictEqual([r.all,gone.length,made.length],[[],3,6]);assert.strictEqual(live.filter(m=>m.npc_id==='ghoul').length,5,'ghouls take the place of the Rot King')
variants=false;r=raidOn(8,[99,0,1.9]);assert(made.length===4&&made.every(m=>N[m[0]]),'works without the Enemies folder');variants=true
// a boss: the picked one stays and the others are filled
r=raidOn(8,[0,1]);assert.deepStrictEqual([r.all,gone],[['boss_condo'],['bandit_boss_city']])
r=raidOn(2,[0,2]);assert.deepStrictEqual([r.all,gone],[['zso_behemoth'],['bandit_boss_outpost']]);let z=live.find(m=>m.npc_id==='zso_behemoth');assert.deepStrictEqual([z.hp,z.x,z.sprite_dead,z.mask_index],[1400,0,'zso_behemoth_dead','zso_behemoth_mask'])
r=raidOn(4,[0,0]);assert.deepStrictEqual(groups,['boss_phantom'])
blocked=2;r=raidOn(4,[0,0]);assert.strictEqual(groups.length,1,'tries again when there is no room');blocked=99;r=raidOn(4,[0,0]);assert.strictEqual(blocked,93,'and gives up');blocked=0
// quests: the boss is always there, and alone
quests=['bandit_boss_outpost'];r=raidOn(1,[99]);assert.strictEqual(r.all.length,0,"Orel's quest does not bring Lazar");r=raidOn(2,[0]);assert.deepStrictEqual([r.all,gone],[['bandit_boss_outpost'],[]]);quests=['killa'];r=raidOn(6,[0]);assert.deepStrictEqual(r.all,['killa']);quests=[]
r=raidOn(2,[99],HOME[2],true);assert.deepStrictEqual(r.all,['bandit_boss_outpost'],'a contract target stays')
roamOn=false;r=raidOn(6,[99]);assert.deepStrictEqual(r.all,['killa','watcher_devil','rotking']);done=['stilysh_one_part_1','stilysh_one_part_2','kill_boss_devil','chemical_document'];r=raidOn(6,[99]);assert.strictEqual(r.all.length,0);r=raidOn(2,[99],[...HOME[2],['obj_boss_arman','arman']]);assert.deepStrictEqual(gone,['arman']);done=[];roamOn=true
// other maps and guests are left alone
r=raidOn(9,[99],[]);assert.deepStrictEqual([r.all,gone],[[],[]])
host=false;r=raidOn(1,[0,0]);assert.deepStrictEqual([r.all,gone,made],[['bandit_boss'],[],[]]);host=true;tick(20);assert.strictEqual(live.filter(m=>g.zsb_is_giant(m.npc_id)).length,0,'a guest who takes over brings nothing in')
walk=()=>false;r=raidOn(2,[0,2]);assert(!live.some(m=>g.zsb_is_giant(m.npc_id)),'needs room');walk=SMALL
coop=true;r=raidOn(2,[0,2]);assert.strictEqual(live.find(m=>m.npc_id==='zso_behemoth').sprite_dead,'s_dead','co-op bodies keep a game picture');coop=false
// ---- the nest ----
const real=g.Random;g.Random=n=>Math.random()*n;const wood=(x,y)=>x>200&&y>200&&x<4600&&y<4600&&!((Math.floor(x/16)*7919+Math.floor(y/16)*104729)%23===0&&(x-3000)**2+(y-3000)**2>400**2)&&!(x>2000&&x<2100&&y<4000)
walk=wood;const nestOn=(area,always='')=>{g.zsb_always=always;const r=raidOn(area);g.zsb_always='';return r}
let sizes={};for(let i=0;i<10;i++){r=nestOn(i%2?1:4,'zso_broodmother');const n=g.zsb_nest;assert(n,'a nest every time');sizes[n[2]]=(sizes[n[2]]||0)+1;assert.deepStrictEqual(r.all,['zso_broodmother']);const b=live.find(m=>m.npc_id==='zso_broodmother');assert.deepStrictEqual([b.x,b.y],[n[0],n[1]])
 assert(Math.hypot(n[0]-968,n[1]-248)>=760&&Math.hypot(n[0]-1500,n[1]-700)>=560,'away from the train and the exits');assert.strictEqual(live.filter(m=>m.npc_id==='spider').length,3);assert.strictEqual(lights,1)
 assert.strictEqual(live.filter(m=>m.tipo==='zso_vault_nest').length,wood(n[0],n[1]-40*n[2]/112)?1:0);for(const k of ['zso_nest_victim','zso_vault_nest'])assert(CN[k])
 assert.strictEqual(things.filter(t=>t.zsb_name==='sac').length,6);for(const t of things){drawn=[];ob.zsb_nest_thing.draw_normal_event(t);assert.strictEqual(drawn.length,1);assert(own[drawn[0][0]]);if(t.zsb_name==='sac')assert.strictEqual(drawn[0][0],'zso_nest_sac_lit')}}
console.log('nest sizes',sizes,process.uptime().toFixed(1)+' s')
r=nestOn(1);while(r.all[0]==='zso_broodmother')r=nestOn(1);assert(g.zsb_nest&&lights===0);assert.strictEqual(live.filter(m=>m.npc_id==='spider').length,6,'smaller spiders keep the nest when she is out');assert.strictEqual(live.filter(m=>m.tipo==='zso_vault_nest').length,0)
// she stays, throws far, and hatches from the sacs
nestOn(4,'zso_broodmother');let mum=live.find(m=>m.npc_id==='zso_broodmother'),nx=g.zsb_nest[0],ny=g.zsb_nest[1];mum.x+=400;mum.y-=300;ob.obj_enemy_spider.step_normal_event(mum);assert(Math.abs(Math.hypot(mum.x-nx,mum.y-ny)-g.zsb_nest[2]*.55)<.01,'never leaves')
mum.hp_full=900;near(mum,300);seen=[];tick(12);assert(seen.length>=1);near(mum,400);seen=[];tick(12);assert.strictEqual(seen.length,0,'lets go of who backs off')
let before=new Set(live);near(mum,120);mum.hp=500;tick(1);let young=live.filter(m=>!before.has(m)&&m.npc_id==='spider');assert.strictEqual(young.length,3);const sacs=things.filter(t=>t.zsb_name==='sac');young.forEach((y,i)=>assert(Math.hypot(y.x-sacs[i].x,y.y+4-sacs[i].y)<2));tick(1)
assert.deepStrictEqual(sacs.map(t=>{drawn=[];ob.zsb_nest_thing.draw_normal_event(t);return drawn[0][0]==='zso_nest_sac_open'}),[true,true,true,false,false,false]);mum.hp=100;tick(2);assert.strictEqual(state.nest_open,2)
// webs slow you, only there
pl.x=nx+10;pl.y=ny;tick(1);assert.strictEqual(mods.zsb_web,-15);pl.x=nx+300;tick(1);assert(!('zsb_web' in mods))
notices=[];ev.exit_train();tick(2);assert.strictEqual(notices.length,1);assert(/to the (north|south)?(west|east)?\. /.test(notices[0])&&!/the \./.test(notices[0]),notices[0])
// a guest shows the same nest, makes nothing, and does not believe an older raid
const said={...state},from=things.map(t=>[t.zsb_name,t.x,t.y]);host=false;clear();map.area=4;ev.player_spawn();for(const st of [16,17,18,19,20,21])frame(st);ev.map_generated(4,map,false);things=[];Object.assign(state,said);ev.enter_raid();const count=live.length;tick(3);assert.deepStrictEqual(things.map(t=>[t.zsb_name,t.x,t.y]),from);assert.strictEqual(live.length,count);host=true;tick(3);assert.strictEqual(live.length,count,'nor after taking over the raid')
ev.enter_hub();ev.player_spawn();map.train_stop_x=11;things=[];tick(3);assert.strictEqual(things.length,0);map.train_stop_x=10
// no open place: she still comes, and stays around there
walk=(x,y)=>x<3000&&(Math.floor(x/64)+Math.floor(y/64))%2===0;r=nestOn(1,'zso_broodmother');walk=SMALL;assert(!g.zsb_nest)
g.Random=real
// how often, with real dice
const dice=g.Random;g.Random=n=>Math.random()*n
for(const a in HOME){const c={};let n=0,T=+a===1||+a===4?600:4000;for(let i=0;i<T;i++){r=raidOn(+a);assert(r.all.length<2,'one boss at most');assert(!live.some(m=>g.zsb_is_giant(m.npc_id)&&Math.hypot(m.x-968,m.y-248)<650),'never next to a player');assert.strictEqual(made.length>0||HOME[a].length<2,true);if(r.all[0]){n++;c[r.all[0]]=(c[r.all[0]]||0)+1}}
 console.log('map',a,'boss in',(100*n/T).toFixed(1)+'% of raids:',Object.entries(c).map(([k,v])=>k+' '+(100*v/T).toFixed(1)).join(', '));assert(Math.abs(n/T-0.25)<(0.04))}
g.Random=dice

// ---- looks ----
const P={zso_brute:'obj_enemy_big',zso_behemoth:'obj_enemy_big',zso_broodmother:'obj_enemy_spider'}
for(const[n,o]of Object.entries(P))for(const[a,b]of g.zsb_skins[n]){const m=mk(o,o==='obj_enemy_big'?'big':'spider',0,0,{sprite_index:a});ob[o].draw_normal_event(m);assert.strictEqual(m.sprite_index,a);ob[o].draw_end_event(m)
 m.npc_id=n;ob[o].draw_normal_event(m);assert.strictEqual(m.sprite_index,b);assert(own[m.mask_index]);ob[o].draw_end_event(m);assert.strictEqual(m.sprite_index,a)}
const man=(n,o={})=>mk('obj_npc_human_parent',n,0,0,{hp_full:320,...o})
const look=m=>{assert.strictEqual(fl.npc_draw(true,m),true);const s=m.sprite_index;drawn=[];ev.npc_draw_end(m);assert(/^s_/.test(m.sprite_index));return s}
let w=man('zso_warden');assert.strictEqual(look(w),'zso_warden_idle');assert.strictEqual(drawn[0][0],'zso_warden_gun');assert.strictEqual(w.draw_weapon,false)
w.sprite_index='s_x_run';w.hp=100;assert.strictEqual(look(w),'zso_wardenb_move');assert.strictEqual(look(man('zso_juggernaut')),'zso_jugg_idle')
let other=man('bandit_novice');fl.npc_draw(true,other);assert.strictEqual(other.sprite_index,'s_x_idle');assert.strictEqual(other.draw_weapon,true)

// ---- plates: front, side, back; gone at half health ----
const shot=(m,x,y)=>fl.npc_damage(40,m,{id:700,x,y});w=man('zso_warden');let j=man('zso_juggernaut')
assert.deepStrictEqual([shot(w,100,0),shot(w,0,100),shot(w,-100,0),shot(j,100,0),shot(j,-100,5)],[18,40,40,20,40]);assert.strictEqual(fl.npc_damage(40,w,-4),40);assert.strictEqual(shot(other,100,0),40)
j.weapon_pointing_direction=180;assert.strictEqual(shot(j,-100,0),20)
w.target=pl;groups=[];notices=[];ev.npc_damaged(w,18,302,pl);assert.strictEqual(groups.length,0);w.hp=150;ev.npc_damaged(w,18,150,pl);ev.npc_damaged(w,18,140,pl);assert.deepStrictEqual(groups,['zso_warden_backup']);assert.strictEqual(shot(w,100,0),40);assert.strictEqual(notices.length,1)
tick(4);assert.strictEqual(alerts.length,3);live=live.filter(m=>m!==w);tick(8);assert.strictEqual(alerts.length,3,'no more calls once The Warden is dead')

// ---- slam ----
clear();let b=mk('obj_enemy_big','zso_behemoth',0,0,{hp_full:1400});const step=()=>ob.obj_enemy_big.step_normal_event(b);step();assert.strictEqual(b.unstuck_counter_timer,9)
near(b);tick(4);assert.strictEqual(seen.length,1);const s=seen[0];assert(/^s_/.test(s.sprite_index)&&s.throw_min===0&&s.fuse_time===52)
let f=[];for(let i=0;i<51;i++){step();f.push(b.image_index);assert(i>49||b.state==='big_attack1'&&b.hspd===0)}assert.deepStrictEqual([...new Set(f)],[0,1,2,3,4]);assert.strictEqual(b.zsb_slam,0);assert.strictEqual(b.unstuck_counter_timer,0)
b.state='mutant_alert';tick(3);assert.strictEqual(seen.length,1);tick(5);assert.strictEqual(seen.length,2);near(b,200);tick(20);assert.strictEqual(seen.length,2)
assert.strictEqual(fl.npc_damage(45,b,s),0);assert.strictEqual(fl.npc_damage(45,other,s),45)
let small=mk('obj_enemy_big','big');near(small);tick(10);ob.obj_enemy_big.step_normal_event(small);assert(!('zsb_slam' in small),'a normal Big is left alone')

// ---- Broodmother ----
clear();b=mk('obj_enemy_spider','zso_broodmother',0,0,{hp_full:900});tick(9);assert.strictEqual(seen.length,0);near(b,120);tick(4);assert.strictEqual(seen.length,1);assert(/^s_/.test(seen[0].sprite_index)&&Math.round(seen[0].dist)===120)
b.hp=500;tick(3);assert.strictEqual(live.length,5);assert(live.slice(2).every(m=>m.npc_id==='spider'&&m.state==='mutant_alert'&&m.search_target_id===pl));b.hp=100;tick(9);assert.strictEqual(live.length,8)
assert.strictEqual(fl.player_damage(20,pl,b,'mutant_melee'),20);assert.strictEqual(mods.zsb_venom,-30);tick(5);assert(!('zsb_venom' in mods));fl.player_damage(20,pl,small,'mutant_melee');fl.player_damage(20,pl,undefined,'fall');assert(!('zsb_venom' in mods))

// ---- dying: quest credit for the Brute, own loot for all ----
b=mk('obj_enemy_big','zso_brute',0,0,{zso_type:'zso_brute'});ev.npc_damaged(b,9,-3,pl);assert.strictEqual(b.npc_id,'big');ev.npc_died(b,'big',pl,false,0,0);assert.strictEqual(b.npc_id,'zso_brute')
ev.npc_died(-4,'x',pl,true,0,0);ev.enter_hub();assert(!('zsb_venom' in mods))
// how often the armored men turn up, with the Enemies module's squads if it is there
const EF=path.join(DIR,'..','ZS Overhaul - Enemies','gamedata','roaming.json'),EN=fs.existsSync(EF)?parse(fs.readFileSync(EF,'utf8')).spawning.maps:{}
for(const m in RN.maps){const a={...RO.maps[m].weights,...(EN[m]||{}).weights,...RN.maps[m].weights},t=Object.values(a).reduce((x,y)=>x+y,0),p=k=>Math.round(100*(1-(1-(a[k]||0)/t)**12));console.log(m,'chance per raid: Juggernaut',p('zso_juggernaut')+'%')}
console.log('ALL BOSS TESTS PASSED')
