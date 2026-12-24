// Runs the Tiers module against a stand-in for the game, filled with its real data.
// usage: node test_tiers.js <game gamedata folder>
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert')
const GD=process.argv[2],DIR=path.join(__dirname,'..','Mods','ZS Overhaul - Tiers')
const load=f=>JSON.parse(fs.readFileSync(path.join(GD,f),'utf8').replace(/^\uFEFF/,'').replace(/^\s*\/\/.*$/gm,'').replace(/,(\s*[}\]])/g,'$1')).data
const files=['weapon','w_mod','armor','backpack','medication','consumable'],I=Object.assign({},...files.map(f=>load(f+'.json'))),C=load('chest.json'),base=structuredClone(I)
const need=i=>{assert(I[i],'missing item '+i);return I[i]},num=v=>assert(typeof v==='number'&&Number.isFinite(v),'not a number: '+v)
// a tier of the game's one second limit: every call that copies or changes an item costs a little
let clock=0,slowest=0,rnd=Math.random,rolls=null,worn,ready=false;const ev={},fl={},sprites={},drops={},spr=new Set(Object.values(I).flatMap(v=>[v.basic.sprite_inv,v.basic.sprite_ingame]))
const setw=k=>(i,v)=>{num(v);need(i).weapon[k]=v},getw=k=>i=>need(i).weapon[k],setb=k=>(i,v)=>{num(v);need(i).backpack[k]=v},setm=k=>(i,v)=>{need(i).basic[k]=v}
const copy=v=>JSON.parse(JSON.stringify(v)),md=l=>l.mod_data=l.mod_data||{}
const STATS={weapon:['damage','accuracy','recoil','ergonomics','reload_time'],armor:['class','fragility','melee','radiation','anomaly']}
const ammo=load('ammo.json')
const g={ObjectGetAllInstances:r=>r&&typeof r==='object'?[r]:[],ModApiGetVersion:()=>5,ShowMessage:s=>assert.fail(s),ShowDebugMessage:()=>{},String:v=>Number.isFinite(v)&&!Number.isInteger(v)?v.toFixed(2):String(v),Round:Math.round,Ceil:Math.ceil,ArrayLength:a=>a.length,ArrayPush:(a,v)=>{a.push(v)},
 ItemExists:i=>i in I,ItemGetName:i=>need(i).basic.name,ItemGetCategory:i=>need(i).basic.category,ItemGetPriceValue:i=>need(i).basic.value,
 ItemSetName:setm('name'),ItemSetDescription:setm('description'),ItemSetPriceValue:setm('value'),ItemSetWeight:setm('weight'),
 ItemSetSpriteInventory:(i,s)=>{assert(spr.has(s),s);need(i).basic.sprite_inv=s},ItemSetSpriteIngame:(i,s)=>{assert(spr.has(s),s);need(i).basic.sprite_ingame=s},
 WeaponCopy:(n,o)=>{clock+=1;assert(!I[n]);I[n]=structuredClone(need(o));I[n].basic.name='No Name'},
 WeaponModCreate:(id,type,acc,damage,ergo,recoil,reload,optic,fits,slots)=>{clock+=1;assert(!I[id]);[acc,damage,ergo,recoil,reload].forEach(num);assert(!['laser','torch'].includes(type))
  I[id]=structuredClone(I.mod_ak74_grip_s_3);I[id].weapon_mod={type,acc,damage,ergo,recoil,reload_speed:reload,position:type==='silencer'?['brake']:[type],weapon_id:fits,weapon_all:!fits.length,handguard:Object.fromEntries(slots.map(s=>(s.slice(1).forEach(num),[s[0],{x:s[1],y:s[2]}])))}},
 WeaponModMagazineConfigure:(i,e,s,r)=>{[e,s,r].forEach(num);const m=need(i).weapon_mod;assert(m.type==='magazine'&&Number.isInteger(s));m.magazine_size=s},
 WeaponModSilencerConfigure:(i,s)=>{assert(/^snd/.test(s),s);assert(need(i).weapon_mod.type==='silencer')},
 WeaponModScopeConfigure:(i,o,a,b,c,img)=>{[a,b,c].forEach(num);assert(typeof img==='string'&&typeof o==='boolean');const m=need(i).weapon_mod;assert(m.type==='scope');m.scope_mult_eff_range=c},
 WeaponModCompatibleWeaponsConfigure:(i,a)=>{a.forEach(need);const m=need(i).weapon_mod;m.weapon_id=a;m.weapon_all=!a.length},
 ItemBackpackSetWeight:setb('weight'),ItemBackpackSetErgonomic:setb('ergonomic'),ItemBackpackSetMovementSpeed:setb('movement_speed'),
 WeaponIsModdable:getw('moddable'),
 ChestExists:c=>c in C,ChestAddSpecialItem:(c,i,p)=>{assert(C[c]);need(i);(drops[c]=drops[c]||[]).push([i,p])},
 SpriteCreateFromPixels:(k,w,h,f)=>{assert.strictEqual(f[0].length,w*h);sprites[k]=[w,h,f[0]]},
 EventAssignFunction:(e,f)=>{assert(!ev[e]);ev[e]=f},FilterAssignFunction:(e,f)=>{fl[e]=f},
 Random:n=>rnd()*n,Irandom:n=>Math.floor(rnd()*(n+1)),StringPos:(a,b)=>{assert(typeof b==='string');return b.indexOf(a)+1},IsString:s=>typeof s==='string',StructExists:(o,k)=>k in o,StructGet:(o,k)=>o[k],StructSet:(o,k,v)=>{o[k]=v},StructGetNames:o=>Object.keys(o),
 LootSetData:(l,k,v)=>{if(v===undefined)delete md(l)[k];else md(l)[k]=copy(v)},LootGetData:(l,k,d)=>l.mod_data&&k in l.mod_data?copy(l.mod_data[k]):d,
 LootSetStat:(l,s,m,a)=>{num(m);num(a);assert(STATS[need(l.item).basic.category].includes(s));(l.stats=l.stats||{})[s]=[m,a]},
 LootSetBadge:(l,c,k,col,sc)=>{assert(['tl','tr','bl','br'].includes(c));if(k===undefined){delete l.badge;return}assert(sprites[k],k);assert(/^#[0-9A-F]{6}$/.test(col));l.badge=k},LootSetColour:(l,c)=>{l.colour=c},EquipmentGet:s=>s==='armor'?worn:pack,ItemGetWeight:i=>need(i).basic.weight,ItemSetScrap:(i,s)=>{need(i).basic.scrap=s},ItemActionAdd:(a,i)=>{need(i);if(!actions.includes(i))actions.push(i)},ItemActionRemove:(a,i)=>{need(i);if(actions.includes(i))actions.splice(actions.indexOf(i),1)},HookScope:(h,ids)=>{scope[h]=ids},IsStruct:o=>!!o&&typeof o==='object'&&!Array.isArray(o),Floor:Math.floor,
 ItemGetSize:i=>size(i),TimerCreate:(t,f)=>{later.push(f);return 1},CoopNotice:s=>{notes.push(s)},FileDataRead:(k,d)=>k in save?save[k]:d,FileDataWrite:(k,v)=>{save[k]=structuredClone(v)},InventoryIsOpen:()=>screen,DrawRectangle:(...a)=>{drawn=a},DrawText:()=>{},fa_center:1,fa_middle:1,
 // like the game: a copy goes to the first free place of an 8 x 11 grid, or nothing happens
 CoopSettingRegister:(k,o)=>{assert(o.values.includes(o.default)&&o.values.length===o.labels.length);sets[k]=o.default},CoopGetSetting:k=>{assert(k in sets,k);return sets[k]},StructRemove:(o,k)=>{delete o[k]},InventoryRemove:l=>{const i=bag.indexOf(l);assert(i>=0);bag.splice(i,1);return true},
 StringCharAt:(s,n)=>s.charAt(n-1), InventoryGetItems:()=>[...bag],InventoryAdd:l=>{const p=fit(bag,l.item);if(!p)return false;bag.push({...structuredClone(l),...p});return true},
 ContainerOpen:(l,key,name,done)=>{win={l,key,done,items:structuredClone(l.mod_data&&l.mod_data[key]||[])};l.mod_data.__mods5_win='t';screen=true;return true}}
const sets={};const size=i=>/akm|svd|pkm/.test(i)?[5,2]:/backpack/.test(i)?[3,4]:/armor/.test(i)?[2,3]:[1,1],scope={},actions=[],later=[],notes=[],save={};let pack,bag=[],screen=false,win,drawn
const cells=l=>{const[w,h]=l.rotation===90?size(l.item).reverse():size(l.item),o=[];for(let y=0;y<h;y++)for(let x=0;x<w;x++)o.push((l.y/16+y)*8+l.x/16+x);return o}
const fit=(arr,i)=>{const used=new Set(arr.flatMap(cells));for(const rotation of[0,90]){const[w,h]=rotation?size(i).reverse():size(i);for(let y=0;y+h<=11;y++)for(let x=0;x+w<=8;x++){const p={x:x*16,y:y*16,rotation};if(cells({item:i,...p}).every(c=>!used.has(c)))return p}}}
const shut=items=>{const{l,key,done}=win;delete l.mod_data.__mods5_win;l.mod_data[key]=structuredClone(items);screen=false;done(true)}
for(const[f,k]of[['Damage','damage'],['Recoil','recoil'],['Precision','precisione'],['Ergonomics','ergo'],['ReloadTime','reload_time'],['RateOfFire','rate_of_fire']]){g['WeaponGet'+f]=getw(k);g['WeaponSet'+f]=setw(k)}
for(const k in g)if(typeof g[k]==='function'){const f=g[k];g[k]=(...a)=>{clock+=.005;return f(...a)}}
g.__now=()=>clock;g.__tick=t=>{slowest=Math.max(slowest,clock-t);assert(clock-t<1000,'loop ran longer than a second');return true}
vm.createContext(g)
let src=fs.readFileSync(path.join(DIR,'init.script'),'utf8').replace(/^\s*--.*$/gm,'').replace(/\bfunc\(/g,'function(').replace(/ and /g,' && ').replace(/ or /g,' || ')
 .replace(/while \( (.*) \) \{/g,'while ( __tick(__t) && ($1) ) {').replace(/function\(([^)]*)\) \{/g,'function($1) { const __t=__now();')
vm.runInContext('(function(){const __t=__now();'+src+'})()',g,{filename:'Tiers'})
console.log('longest single loop at load:',slowest.toFixed(0),'simulated ms, at 1 ms per new item')
const poolAtLoad={};for(const[i,v]of Object.entries(I))if(v.weapon)poolAtLoad[i]=Object.keys(I).filter(m=>I[m].weapon_mod&&(I[m].weapon_mod.weapon_all||I[m].weapon_mod.weapon_id.includes(i)))
const made=Object.keys(I).filter(i=>!(i in base)),mods=made.filter(i=>I[i].basic.category==='w_mod')
// Event functions must not use a "let" of the script itself: the game can't see those there. Checked on the text.
const raw=fs.readFileSync(path.join(DIR,'init.script'),'utf8'),lets=[...raw.matchAll(/^let (\w+)/gm)].map(m=>m[1]),inside=raw.split('\n').filter(l=>/^\s/.test(l)).join('\n')
for(const l of lets)assert(!new RegExp('\\b'+l+'\\b').test(inside),l+' used in a function')
// attachments: out of reach of the enemies' own guns until the first hideout or raid, then they fit what the normal one fits
assert(mods.every(i=>I[i].weapon_mod.weapon_id[0]==='bandage'));
I.akm.basic.name='AKM (renamed later)';I.vintar_bc.weapon.damage*=1.3;I.mod_ak74_stock_2.basic.name='Late name';ev.enter_hub();ready=true
assert.strictEqual(I.zso_t6_vintar_bc.weapon.damage,I.vintar_bc.weapon.damage);assert.strictEqual(I.zso_t3_mod_ak74_stock_2.basic.name,'T3 Late name')
const dir={acc:1,damage:1,ergo:1,recoil:-1,reload_speed:-1}
for(const i of mods){const t=+i[5],b=i.slice(7),m=I[i].weapon_mod,o=base[b].weapon_mod
 assert.deepStrictEqual([m.weapon_all,...m.weapon_id.filter(x=>x in base)],[o.weapon_all,...(o.weapon_all?[]:o.weapon_id)],i)
 assert.deepStrictEqual(m.position,o.position.length>1&&o.type==='foregrip'?['att_1']:o.position,i+' slot')
 for(const s in dir)assert(dir[s]*(m[s]-o[s])>=0,i+' '+s);if(o.type==='magazine')assert(m.magazine_size>=o.magazine_size*(1+t/10)-1e-9,i)
 for(const k in o.handguard)assert.deepStrictEqual(m.handguard[k],o.handguard[k].x===undefined?0:{x:o.handguard[k].x,y:o.handguard[k].y},i)
 if(o.type==='handguard')assert(Object.keys(m.handguard).length===Math.min(4,Object.keys(o.handguard).length+(t>4?2:t>2?1:0)),i)}
for(const i of made.filter(i=>I[i].basic.category==='backpack')){const t=+i[5],o=base[i.slice(7)].backpack,b=I[i].backpack;assert(b.weight>o.weight&&b.ergonomic>=o.ergonomic&&b.movement_speed>=o.movement_speed,i);assert(Math.abs(b.weight-o.weight*(1+t/10))<=.051,i);assert.strictEqual(b.sprite_game,o.sprite_game)}
// boss bodies: 1% for a legendary backpack, and never a second gun
assert.strictEqual(Object.keys(drops).length,9);for(const c in drops)for(const[k,w]of[['weapon',0],['backpack',1]]){const s=drops[c].filter(d=>I[d[0]].basic.category===k).reduce((a,d)=>a+d[1],0);assert(Math.abs(s-w)<.01,c+k+s)}
// legendary guns: rolled when the boss is made, 1% each, by the game's own steps (npc_setup, npc_setup_weapon)
{const npcs=load('npc.json'),got={},M=400000,seed=()=>Math.floor(Math.random()*4294967296)
 // what the game would let an enemy put on a gun: read once all scripts have run, before any raid
 assert(poolAtLoad.zso_t6_rpk.length>5);for(const n of g.zso_guns)assert.deepStrictEqual(poolAtLoad['zso_t6_'+n[0]],poolAtLoad[n[0]],n[0])
 for(const id of new Set(g.zso_boss_guns.map(r=>r[0]))){const own=npcs[id].arma,names=g.zso_boss_guns.filter(r=>r[0]===id).map(r=>r[1]);let n=0;const by={}
  for(let k=0;k<M;k++){const v={weapon:own,armor:'no_item',backpack:'no_item',ammo:''},r=fl.npc_loadout(v,{npc_id:id,weapon_seed:seed()})||v
   if(r.weapon!==own){n++;by[r.weapon]=(by[r.weapon]||0)+1;assert(names.includes(r.weapon));const cal=I[r.weapon].weapon.caliber
    assert.strictEqual(r.ammo,r.weapon==='zso_t6_barret_m82'?'ammo_50bmg_standard':'');if(r.ammo)assert.strictEqual(ammo[r.ammo].ammo.caliber,cal)}else assert.strictEqual(v.ammo,'')}
  got[id]=(100*n/M).toFixed(2);assert(Math.abs(100*n/M-1)<.1,id+n);for(const w of names)assert(Math.abs(by[w]/n-1/names.length)<.06,w)}
 console.log('bosses with their legendary gun %',JSON.stringify(got))
 // nobody else gets one, and the luck number still counts
 for(const id of['bandit_novice','horizon_contractor','zso_warden'])for(const s of[0,1,500])assert.strictEqual(fl.npc_loadout({weapon:'akm'},{npc_id:id,weapon_seed:s}),undefined)
 g.zso_legend_luck=100;assert.strictEqual(fl.npc_loadout({weapon:'rpk'},{npc_id:'killa',weapon_seed:99999}).weapon,'zso_t6_rpk');g.zso_legend_luck=0;assert.strictEqual(fl.npc_loadout({weapon:'rpk'},{npc_id:'killa',weapon_seed:0}),undefined);g.zso_legend_luck=1
 // the bullets of a boss hit 60% harder with it. Normal guns, other enemies and players with the same gun don't.
 const hit=(npc_id,weapon_used)=>fl.player_damage(20,{},{npc_id,weapon_used},'human_gunfire');assert.strictEqual(hit('killa','zso_t6_rpk'),32);assert.strictEqual(hit('killa','rpk'),undefined);assert.strictEqual(hit('dummy','zso_t6_rpk'),undefined)}
// what is in a container
const gun=i=>{const m={};for(const k of['stock','grip','barrel','handguard','magazine','brake','scope','att_1'])m[k]='no_item';Object.assign(m,base[i].weapon.mods||base[i].weapon.default_mods||{});return m}
const mk=(i,s=false)=>{const l={item:i,quantity:1,seen:s};if(need(i).basic.category==='weapon')l.mods={...gun(i.replace('zso_t6_','')),magazine:'mod_ak74_magazine_60',stock:'mod_ak74_stock_2'};return l}
const val=(l,s,v)=>l.stats&&l.stats[s]?Math.max(0,v*l.stats[s][0]+l.stats[s][1]):v
const roll=(i,n)=>{const r={};let star=0,part=0;for(let k=0;k<n;k++){const l=mk(i);ev.loot_generated({},'bandit',[l]);const t=l.mod_data&&l.mod_data.zso_tier||0;r[t]=(r[t]||0)+1
  if(l.mods&&Object.values(l.mods).some(x=>/^zso_t/.test(x))){part++;assert.strictEqual(l.badge,t?'zso_badge_'+t:'zso_badge_star');star+=!t}
  if(t){assert.strictEqual(l.badge,'zso_badge_'+t);assert.strictEqual(l.search_tier,Math.min(4,t));if(/backpack|mod_/.test(i))assert.strictEqual(l.item,'zso_t'+t+'_'+i);else assert.strictEqual(l.item,i)}}
 return[r,part,star]}
const N=400000,want={akm:[3,1.3,.5,.15,.05],armor_arman:[3,1.3,.5,.15,.05],mod_ak74_stock_2:[3,1.3,.5,.15,.05],backpack1:[6,2.6,1,.3,.1]}
for(const i in want){const[r,part,star]=roll(i,N),got=want[i].map((_,t)=>100*(r[t+1]||0)/N);console.log(i.padEnd(18),'T1-T5 %',got.map(x=>x.toFixed(2)).join(' '),i==='akm'?`| with upgraded parts ${(100*part/N).toFixed(2)}%, asterisk ${(100*star/N).toFixed(2)}%`:'')
 want[i].forEach((w,t)=>assert(Math.abs(got[t]-w)<5*Math.sqrt(w*100/N)+.01,i+' T'+(t+1)+' '+got[t]))}
// every gun and armor gets better, never worse, in every tier
for(const i in base)for(let t=1;t<=6;t++){const c=base[i].basic.category;if(c==='weapon'&&base[i].weapon&&i!=='no_weapon'){const l=mk(i),w=base[i].weapon;g.zso_upgrade_gun(l,t);assert(val(l,'damage',w.damage)>w.damage);assert(val(l,'recoil',w.recoil)<=w.recoil);for(const a of[0,50,100])assert(val(l,'accuracy',a)>=a&&val(l,'accuracy',a)<=100+1e-9);assert(val(l,'reload_time',60)<60)}
 if(c==='armor'){const l=mk(i),a=base[i].armor;g.zso_upgrade_armor(l,t);assert(l.badge,i);const k=val(l,'class',a.class);assert(k>=a.class&&k<=8.001,i+k);for(const[s,v]of[['melee',a.pierce],['anomaly',a.anomaly],['radiation',a.radiation]])assert(val(l,s,v)>=v,i+s)
  worn=l;for(const[cause,v]of[['mutant_melee',a.pierce],['anomaly',a.anomaly/100]]){const d=fl.player_damage(10*(1-v),{},-4,cause),now=d===undefined?10*(1-v):d;assert(now<=10*(1-v)+1e-9&&now>=0,i+cause);assert(Math.abs(now-10*(1-Math.max(v,Math.min(.95,v*(1+t/10)))))<1e-9)}}}
assert.strictEqual(fl.player_damage(10,{},-4,'human_gunfire'),undefined);worn=undefined;assert.strictEqual(fl.player_damage(10,{},-4,'anomaly'),undefined);worn={item:'armor_arman'};assert.strictEqual(fl.player_damage(10,{},-4,'anomaly'),undefined)
// always the best roll: quest containers, visible items, empty slots and items that already have a tier stay as they are
{const hit=c=>{let n=0;for(let k=0;k<3000;k++){const l=mk('akm');ev.loot_generated({},c,[l]);if(l.mod_data&&l.mod_data.zso_tier)n++}return n/30},v=hit('zso_vault_guns'),b=hit('bandit');assert(v>48&&v<61&&b<9,'vault odds '+v+' '+b)}
rnd=()=>0;const still=(chest,l)=>{const w=JSON.stringify(l);ev.loot_generated({},chest,[l]);assert.strictEqual(JSON.stringify(l),w,chest)}
still('quest_box',mk('akm'));still('prologue_equipment',mk('akm'));still('bandit',mk('backpack1',true));still('bandit',{item:'no_item',quantity:0,seen:false});still('bandit',mk('bandage'));{const two=[mk('backpack1',true),mk('backpack1',true)];ev.loot_generated({},'weapon_box_mod',two);assert.deepStrictEqual(two.map(x=>x.item),['backpack1','zso_t1_backpack1'])}
let l=mk('backpack1');ev.loot_generated({},'bandit',[l]);still('bandit',l)
for(const i of Object.keys(base))if(i!=='bandage')ev.loot_generated({},'bandit',[i==='no_weapon'?mk('akm'):mk(i)])
// legendaries keep their name, glow, and show it in the tooltip; the asterisk goes with the last good part
for(const[c,i]of[...Object.keys(drops).flatMap(c=>drops[c].map(d=>[c,d[0]])),...g.zso_boss_guns]){l=mk(i);ev.loot_generated({},c,[l]);assert.strictEqual(l.item,i);assert.strictEqual(l.badge,'zso_badge_6');if(l.mods)assert(l.colour&&fl.item_tooltip_lines([],l)[0].startsWith('LEGENDARY'))}
rnd=(q=>()=>q.length>1?q.shift():q[0])([.99,0,0,0]);l=mk('akm');ev.loot_generated({},'bandit',[l]);assert.strictEqual(l.badge,'zso_badge_star');assert.strictEqual(fl.item_tooltip_lines([],l).length,1);assert(fl.item_tooltip_lines([],l)[0].startsWith('* T1 '));for(const k in l.mods)l.mods[k]='no_item';assert.strictEqual(fl.item_tooltip_lines([],l).length,0);assert.strictEqual(l.badge,undefined)
// ---- pockets ----
const P=(item,x,y,rotation=0,quantity=1)=>({item,quantity,durability:100,x:x*16,y:y*16,rotation}),count=(...a)=>a.flat().reduce((n,l)=>n+l.quantity,0)
const sound=(items,rows)=>{const c=items.flatMap(cells);assert.strictEqual(new Set(c).size,c.length,'overlap');assert(c.every(x=>x>=0&&x<rows*8),'outside the pockets')}
const packs=Object.keys(I).filter(i=>/^zso_t\d_backpack/.test(i));assert.strictEqual(packs.length,136);assert.deepStrictEqual([...actions].sort(),packs.sort());assert(packs.every(i=>I[i].basic.scrap==='none'&&scope.loot_weight.includes(i)))
const act=l=>ev.item_action(l,'Open pockets'),kg=l=>{const w=fl.loot_weight(I[l.item].basic.weight,l);return w===undefined?I[l.item].basic.weight:w}
for(let t=1;t<7;t++){pack={item:`zso_t${t}_backpack1`,quantity:1};win=0;act(pack);assert(win);ev.draw_gui();assert.strictEqual(drawn[1],224+64*t);shut([])}
// only the worn one opens, and other entries in the menu are left alone
win=0;act({item:'zso_t1_backpack1',quantity:1});assert(!win);ev.item_action(pack,'ui.ux_drop');assert(!win);{const w=pack;pack=undefined;act(w);assert(!win)}
// what fits stays put, what lies below the rows moves up, and the rest goes to the bag
pack={item:'zso_t2_backpack1',quantity:1};bag=[];act(pack);shut([P('bandage',0,0),P('akm',0,5),P('svd',2,9),P('bandage',7,10,0,3)])
let held=pack.mod_data.zso_pockets;sound(held,2);assert.deepStrictEqual(held.map(l=>l.item),['bandage','akm','bandage']);assert.deepStrictEqual(bag.map(l=>l.item),['svd']);assert.strictEqual(count(held,bag),6)
assert(Math.abs(kg(pack)-(I[pack.item].basic.weight+4*I.bandage.basic.weight+I.akm.basic.weight))<1e-9);act(pack);assert.strictEqual(kg(pack),I[pack.item].basic.weight);shut(held)
// a backpack can't go in a pocket; with a full bag nothing is lost
act(pack);shut([P('backpack1',0,0)]);assert.strictEqual(pack.mod_data.zso_pockets.length,0);bag=[...Array(88).keys()].map(n=>P('bandage',n%8,n>>3));act(pack);shut([P('akm',0,0),P('svd',0,4)]);assert.strictEqual(pack.mod_data.zso_pockets.length,2);assert(/Make some room/.test(notes.at(-1)))
// taken off or swapped while the pockets are open: the items stay with their own backpack
{const a={item:'zso_t4_backpack2',quantity:1},b={item:'zso_t3_backpack1',quantity:1};pack=a;bag=[];act(a);bag=[a];pack=b;a.x=a.y=a.rotation=0;shut([P('akm',0,0)]);assert.strictEqual(a.mod_data.zso_pockets.length,1);assert(!b.mod_data);assert(fl.item_tooltip_lines([],a)[0].startsWith('POCKETS: 32 extra slots, 1 items'))
 // sold: the items come back once, also with a full bag; kept: nothing is doubled
 screen=true;ev.inventory_item_hover(a,'player inventory');ev.trade_completed();assert.strictEqual(count(bag),1);bag=[];ev.trade_completed();assert.deepStrictEqual(bag.map(l=>l.item),['akm']);ev.trade_completed();assert.strictEqual(bag.length,1)
 ev.inventory_item_hover(a,'player inventory');bag=[...Array(88).keys()].map(n=>P('bandage',n%8,n>>3));ev.trade_completed();assert.strictEqual(save.zso_owed.length,1);bag=[];ev.enter_hub();later.pop()();assert.deepStrictEqual(bag.map(l=>l.item),['akm']);assert.strictEqual(save.zso_owed.length,0);ev.enter_hub();later.pop()();assert.strictEqual(bag.length,1)
 // put in the stash: closing the inventory forgets it, so a later trade gives nothing
 ev.inventory_item_hover(a,'stash');screen=false;ev.draw_gui();screen=true;ev.trade_completed();assert.strictEqual(bag.length,1);screen=false}
// random pockets: every item is in the pockets or in the bag, never both, never gone
for(let k=0;k<400;k++){const t=1+k%6;pack={item:`zso_t${t}_backpack1`,quantity:1};bag=[];const items=[];for(let n=0;n<40;n++){const i=['akm','armor_arman','bandage','backpack2'][Math.floor(Math.random()*4)],p=fit(items,i);if(p)items.push({item:i,quantity:1,...p})}
 act(pack);shut(items);const now=pack.mod_data.zso_pockets,all=[...now,...bag].map(l=>l.item).sort();assert.deepStrictEqual(all,items.map(l=>l.item).sort());if(!/full/.test(notes.at(-1)))sound(now,t);notes.push('')}
// ---- bigger bag ----
{const place=(l,placement='player inventory')=>({...l,placement,x:l.x+.5,y:l.y+.5}),frames=(n,rows)=>{for(let i=0;i<n;i++){if(rows!==undefined)pack.zso_rows=rows;ev.draw_gui()}},reopen=()=>{screen=false;ev.draw_gui();screen=true},tip=()=>fl.item_tooltip_lines([],pack).join('|')
 pack={item:'zso_t3_backpack1',quantity:1};bag=[place(P('akm',0,12)),place(P('bandage',0,10)),place(P('bandage',7,13,0,2)),place(P('vodka',0,12),'quick slot 1')]
 // with the screen files the rows are real, and the mod leaves the bag alone
 reopen();frames(60,3);assert(/^.*BAG: 24 extra slots/.test(tip()));assert(!('zso_rows' in pack));assert.deepStrictEqual(bag.map(l=>l.y),[192.5,160.5,208.5,192.5]);const offered=()=>{ev.inventory_item_hover(pack,'backpack slot');return actions.includes(pack.item)};assert(!offered(),'no pockets next to the bigger bag')
 // items still in old pockets can be taken out
 pack.mod_data={zso_pockets:[P('bandage',0,0)]};assert(offered());act(pack);shut([]);screen=true;frames(2,3);assert(!offered())
 // without them, also when an old sign is left in the save, everything below row 11 moves up once and nothing else does
 reopen();pack.zso_rows=3;frames(60);assert(/POCKETS/.test(tip()));assert(offered());assert.strictEqual(count(bag),5);assert.strictEqual(bag.length,4);assert(bag.filter(l=>l.placement!=='quick slot 1').every(l=>l.y<176));assert(bag.some(l=>l.y===160.5));assert(/Moved up.*: 2$/.test(notes.at(-1)))
 // no room: stays, says so, and is tried again
 bag=[...Array(88).keys()].map(n=>P('bandage',n%8,n>>3)).concat(place(P('akm',0,12)));reopen();frames(60);assert.strictEqual(bag.length,89);assert(/Hidden.*: 1\./.test(notes.at(-1)));bag.splice(0,16);reopen();frames(60);assert.strictEqual(bag.length,73);assert(bag.at(-1).item==='akm'&&bag.at(-1).y<176);screen=false;bag=[]}
// how much tiered gear turns up follows the setting
{const share=()=>{let n=0;rnd=Math.random;for(let i=0;i<20000;i++){const l=mk('armor_arman');ev.loot_generated({},'bandit',[l]);if(LootTier(l))n++}return n/20000},LootTier=l=>g.LootGetData(l,'zso_tier',0)>0
 const a=share();sets.drops=2;const b=share();sets.drops=.5;const c=share();sets.drops=1;console.log('tiered armor',[a,b,c].map(x=>(100*x).toFixed(1)+'%').join(', '),'at normal, x2, half');assert(Math.abs(b/a-2)<.3&&Math.abs(c/a-.5)<.1)}
console.log('new items:',made.length,'| containers whose items are visible at once:',Object.keys(C).filter(c=>C[c].always_seen).join(', ')||'none')
for(const k of['zso_badge_5','zso_badge_star']){const[w,,p]=sprites[k];for(let y=0;y<7;y++)console.log(p.slice(y*w,y*w+w).map(v=>v===4294967295?'#':v?'.':' ').join(''))}
console.log('ALL TIER TESTS PASSED')
