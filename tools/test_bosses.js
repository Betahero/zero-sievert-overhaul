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
for(const t of Object.values(RN.templates))assert(NEW[t.npc_id]);for(const[m,v]of Object.entries(RN.maps)){assert(RO.maps[m]);for(const t in v.weights)assert(RN.templates[t])}

// ---- pictures: real size of every strip, and as many frames as the game's own pose ----
const size=f=>{const b=fs.readFileSync(path.join(DIR,f));return[b.readUInt32BE(16),b.readUInt32BE(20)]}
const FR={s_big_idle:4,s_big_move:6,s_big_attack1:5,s_big_aggro:4,s_big_ruggito:2,s_enemy_spider_idle:2,s_enemy_spider_move:6},own={}

// ---- the stand-in game ----
let clock=0,live=[],id=1,roll=[],raid=true,host=true,coop=false,map={id:9000,area:3},walk=()=>true,seen=[],notices=[],groups=[],alerts=[],mods={},drawn=[],traits=[],boss=[],special=[]
const ev={},fl={},ob={},timers=[]
const mk=(obj,npc,x=0,y=0,o={})=>{const d={...N[(NEW[npc]||{}).copy_from],...N[npc],...NEW[npc]};const m={id:id++,obj,npc_id:npc,npc_name:d.name,hp:d.hp,x,y,faction:d.faction||'Bandits',state:'mutant_patrol',target:-4,sprite_index:'s_x_idle',sprite_idle:'s_x_idle',sprite_dead:'s_dead',mask_index:-1,image_alpha:1,image_xscale:1,image_index:0,hspd:1,vspd:1,unstuck_counter_timer:9,weapon_pointing_direction:0,draw_weapon:true,...o};live.push(m);return m}
const g={ModApiGetVersion:()=>5,ShowMessage:s=>{throw Error(s)},ShowDebugMessage:()=>{},Floor:Math.floor,Abs:Math.abs,ArrayLength:a=>a.length,ArrayPush:(a,v)=>{a.push(v)},
 StructExists:(o,k)=>{assert(o);return k in o},StructGet:(o,k)=>{assert(typeof k==='string'&&k!=='');return o[k]},StructSet:(o,k,v)=>{o[k]=v},
 SpriteLoad:(n,f,c,rb,ox,oy)=>{const[w,h]=size(f);assert(w%c===0,f);own[n]={c,w:w/c,h};assert(ox>0&&ox<w/c&&oy>0&&oy<h);return n},
 SpriteGet:n=>{assert(own[n]||/^s_/.test(n),n);return n},ItemExists:()=>true,ChestExists:c=>c in CN,ChestAddSpecialItem:(c,i,p)=>special.push([c,i,p]),NpcSetBoss:(n,b)=>{assert(NEW[n]&&b);boss.push(n)},
 ObjectGetAllInstances:r=>typeof r==='string'?live.filter(n=>n.obj===r):typeof r==='number'?live.filter(n=>n.id===r):r&&r.id?[r]:[],
 ObjectAddScript:(o,e,f)=>{(ob[o]=ob[o]||{})[e]=f},EventAssignFunction:(e,f)=>{assert(!ev[e],'the game keeps one function per event');ev[e]=f},FilterAssignFunction:(e,f)=>{assert(!fl[e]);fl[e]=f},
 DrawSpriteExt:(...a)=>{assert(a.length===9&&a.slice(1).every(n=>typeof n==='number'&&!isNaN(n)));drawn.push(a)},CoopIsActive:()=>coop,CoopIsAuthority:()=>host,CoopGetPlayers:()=>[0],CoopGetPlayerInstance:()=>pl,
 GameIsInRaid:()=>raid,Random:n=>{const r=roll.length?roll.shift():0;return Math.min(r,n)},CollisionWalkable:(x,y)=>walk(x,y),PointDistance:(a,b,c,d)=>Math.hypot(a-c,b-d),
 PointDirection:(a,b,c,d)=>(Math.atan2(b-d,c-a)*180/Math.PI+360)%360,AngleDifference:(a,b)=>((a-b+540)%360+360)%360-180,
 InstanceCreate:(x,y,o)=>mk(o,{obj_enemy_big:'big',obj_enemy_spider:'spider'}[o],x,y),InstanceExists:t=>!!(t&&t.id&&live.includes(t)),GetInstanceOfObject:()=>map,
 GrenadeSpawn:(i,x,y,dir,dist)=>{assert(items.has(i)&&dist>=0);const z={id:id++,obj:'grenade',i,x,y,dir,dist};seen.push(z);return z},
 NpcSetAiTrait:(n,t,v)=>{assert(['aggression','risk_tolerance'].includes(t));traits.push([n.id,t,v])},NpcAlert:(n,x,y,t)=>alerts.push([n,x,y]),CoopNotice:s=>notices.push(s),
 RoamingSpawnGroup:t=>{assert(RN.templates[t]);groups.push(t);for(let i=0;i<RN.templates[t].members;i++)mk('obj_npc_human_parent',RN.templates[t].npc_id)},RoamingAddNoise:()=>{},
 PlayerAddModifier:(k,s,v)=>{mods[k]=v},PlayerRemoveModifier:k=>{delete mods[k]},TimerExists:t=>t>0,TimerCreate:(s,f,r)=>{assert(s===1&&r);timers.push(f);return timers.length}}
