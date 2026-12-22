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
const md=l=>l.mod_data=l.mod_data||{}
const STATS={weapon:['damage','accuracy','recoil','ergonomics','reload_time'],armor:['class','fragility','melee','radiation','anomaly']}
const g={ModApiGetVersion:()=>5,ShowMessage:s=>assert.fail(s),ShowDebugMessage:()=>{},String:v=>Number.isFinite(v)&&!Number.isInteger(v)?v.toFixed(2):String(v),Round:Math.round,Ceil:Math.ceil,ArrayLength:a=>a.length,ArrayPush:(a,v)=>{a.push(v)},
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
 LootSetData:(l,k,v)=>{if(v===undefined)delete md(l)[k];else md(l)[k]=v},LootGetData:(l,k,d)=>l.mod_data&&k in l.mod_data?l.mod_data[k]:d,
 LootSetStat:(l,s,m,a)=>{num(m);num(a);assert(STATS[need(l.item).basic.category].includes(s));(l.stats=l.stats||{})[s]=[m,a]},
 LootSetBadge:(l,c,k,col,sc)=>{assert(['tl','tr','bl','br'].includes(c));if(k===undefined){delete l.badge;return}assert(sprites[k],k);assert(/^#[0-9A-F]{6}$/.test(col));l.badge=k},LootSetColour:(l,c)=>{l.colour=c},EquipmentGet:s=>{assert.strictEqual(s,'armor');return worn}}
for(const[f,k]of[['Damage','damage'],['Recoil','recoil'],['Precision','precisione'],['Ergonomics','ergo'],['ReloadTime','reload_time'],['RateOfFire','rate_of_fire']]){g['WeaponGet'+f]=getw(k);g['WeaponSet'+f]=setw(k)}
for(const k in g)if(typeof g[k]==='function'){const f=g[k];g[k]=(...a)=>{clock+=.005;return f(...a)}}
g.__now=()=>clock;g.__tick=t=>{slowest=Math.max(slowest,clock-t);assert(clock-t<1000,'loop ran longer than a second');return true}
vm.createContext(g)
let src=fs.readFileSync(path.join(DIR,'init.script'),'utf8').replace(/^\s*--.*$/gm,'').replace(/\bfunc\(/g,'function(').replace(/ and /g,' && ').replace(/ or /g,' || ')
 .replace(/while \( (.*) \) \{/g,'while ( __tick(__t) && ($1) ) {').replace(/function\(([^)]*)\) \{/g,'function($1) { const __t=__now();')
vm.runInContext('(function(){const __t=__now();'+src+'})()',g,{filename:'Tiers'})
console.log('longest single loop at load:',slowest.toFixed(0),'simulated ms, at 1 ms per new item')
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
// boss drops: 1% for a weapon, 1% for a backpack
assert.strictEqual(Object.keys(drops).length,9);for(const c in drops)for(const k of['weapon','backpack']){const s=drops[c].filter(d=>I[d[0]].basic.category===k).reduce((a,d)=>a+d[1],0);assert(Math.abs(s-1)<.01,c+k+s)}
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
rnd=()=>0;const still=(chest,l)=>{const w=JSON.stringify(l);ev.loot_generated({},chest,[l]);assert.strictEqual(JSON.stringify(l),w,chest)}
still('quest_box',mk('akm'));still('prologue_equipment',mk('akm'));still('bandit',mk('backpack1',true));still('bandit',{item:'no_item',quantity:0,seen:false});still('bandit',mk('bandage'));{const two=[mk('backpack1',true),mk('backpack1',true)];ev.loot_generated({},'weapon_box_mod',two);assert.deepStrictEqual(two.map(x=>x.item),['backpack1','zso_t1_backpack1'])}
let l=mk('backpack1');ev.loot_generated({},'bandit',[l]);still('bandit',l)
for(const i of Object.keys(base))if(i!=='bandage')ev.loot_generated({},'bandit',[i==='no_weapon'?mk('akm'):mk(i)])
// legendaries keep their name, glow, and show it in the tooltip; the asterisk goes with the last good part
for(const c in drops)for(const[i]of drops[c]){l=mk(i);ev.loot_generated({},c,[l]);assert.strictEqual(l.item,i);assert.strictEqual(l.badge,'zso_badge_6');if(l.mods)assert(l.colour&&fl.item_tooltip_lines([],l)[0].startsWith('LEGENDARY'))}
rnd=(q=>()=>q.length>1?q.shift():q[0])([.99,0,0,0]);l=mk('akm');ev.loot_generated({},'bandit',[l]);assert.strictEqual(l.badge,'zso_badge_star');assert.strictEqual(fl.item_tooltip_lines([],l).length,1);assert(fl.item_tooltip_lines([],l)[0].startsWith('* T1 '));for(const k in l.mods)l.mods[k]='no_item';assert.strictEqual(fl.item_tooltip_lines([],l).length,0);assert.strictEqual(l.badge,undefined)
console.log('new items:',made.length,'| containers whose items are visible at once:',Object.keys(C).filter(c=>C[c].always_seen).join(', ')||'none')
for(const k of['zso_badge_5','zso_badge_star']){const[w,,p]=sprites[k];for(let y=0;y<7;y++)console.log(p.slice(y*w,y*w+w).map(v=>v===4294967295?'#':v?'.':' ').join(''))}
console.log('ALL TIER TESTS PASSED')
