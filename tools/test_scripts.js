// Runs the mod scripts against a stand-in for the game, filled with its real data.
// usage: node test_scripts.js <game gamedata folder>
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert')
const GD=process.argv[2],MODS=path.join(__dirname,'..','Mods')
const load=f=>JSON.parse(fs.readFileSync(path.join(GD,f),'utf8').replace(/^\uFEFF/,'').replace(/^\s*\/\/.*$/gm,'').replace(/,(\s*[}\]])/g,'$1')).data
const W=load('weapon.json'),P=load('w_mod.json'),B=load('barter.json'),M=load('medication.json'),F=load('consumable.json'),C=load('chest.json'),I=load('injector.json'),G=load('grenade.json'),T=load('trader.json')
const N=load('npc.json')
const mj=(m,f)=>JSON.parse(fs.readFileSync(path.join(MODS,'ZS Overhaul - '+m,'gamedata',f),'utf8')).data
for(const[k,v]of Object.entries(mj('Enemies','npc.json')))N[k]={...(N[v.copy_from]||N[k]||{}),...v}
Object.assign(C,mj('Enemies','chest.json'))
const items=new Set([W,P,B,M,F,I,G].flatMap(Object.keys)),vanilla=new Set(items)
// The game stops a script when a loop is still running after one second. Slow calls move this clock.
let clock=0,loaded=false,full=false
const calls=[],filters={},timers=[],boom=[],noise=[],mods={},drops={};let live=[],bodies=[],tumbles=[],bleed=0,roll=50
const ev={},save={},msgs=[],recipes=[],shop=[];const sprites={},once=[],draws={},falls=[];let cur='',host=true,bag=[],wound=0,raid=false
const wq=k=>i=>{assert(W[i],i);return W[i].weapon[k]},ws=k=>(i,v)=>{assert(typeof v==='number'&&v>0,i+k+v);W[i].weapon[k]=v}
const need=i=>assert(items.has(i),'missing item '+i)
const g={ModApiGetVersion:()=>5,ShowMessage:s=>{clock+=5000;msgs.push(s)},ShowDebugMessage:s=>console.log(s),String,Round:Math.round,ArrayLength:a=>a.length,
 ItemExists:i=>items.has(i),ItemGetName:i=>{need(i);return (W[i]||P[i]).basic.name},
 WeaponGetCaliber:wq('caliber'),WeaponGetDamage:wq('damage'),WeaponSetDamage:ws('damage'),WeaponGetRecoil:wq('recoil'),WeaponSetRecoil:ws('recoil'),WeaponGetPrecision:wq('precisione'),WeaponSetPrecision:ws('precisione'),
 ChestExists:c=>c in C,ChestSetItemCount:(c,a,b)=>{assert(C[c]&&a<=b);calls.push(c)},ChestSetItemDropChance:(c,...n)=>assert(C[c]&&n.length===4&&n.every(x=>x>=0&&x<=100)),
 ChestAddSpecialItem:(c,i,p)=>{assert(C[c]);need(i);assert(p>0&&p<=100);(drops[c]=drops[c]||[]).push(p)},
 StatDrainSet:(s,m,w)=>assert(['food','water'].includes(s)&&w==='raid'),
 ItemMedicalSetDuration:need,ItemMedicalSetHp:need,ItemMedicalSetWound:need,ItemConsumableSetRadiation:need,
 EventAssignFunction:(e,f)=>{(ev[e]=ev[e]||[]).push(f)},GameIsInRaid:()=>raid,PlayerAddWound:n=>{wound+=n},
 SpriteLoad:(n,f)=>assert(fs.existsSync(path.join(MODS,'ZS Overhaul - '+cur,f))),LanguageAddStrings:(l,f)=>assert(fs.existsSync(path.join(MODS,'ZS Overhaul - Blueprints',f))),
 ItemBarterCreate:i=>{assert(!items.has(i));items.add(i)},ItemActionAdd:(a,i)=>need(i),
 TraderAddItem:(t,i)=>{assert(T[t]);need(i);shop.push(i)},TraderRemoveItem:(t,i)=>{const n=T[t].items.length;T[t].items=T[t].items.filter(x=>x.item!==i);assert(T[t].items.length<n,t+i)},
 CraftingRecipeCreate:(p,m,l,inp,out)=>{assert(!loaded,'recipe added too late for the crafting list');assert([0,1,2,6,7,8,9,10].includes(p),'the workbench never shows this recipe type');assert(m===12);inp.forEach(x=>need(x[0]));need(out[0]);recipes.push([out[0],inp])},
 FileDataRead:(k,d)=>(clock+=2,k in save)?save[k]:d,FileDataWrite:(k,v)=>{save[k]=v},InventoryRemove:l=>{const i=bag.indexOf(l);if(i<0)return false;bag.splice(i,1);return true},
 SoundLoad:(n,f)=>assert(fs.existsSync(path.join(MODS,'ZS Overhaul - '+cur,f))),NpcExists:i=>i in N,SpriteGet:n=>{assert(/^s_/.test(n),n);return n},
 SpriteCreateRecoloured:(k,sp,p)=>{clock+=60;assert(/^s_/.test(sp)&&p.length&&p.every(x=>x.every(c=>/^#[0-9A-F]{6}$/.test(c))));sprites[k]=k;return k},SpriteFromKey:k=>k in sprites?sprites[k]:-1,
 NpcSetSpriteIdle:(i,x)=>{assert(N[i]&&x);N[i].sprite_idle=x},NpcSetSpriteMoving:(i,x)=>{assert(N[i]&&x);N[i].sprite_move=x},NpcSetSpriteDead:(i,x)=>{assert(N[i]&&x);N[i].sprite_dead=x},NpcSetChestDropped:(i,c)=>{assert(N[i]&&C[c]);N[i].chest_dropped=c},
 CoopIsAuthority:()=>host,Random:()=>roll,ObjectGetAllInstances:o=>o==='anim'?falls:o==='tumble'?tumbles:o===214?bodies:typeof o==='string'?live.filter(n=>n.obj===o):o&&o.id?[o]:[],StructExists:(o,k)=>k in o,StructGet:(o,k)=>o[k],StructSet:(o,k,v)=>{o[k]=v},ArrayPush:(a,v)=>{a.push(v)},
 ObjectAddScript:(o,e,f)=>{assert(['draw_normal_event','draw_end_event','step_normal_event'].includes(e)&&f);(draws[o]=draws[o]||{})[e]=f},ObjectGetName:n=>n===214?'obj_chest_general':n===215?'obj_chest_bag':'x',GetInstanceOfObject:o=>(o==='obj_weapon_feel_fall'?tumbles:falls)[0]||-1,
 NpcInstanceSetHp:(n,h)=>{n.hp=h},GrenadeSpawn:(i,x,y)=>{const z={id:99,grenade:i,x,y};boom.push(z);return z},FilterAssignFunction:(e,f)=>{filters[e]=f},
 PlayerAddBleed:n=>{bleed+=n},PlayerAddModifier:(k,st,v)=>{mods[k]=v},PlayerRemoveModifier:k=>{delete mods[k]},SoundPlayAt:()=>1,RoamingAddNoise:(x,y)=>noise.push([x,y]),
 PointDistance:(a,b,c,d)=>Math.hypot(a-c,b-d),InstanceExists:t=>!!(t&&t.id),TimerExists:h=>h>0,TimerCreate:(t,f,rep)=>{if(rep){timers.push(f);return timers.length}once.push(f);return 1000},
 obj_enemy_ghoul:'obj_enemy_ghoul',obj_enemy_blink:'obj_enemy_blink',obj_enemy_spider:'obj_enemy_spider',
 CraftingType_Extras:10,Base_Module_Workshop:12,CoopNotice:s=>msgs.push(s),
 InventoryAdd:l=>{need(l.item);clock+=2;if(full)return false;const m=Math.max(1,stack(l.item));bag.push({item:l.item,quantity:Math.min(l.quantity,m),durability:l.durability,mods:l.mods});return true},
 InventoryGetItems:()=>[...bag],InventoryIsOpen:()=>open,ItemGetStackLimit:i=>stack(i),ItemGetCategory:i=>W[i]?'weapon':'other',Ord:c=>c.charCodeAt(0),KeyboardCheck:k=>held===k,KeyboardCheckPressed:k=>pressed===k,MouseGuiX:()=>mx,MouseGuiY:()=>my,MouseCheckButtonPressed:b=>b===(click===true?1:click),MouseCheckButton:b=>mheld===b,mb_left:1,mb_middle:3,mb_side1:4,mb_side2:5,fa_center:1,fa_middle:1,DrawRectangle:()=>{},DrawText:(x,y,t)=>{label=t},
 CoopSettingRegister:(k,o)=>{assert(o.label&&o.values.includes(o.default)&&o.values.length===o.labels.length);opts[k]=o;sets[k]=o.default},CoopGetSetting:k=>{assert(k in sets,k);return (joined?hostSets:sets)[k]},CoopSettingSet:(k,v)=>{assert(!joined&&opts[k].values.includes(v),k+v);sets[k]=v},
 CoopIsActive:()=>joined,CoopIsHost:()=>!joined,FileDataExists:k=>k in save,StashIsOpen:()=>stash,StructRemove:(o,k)=>{delete o[k]},ItemIsQuestItem:i=>i==='quest',ItemCanBeSold:i=>i!=='keep',
 LootTake:l=>{const i=chest.indexOf(l);assert(i>=0,'took an item that is not in the container');chest.splice(i,1);return true}}
const opts={},sets={},hostSets={loot_key:'Z',put_away:1};let joined=false,stash=false
let pressed=0,mx=0,my=0,click=false,mheld=0,label='',open=false,held=0,chest=[];const stack=i=>W[i]?1:10
for(const s of ['ItemSetName','ItemSetDescription','ItemSetPriceValue','ItemSetWeight','ItemSetSpriteInventory','ItemSetSpriteIngame'])g[s]=need
const limits={};g.ItemSetStackLimit=(i,n)=>{need(i);limits[i]=n}
vm.createContext(g)
const fire=(e,...a)=>(ev[e]||[]).forEach(f=>f(...a))
g.__now=()=>clock;g.__tick=t=>{assert(clock-t<=1000,'script loop ran longer than a second');return true}
const before=structuredClone(W)
for(const mod of ['Weapons','Enemies','Loot','Survival','Blueprints']){
 cur=mod
 let src=fs.readFileSync(path.join(MODS,'ZS Overhaul - '+mod,'init.script'),'utf8').replace(/--.*$/gm,'').replace(/\bfunc\(/g,'function(').replace(/ and /g,' && ').replace(/ or /g,' || ').replace(/ != -1/g,' !== -1')
 .replace(/while \( (.*) \) \{/g,'while ( __tick(__t) && ($1) ) {').replace(/function\(([^)]*)\) \{/g,'function($1) { const __t=__now();')
 vm.runInContext('(function(){const __t=__now();'+src+'})()',g,{filename:mod})
}
assert.strictEqual(W.akm.weapon.damage,26);assert(W.akm.weapon.damage>before.akm.weapon.damage)
assert(calls.every(c=>!c.startsWith('quest')))
// wounds: only heavy hits, only in raids
fire('player_damaged',{},50,20);assert.strictEqual(wound,0);raid=true;fire('player_damaged',{},10,90);fire('player_damaged',{},50,0);assert.strictEqual(wound,0);fire('player_damaged',{},50,20);assert.strictEqual(wound,3)
loaded=true
// blueprints: recipes exist from the start, need the blueprint, and it comes back after crafting
const bp='zso_bp_vintar_bc',count=()=>bag.filter(x=>x.item===bp).length,later=()=>{while(once.length)once.shift()()}
assert.strictEqual(recipes.length,13);for(const[o,inp]of recipes){assert.strictEqual(inp[0][0],'zso_bp_'+o);assert(inp[1][1]>0&&inp[2][1]>0)}
fire('craft_completed','vintar_bc',1);assert.strictEqual(count(),1);fire('craft_completed','bandage',1);assert.strictEqual(bag.length,1)
fire('enter_hub');later();assert.strictEqual(bag.length,1)
// full backpack: owed, then handed over on the next visit; same for one learned in an older version
bag=[];full=true;fire('craft_completed','vintar_bc',1);assert.strictEqual(count(),0);full=false;fire('enter_hub');later();fire('enter_hub');later();assert.strictEqual(count(),1)
bag=[];save[bp]=1;fire('enter_hub');later();assert.strictEqual(count(),1)
// hold-to-loot: only while H is held, only from containers, nothing lost or doubled
const step=()=>draws.obj_player.step_normal_event({}),over=(l,w='other inventory')=>{fire('inventory_item_hover',l,w);step()},total=()=>[...bag,...chest].reduce((a,l)=>a+l.quantity,0)
bag=[{item:'bandage',quantity:8}];open=true;chest=[{item:'bandage',quantity:5},{item:'akm',quantity:1,durability:40,jammed:true,weapon_fire_mode:'automatic',mods:{}},{item:'vodka',quantity:1}];let[c1,c2,c3]=chest
over(c1);step();assert.strictEqual(chest.length,3);held=72;step();assert.strictEqual(chest.length,3)
// without the overhaul's screen files nothing answers: after 15 steps the mod picks up by itself, and leaves no trace on the item
over(c1);assert.strictEqual(c1.zso_move,1);for(let i=0;i<15;i++)step();assert.strictEqual(g.zso_screens,2);assert(!('zso_move' in c1));assert.strictEqual(chest.length,3)
over(c1);assert.deepStrictEqual(bag.map(x=>x.quantity),[10,3]);over(c2);assert.deepStrictEqual([bag[2].item,bag[2].durability,bag[2].jammed,bag[2].weapon_fire_mode],['akm',40,true,'automatic']);assert.strictEqual(chest.length,1)
stash=true;over(c3,'stash');stash=false;over(c3,'trader');over(c3,'player inventory');assert.strictEqual(chest.length,1);open=false;over(c3);assert.strictEqual(chest.length,1);open=true
// full backpack: says so once, leaves the item, still tops up stacks
full=true;const said=msgs.length;over(c3);over(c3);assert.deepStrictEqual([chest.length,msgs.length],[1,said+1]);chest.push({item:'bandage',quantity:9});const was=total();over(chest[1]);assert.strictEqual(total(),was);assert.deepStrictEqual([bag[1].quantity,chest[1].quantity],[10,2])
full=false;held=0;step();held=72;over(c3);assert.strictEqual(chest.length,1);held=0
// home-cooked food stays apart from found food
bag=[{item:'vodka',quantity:1,created_from_player:true}];chest=[{item:'vodka',quantity:1,created_from_player:false}];held=72;over(chest[0]);assert.deepStrictEqual(bag.map(x=>x.quantity),[1,1]);held=0;chest=[c3]
// stack sizes: only ever bigger, and the numbers Eriq asked for
const was0=i=>(M[i]||F[i]||I[i]||G[i]||B[i]||{basic:{stack_max:0}}).basic.stack_max,lim=i=>limits[i]||was0(i)
for(const i in limits)assert(limits[i]>was0(i),i)
for(const i of ['medikit_1','medikit_2','medikit_3','medikit_long','med_wound_1'])assert.strictEqual(lim(i),5)
assert.strictEqual(lim('med_wound_2'),2);for(const i in I)assert.strictEqual(lim(i),3)
assert.deepStrictEqual(['bread','water_bottle','pasta','tushonka_meat','bandage','grenade_f1'].map(lim),[3,2,2,4,4,4])
for(const i in F)assert(lim(i)>=2,i)
for(const i of ['anti_bleed_gel','bandage','bandage_military','bandage_sterilizzata','pills_anti_rad'])assert.strictEqual(lim(i),4)
for(const i in M)assert(lim(i)>=(i==='med_wound_2'?2:4),i)
// changing the loot key
const draw=(o={})=>{pressed=o.key?o.key.charCodeAt(0):0;click=o.click||false;[mx,my]=o.at||[0,0];label='';fire('draw_gui');pressed=0;click=false;return label},btn=[1400,950]
assert.strictEqual(draw(),'','the bar shows only with a container open');fire('container_opened',{},'x',true);assert(/key: H\./.test(draw()))
draw({key:'K'});assert(!save.zso_loot_key);draw({click:true});assert(/key: H\./.test(draw()))
assert(/Press a letter/.test(draw({click:true,at:btn})));assert(/another/.test(draw({key:'F'})));held=72;over(c3);assert.strictEqual(chest.length,1);held=0
assert(/key: K\./.test(draw({key:'K'})));assert.strictEqual(save.zso_loot_key,'K')
draw({click:true,at:btn});draw({click:true,at:btn});draw({key:'P'});assert.strictEqual(save.zso_loot_key,'K')
bag=[];chest=[{item:'vodka',quantity:1}];held=72;over(chest[0]);assert.strictEqual(chest.length,1);held=75;over(chest[0]);assert.strictEqual(chest.length,0)
over(bag[0],'player inventory');assert(/Ctrl/.test(draw()));step();assert(/key: K\./.test(draw()));assert.strictEqual(bag.length,1);held=0
draw({click:true,at:btn});open=false;assert.strictEqual(draw({key:'P'}),'');open=true;fire('container_opened',{},'x',false);assert(/key: K\./.test(draw()))
// mouse buttons 3 to 5 work too, left and right never become the key
for(const[b,n]of[[3,'Mouse 3'],[4,'Mouse 4'],[5,'Mouse 5']]){
 draw({click:true,at:btn});draw({click:2});assert.notStrictEqual(save.zso_loot_key,n);assert(draw({click:b}).includes('key: '+n));assert.strictEqual(save.zso_loot_key,n);fire('container_opened',{},'x',false)
 bag=[];chest=[{item:'vodka',quantity:1}];held=75;mheld=0;over(chest[0]);held=77;over(chest[0]);assert.strictEqual(chest.length,1);held=0;mheld=b;over(chest[0]);assert.strictEqual(chest.length,0);mheld=0}
draw({click:4});assert.strictEqual(save.zso_loot_key,'Mouse 5')
// the settings page and the key button change the same setting
{assert.strictEqual(sets.loot_key,'Mouse 5');sets.loot_key='L';fire('container_opened',{},'x',false);assert(/key: L\./.test(draw()));assert.strictEqual(save.zso_loot_key,'L')
 // a key saved by an older version is taken over once; a joined player keeps their own key and leaves the host's settings alone
 delete save.zso_key_moved;save.zso_loot_key='K';fire('container_opened',{},'x',false);assert.strictEqual(sets.loot_key,'K');sets.loot_key='H';fire('container_opened',{},'x',false);assert(/key: H\./.test(draw()))
 joined=true;fire('container_opened',{},'x',false);assert(/key: H\./.test(draw()));draw({click:true,at:btn});draw({key:'P'});assert.strictEqual(sets.loot_key,'H');fire('container_opened',{},'x',false);assert(/key: P\./.test(draw()));joined=false;fire('container_opened',{},'x',false);assert(/key: H\./.test(draw()))}
// with the screen files: the mod only asks, both ways, and takes the question back when it is answered
{const ask=(l,w,a)=>{over(l,w);const asked=l.zso_move===1;if(asked){l.zso_move=a;step();assert(!('zso_move' in l))}return asked},it=(item,quantity=1)=>({item,quantity})
 g.zso_screens=0;held=72;chest=[it('vodka')];bag=[it('akm')]
 assert(ask(chest[0],'other inventory',2));assert.strictEqual(g.zso_screens,1);assert.strictEqual(chest.length,1,'the mod must not move it a second time')
 assert(ask(bag[0],'player inventory',2));for(const i of['quest','keep'])assert(!ask(it(i),'player inventory',2));stash=true;for(const i of['quest','keep'])assert(ask(it(i),'player inventory',2));assert(ask(it('vodka'),'stash',2));stash=false
 const n=msgs.length,l=it('vodka');assert(ask(l,'player inventory',3));assert(!ask(l,'player inventory',3));assert.strictEqual(msgs.length,n+1);held=0;step();held=72;assert(ask(l,'player inventory',4));assert.strictEqual(msgs.length,n+1)
 held=0;step();held=72;sets.put_away=0;assert(!ask(bag[0],'player inventory',2));assert(ask(chest[0],'other inventory',2));sets.put_away=1
 open=false;assert(!ask(bag[0],'player inventory',2));open=true;held=0;assert(!ask(bag[0],'player inventory',2));bag=[];chest=[]}
// new mutants
let id=1;const spawn=(type,obj,r)=>{roll=r;const n={id:id++,obj,npc_id:type,npc_name:N[type].name,hp:N[type].hp,x:0,y:0,state:'mutant_patrol',target:-4,quest_contract_is_me:false};fire('npc_spawned',n,type);return n}
let h=spawn('ghoul','obj_enemy_ghoul',5),b=spawn('ghoul','obj_enemy_ghoul',20),o=spawn('ghoul','obj_enemy_ghoul',60)
assert.deepStrictEqual([h.npc_id,b.npc_id,o.npc_id],['zso_howler','zso_bloater','ghoul']);assert.deepStrictEqual([h.hp,b.hp],[38,95]);assert.strictEqual(h.npc_name,'Howler')
for(const[t,n]of[['blink','zso_blood_blink'],['wolf_brown','zso_alpha_wolf'],['spider','zso_venom_spider'],['boar','zso_ironhide']]){assert.strictEqual(spawn(t,'x',0).npc_id,n);assert.strictEqual(spawn(t,'x',99).npc_id,t)}
host=false;assert.strictEqual(spawn('ghoul','x',5).npc_id,'ghoul');host=true;raid=false;assert.strictEqual(spawn('ghoul','x',5).npc_id,'ghoul');raid=true
// death: quest credit as the normal mutant, then own body loot, and only the Bloater bursts
b.x=30;fire('npc_damaged',b,10,50,{});assert.strictEqual(b.npc_id,'zso_bloater');fire('npc_damaged',b,60,-5,{});assert.strictEqual(b.npc_id,'ghoul')
fire('npc_died',b,'ghoul',{},false,30,0);assert.strictEqual(b.npc_id,'zso_bloater');assert.strictEqual(boom.length,1);assert(/^s_/.test(boom[0].sprite_index),'co-op crashes when a grenade wears a mod sprite');assert(boom[0].throw_min===0&&boom[0].detonation_point<=boom[0].distance_travelled,'the burst must stay at the body');assert(boom[0].fuse_time===80&&boom[0].damage_max===70&&boom[0].x===30)
fire('npc_damaged',o,60,-5,{});fire('npc_died',o,'ghoul',{},false,0,0);assert.strictEqual(o.npc_id,'ghoul');assert.strictEqual(boom.length,1)
// skin: every pose the game can pick is drawn in the new colours, and the game gets its own sprite back
const POSES={ghoul:['s_ghoul_idle','s_ghoul_move','s_ghoul_attack1'],blink:['s_blink_idle','s_blink_run','s_blink_attack1'],spider:['s_enemy_spider_idle','s_enemy_spider_move'],
 wolf_brown:['idle1','run','a1','a2','eat','idle2','ringhio','sleep','ululato'].map(x=>'s_lupo_'+x),boar:['idle','run','frenata','gore','hit','raspare','root','walk'].map(x=>'s_enemy_cinghiale_'+x)}
for(const t in POSES){const d=draws['obj_enemy_'+t];for(const r of [0,99]){const n=spawn(t,'x',r);for(const p of POSES[t]){n.sprite_index=p;d.draw_normal_event(n);r?assert.strictEqual(n.sprite_index,p):assert(n.sprite_index.startsWith(n.npc_id+'_'),t+' '+p);d.draw_end_event(n);assert.strictEqual(n.sprite_index,p)}}}
// co-op: no enemy or body ever holds a mod sprite the game would send, and every computer paints them itself
const SQUADS=['zso_bandit_breacher','zso_bandit_marksman','zso_army_assault','zso_crimson_recon','zso_hunter_stalker','zso_watcher_zealot'],MUTS=['zso_howler','zso_bloater','zso_blood_blink','zso_alpha_wolf','zso_venom_spider','zso_ironhide']
for(const k of[...SQUADS,...MUTS])for(const s of['sprite_idle','sprite_move','sprite_dead'])assert(/^s_/.test(N[k][s]),k+' '+s)
assert(!('sprite_dead' in spawn('ghoul','x',5)))
for(const k of SQUADS)for(const s of['sprite_idle','sprite_move']){const n={id:id++,npc_id:k,sprite_index:N[k][s]};assert.strictEqual(filters.npc_draw(true,n),true);assert.strictEqual(n.sprite_index,k+s.replace('sprite',''));fire('npc_draw_end',n);assert.strictEqual(n.sprite_index,N[k][s])}
{const n={id:id++,npc_id:'zso_army_assault',sprite_index:'s_other'};assert.strictEqual(filters.npc_draw(false,n),false);fire('npc_draw_end',n);assert.strictEqual(n.sprite_index,'s_other')}
const body=k=>({id:id++,tipo:k&&N[k].chest_dropped,chest_sprite:k?N[k].sprite_dead:'s_box',sprite_index:k?N[k].sprite_dead:'s_box',visible:true})
fire('enter_raid');for(const total of[12,300]){bodies=[...SQUADS,...MUTS].map(k=>Object.assign(body(k),{k}));while(bodies.length<total)bodies.splice(6,0,body(''));host=false
 for(let i=0;i<30;i++)timers[1]();for(const c of bodies){assert.strictEqual(c.sprite_index,c.k?c.k+'_dead':'s_box');assert(/^s_/.test(c.chest_sprite),'the number sent to the other player must stay the game\'s own')}host=true}
{const c=Object.assign(body('zso_army_assault'),{});tumbles=[{id:id++,object_index:'tumble',waiting:true,chest:-4,spr:'s_x',dead_spr:-1},{id:id++,object_index:'tumble',waiting:false,chest:c,spr:N.zso_army_assault.sprite_move,dead_spr:c.chest_sprite}];bodies=[c];timers[1]()
 assert.deepStrictEqual(tumbles.map(t=>[t.spr,t.dead_spr]),[['s_x',-1],['zso_army_assault_move','zso_army_assault_dead']]);tumbles=[];bodies=[]}
// the Alpha Wolf stands its ground, normal wolves do not change
assert.strictEqual(spawn('wolf_brown','x',0).prologue_relentless,true);assert.strictEqual(spawn('wolf_brown','x',99).prologue_relentless,undefined);assert.strictEqual(spawn('boar','x',0).prologue_relentless,undefined)
// Ironhide: only its own falling animation is cut short
const iron=spawn('boar','x',0);falls.push({id:700,object_index:'anim',sprite_index:'s_enemy_cinghiale_die',x:50,y:50,image_index:0},{id:701,object_index:'anim',sprite_index:'s_enemy_cinghiale_die',x:0,y:0,image_index:0})
fire('npc_damaged',iron,300,-5,{});fire('npc_died',iron,'boar',{},false,0,0);later();assert.deepStrictEqual(falls.map(f=>f.image_index),[0,7]);assert.strictEqual(iron.npc_id,'zso_ironhide')
// howl: once, wakes those in range only, then rests
const pl={id:500,x:200,y:10};live=[h,{...o,id:90,x:300,state:'mutant_patrol'},{...o,id:91,x:900,state:'mutant_patrol'}]
fire('enter_raid');fire('enter_raid');assert.strictEqual(timers.length,2);timers[0]();assert.strictEqual(noise.length,0)
h.state='mutant_alert';h.target=pl;timers[0]();timers[0]();assert.strictEqual(noise.length,1);assert.strictEqual(live[1].state,'mutant_alert');assert.strictEqual(live[1].search_target_id,pl);assert.strictEqual(live[2].state,'mutant_patrol')
for(let i=0;i<26;i++)timers[0]();assert.strictEqual(noise.length,2)
// bites: damage unchanged, bleed or a slow that wears off
const bite=(n,c='mutant_melee')=>filters.player_damage(20,pl,n,c)
assert.strictEqual(bite(spawn('blink','x',0)),20);assert.strictEqual(bleed,1);bite(spawn('blink','x',99));bite(-4,'bullet');assert.strictEqual(bleed,1)
bite(spawn('spider','x',0));assert.strictEqual(mods.zso_venom,-25);for(let i=0;i<6;i++)timers[0]();assert(!('zso_venom' in mods))
// how often things turn up (share of groups, chance per container)
const RO=load('roaming.json').spawning,RM=mj('Enemies','roaming.json').spawning
for(const m of Object.keys(RM.maps)){const w={...RO.maps[m].weights,...RM.maps[m].weights};const t=Object.values(w).reduce((a,b)=>a+b,0),v=Object.entries(w).filter(([k])=>k.startsWith('zso_')).reduce((a,[,b])=>a+b,0),z=(w.ghoul_1||0)*(1-.76**3)+(w.wolf_1||0)*(1-.82**5)+(w.boar_1||0)*(1-.78**2);console.log(m,'new squads',(12*v/t).toFixed(1),'of 12 groups; groups with a new mutant',(12*z/t).toFixed(1))}
for(const c in drops)console.log('blueprint in',c,Math.round(100*(1-drops[c].reduce((a,p)=>a*(1-p/100),1)))+'%')
console.log(msgs.join('\n'));console.log('ALL TESTS PASSED')
