// Runs the Weapon Looks script against a stand-in for the game, filled with its real data.
// usage: node test_looks.js <reference folder>
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert')
const REF=process.argv[2],MOD=path.join(__dirname,'..','Mods','ZS Overhaul - Weapon Looks')
const load=f=>JSON.parse(fs.readFileSync(path.join(REF,'gamedata',f),'utf8').replace(/^\uFEFF/,'').replace(/^\s*\/\/.*$/gm,'').replace(/,(\s*[}\]])/g,'$1')).data
const W=Object.fromEntries(Object.entries(load('weapon.json')).filter(([k,v])=>v.weapon&&!k.startsWith('no_'))),P=load('w_mod.json')
const size=f=>{const b=fs.readFileSync(f);assert(b.toString('latin1',1,4)==='PNG',f);return[b.readUInt32BE(16),b.readUInt32BE(20)]}
const old=Object.fromEntries(fs.readFileSync(path.join(REF,'sprites.csv'),'utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split(',')).map(c=>[c[0],c.slice(1).map(Number)]))
// The game's script reader (Katspeak) refuses a line over 4095 characters or a file over 1048575 lines. Checked for every module.
for(const d of fs.readdirSync(path.join(MOD,'..'))){
 const f=path.join(MOD,'..',d,'init.script');if(!fs.existsSync(f))continue
 const l=fs.readFileSync(f,'utf8').split(/\r?\n/);assert(l.length<2**20,d+' has too many lines')
 l.forEach((t,n)=>assert(Buffer.byteLength(t)<4000,`${d} line ${n+1} is ${t.length} characters, the game stops at 4095`))
}
const tiers=['1','2','3','4','5'].flatMap(t=>['mod_ak74_barrel_1','mod_ar15_silencer_1'].map(i=>`zso_t${t}_${i}`)).concat('zso_t6_akm')
const run=extra=>{
 const items=new Set([...Object.keys(W),...Object.keys(P),...extra]),sp={},inv={},game={},name={},desc={},used=new Set()
 const need=i=>assert(items.has(i),'missing item '+i),pic=n=>{assert(sp[n],'picture not loaded '+n);return sp[n]}
 let steps=0
 const g={ModApiGetVersion:()=>5,ShowMessage:s=>assert.fail(s),ShowDebugMessage:s=>console.log(s),String,ArrayLength:a=>a.length,ItemExists:i=>items.has(i),
  SpriteLoad:(n,f,k,back,x,y)=>{assert(!sp[n],'loaded twice '+n);assert(k===1&&back===false);used.add(path.basename(f));sp[n]={s:size(path.join(MOD,f)),o:[x,y]}},
  ItemSetSpriteInventory:(i,n)=>{need(i);inv[i]=pic(n)},ItemSetSpriteIngame:(i,n)=>{need(i);game[i]=pic(n)},ItemSetName:(i,n)=>{need(i);assert(typeof n==='string'&&n);name[i]=n},ItemSetDescription:(i,t)=>{need(i);desc[i]=t},__step:()=>assert(++steps<1e4)||true}
 const src=fs.readFileSync(path.join(MOD,'init.script'),'utf8').replace(/^--.*$/gm,'').replace(/\bfunc\(/g,'function(').replace(/while \( (.*) \) \{/g,'while (__step() && ($1)) {')
 vm.runInNewContext('(function(){'+src+'\n})()',g)
 return{inv,game,name,desc,used}
}
const plain=run([]),r=run([...tiers,'zso_bp_svd'])
for(const[k,v]of[...Object.entries(W),...Object.entries(P)]){
 const b=v.basic,i=old[b.sprite_inv],o=old[b.sprite_ingame]
 assert(plain.inv[k]&&plain.game[k]&&plain.name[k],'not covered '+k)
 assert.deepStrictEqual(plain.inv[k].s,i.slice(0,2),'bag size changed '+k);assert.deepStrictEqual(plain.inv[k].o,[0,0])
 if(W[k]){assert.deepStrictEqual(plain.game[k].o,o.slice(3),'hand position '+k);assert.deepStrictEqual(plain.game[k].s,o.slice(0,2),k)}
 else if(['barrel','brake','silencer'].includes(v.weapon_mod.type))assert.strictEqual(plain.game[k].s[0]-plain.game[k].o[0],o[0]-o[3],'muzzle moved '+k)
}
for(const k of tiers){const b=k.slice(7);assert.strictEqual(r.inv[k].s.join(),r.inv[b].s.join());assert.strictEqual(r.game[k].o.join(),r.game[b].o.join());assert(!r.name[k],'renamed a tier item')}
assert.strictEqual(r.name.zso_bp_svd,'Blueprint: '+r.name.svd);assert(r.desc.zso_bp_svd.includes('craft the '+r.name.svd+' at'))
const fake=/\b(EC|ECM|N4o1|TR-15|OUG|NB5|Skop|Fanaz|Grusa|Boulder|FRD|MKM|Macpul|KTR|Thukov|TVS|UDK|Carret|Nozin|Vlok|BBsH|VRIZZ)\b/
for(const[k,n]of Object.entries(r.name))assert(!fake.test(n),k+' '+n)
assert.strictEqual(new Set(Object.values(plain.name)).size,Object.keys(plain.name).length,'two items share a name')
const files=fs.readdirSync(path.join(MOD,'sprites'));assert.deepStrictEqual(files.filter(f=>!r.used.has(f)),[],'unused pictures')
console.log('ok:',Object.keys(W).length,'guns,',Object.keys(P).length,'attachments,',files.length,'pictures')