for(const o of ['obj_enemy_big','obj_enemy_spider','obj_enemy_ghoul','obj_enemy_blink','obj_enemy_boar','obj_enemy_wolf_brown','obj_npc_human_parent'])g[o]=o
const MAPS={MAP_forest:1,MAP_makeshift_camp:2,MAP_industrial_area:3,MAP_swamp:4,MAP_city:8,MAP_npp_outskirts:11};Object.assign(g,MAPS)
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

// ---- arriving ----
ev.enter_raid();ev.enter_raid();assert.strictEqual(timers.length,1)
const at=(rolls,area=3)=>{clear();pl.x=-2000;pl.y=0;map.area=area;mk('obj_enemy_ghoul','ghoul',0,0);mk('obj_enemy_ghoul','ghoul',-1900,0);ev.enter_raid();roll=rolls;tick(7);roll=[];return live.filter(m=>g.zsb_is_giant(m.npc_id))}
let r=at([0,0,24,10,0]);assert.deepStrictEqual(r.map(m=>[m.npc_id,m.hp,m.x]),[['zso_brute',420,0],['zso_behemoth',1400,0]])
assert.strictEqual(r[1].sprite_dead,'zso_behemoth_dead');assert.strictEqual(r[1].mask_index,'zso_behemoth_mask')
tick(20);assert.strictEqual(live.filter(m=>g.zsb_is_giant(m.npc_id)).length,2,'only once per raid')
r=at([99,0,80,0]);assert.deepStrictEqual(r.map(m=>[m.npc_id,m.obj,m.hp]),[['zso_broodmother','obj_enemy_spider',900]])
assert.strictEqual(at([99,99]).length,0);assert.strictEqual(at([0,0,0,0],6).length,0,'not in the mall')
assert.strictEqual(at([0,1.5,1.5,0]).filter(m=>m.x<-1000).length,0,'never next to a player')
walk=(x)=>x<=0;assert.strictEqual(at([0,0]).length,0,'needs room');walk=()=>true
host=false;assert.strictEqual(at([0,0,0,0]).length,0);host=true
coop=true;r=at([0,0,0,0]);assert(r.length===2&&r.every(m=>m.sprite_dead==='s_dead'),'co-op bodies keep a game picture');coop=false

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
w.target=pl;ev.npc_damaged(w,18,302,pl);assert.strictEqual(groups.length,0);w.hp=150;ev.npc_damaged(w,18,150,pl);ev.npc_damaged(w,18,140,pl);assert.deepStrictEqual(groups,['zso_warden_backup']);assert.strictEqual(shot(w,100,0),40);assert.strictEqual(notices.length,1)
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
for(const m in RN.maps){const a={...RO.maps[m].weights,...(EN[m]||{}).weights,...RN.maps[m].weights},t=Object.values(a).reduce((x,y)=>x+y,0),p=k=>Math.round(100*(1-(1-(a[k]||0)/t)**12));console.log(m,'chance per raid: Juggernaut',p('zso_juggernaut')+'%,','The Warden',p('zso_warden')+'%')}
console.log('ALL BOSS TESTS PASSED')
