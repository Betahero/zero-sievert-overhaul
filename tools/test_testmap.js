// Runs the Test Map module against a stand-in for the game's map maker: the steps it uses, on real grids.
// usage: node test_testmap.js [file with the names a mod may use]
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert')
const DIR=path.join(__dirname,'..','Mods','ZS Overhaul - Test Map'),raw=fs.readFileSync(path.join(DIR,'init.script'),'utf8')
assert(raw.split('\n').every(l=>l.length<4095));const src=raw.replace(/--.*$/gm,''),code=src.replace(/"[^"]*"/g,'')
// the game's script language knows none of these; a bad script switches every mod off at the next start
assert(!/&&|\|\||\+\+|\?|\/\/|\bnot\b|!(?!=)/.test(code))
if(process.argv[2]){const ok=new Set(fs.readFileSync(process.argv[2],'utf8').split(/\s+/));for(const[,f]of code.matchAll(/\b([A-Z]\w+)\b/g))assert(ok.has(f),'the game has no '+f)}
const js=src.replace(/\bfunc\(/g,'function(').replace(/ and /g,' && ').replace(/ or /g,' || ')
// writing to one place of a list only changes a copy in the game, so here it is an error
const list=a=>new Proxy(a,{set(t,k,v){assert(t.building,'wrote into a list');t[k]=v;return true}})
const grid=(w,h,v)=>({w,h,c:new Array(w*h).fill(v),get(x,y){return this.c[y*w+x]},set(x,y,v){if(x>=0&&y>=0&&x<w&&y<h)this.c[y*w+x]=v},box(a,b,c,d,v){for(let y=b;y<=d;y++)for(let x=a;x<=c;x++)this.set(x,y,v)}})

function game({go=true,area=1,host=true}={}){
 const P={ev:{},ob:{},exits:[],notes:[],rails:{},seen:[],go:go?1:0}
 const M={id:7,state:0,area,grid_train_w:50,grid_train_h:50,train_start_x:0,train_start_y:0,train_stop_x:0,train_stop_y:0,
  grid_map:grid(150,150,-7),grid_map_generated:grid(150,150,-7),grid_zone:grid(150,150,0),grid_tile:grid(300,300,-7),grid_building:grid(300,300,0),grid_train:grid(50,50,-7)}
 for(const k of['area_different_building','area_obj_total_amount','area_extraction_amount','area_tileset_floor_box'])M[k]=list([9,9,9,9,8,7,9,9,9,9,9,9])
 const first={...M},hud={map_nome:list(['a','b','c'])};P.M=M;P.hud=hud
 const g={ModApiGetVersion:()=>5,ShowMessage:s=>{throw Error(s)},ShowDebugMessage:()=>{},LanguageAddStrings:(l,f)=>assert(fs.readFileSync(path.join(DIR,f),'utf8').includes('map.area.zso_test')),
  CoopSettingRegister:(k,o)=>assert(k==='go'&&o.default===0&&o.values.length===o.labels.length),CoopGetSetting:()=>P.go,CoopSettingSet:(k,v)=>{assert(host);P.go=v},CoopIsAuthority:()=>host,CoopNotice:s=>P.notes.push(s),
  ArrayLength:a=>a.length,ArrayPush:(a,v)=>{a.push(v)},ObjectGetName:n=>n===321?'obj_extraction_point':'obj_'+n,
  GetInstanceOfObject:o=>o==='obj_map_generator'?7:o==='obj_controller'?8:-1,ObjectGetAllInstances:r=>{assert(r!==-1);return r===7?[M]:[hud]},
  InstanceCreate:(x,y,o)=>{assert.strictEqual(o,321);P.exits.push([x,y])},TileSet:(l,x,y,t)=>{assert.strictEqual(l,'railroad_layer');P.rails[(y/96|0)+','+(x/96|0)]=t},
  ObjectAddScript:(o,e,f)=>{assert(!P.ob[o+e]);P.ob[o+e]=f},EventAssignFunction:(e,f)=>{assert(!P.ev[e]);P.ev[e]=f}}
 vm.createContext(g);vm.runInContext('(function(){'+js+'})()',g,{filename:'Test Map'})
 const real=[1,2,3,4,6,8,9,10,11],hook=()=>P.ob['obj_playerstep_normal_event'](1)
 P.ev.player_spawn(1)
 for(let f=1;f<200&&M.state<21;f++){
  if(f%3===0){const s=M.state,a=M.area;P.seen.push([s,a])
   if(s===1){M.grid_map.c.fill(-7);if(a===4)M.grid_map.c.fill(-1);if(a===1)M.grid_map.box(45,45,105,105,-1);assert(a===4||!M.zso_small)}
   if(s===2&&a===1){M.train_start_y=35;M.grid_train.box(0,35,49,35,true)}
   if(s===4)for(let y=0;y<M.grid_train_h;y++)for(let x=0;x<M.grid_train_w;x++){const v=M.grid_train.get(x,y);if(v!==-7){M.grid_map.box(x*3,y*3,x*3+2,y*3+2,-1);M.grid_building.box(x*6,y*6,x*6+5,y*6+5,1)}}
   if(s===5){if(a===9)M.train_stop_x=5;else M.train_stop_x=25;M.train_stop_y=M.train_start_y;const X=M.train_stop_x*6,Y=M.train_stop_y*6;for(let y=Y-20;y<=Y+20;y++)for(let x=X-20;x<=X+20;x++)if(Math.hypot(x-X,y-Y)<=20)M.grid_building.set(x,y,2)}
   if(s===6)for(let y=0;y<150;y++)for(let x=0;x<150;x++)if(M.grid_map.get(x,y)===-1)M.grid_tile.box(x*2,y*2,x*2+1,y*2+1,-1)
   M.state++}
  // the weather looks the map number up in every frame, and the game stops on a number that is not a map
  assert(real.includes(M.area));hook();assert(real.includes(M.area))}
 P.ev.enter_raid();P.ev.exit_train(1)
 for(const k in first)if(k.startsWith('grid_'))assert.strictEqual(M[k],first[k],k+' was not put back') // each sheet is thrown away once, at the end
 assert.strictEqual(M.area,area);return P}

let P=game();const M=P.M,open=(x,y)=>M.grid_tile.get(x/16|0,y/16|0)===-1
let cells=[];for(let y=0;y<50;y++)for(let x=0;x<50;x++)if(open(x*96+8,y*96+8))cells.push([x,y])
assert.deepStrictEqual(cells.map(c=>c.join()),['18,14','19,14','17,15','18,15','19,15','16,16','17,16','18,16','19,16','15,17','16,17','17,17','18,17','19,17',...[14,15,16,17,18,19].map(x=>x+',18'),...[14,15,16,17,18,19].map(x=>x+',19')])
assert(P.exits.length===2)
const off=[M.train_stop_x*96+39,M.train_stop_y*96+119] // where the train lets you out, measured in the game
assert(open(...off));for(const[x,y]of P.exits){const d=Math.hypot(x-off[0],y-off[1]);assert(open(x,y)&&d>120&&d<260,d)}
assert(M.train_stop_y===16&&M.train_start_x>M.train_stop_x&&P.rails['16,18']===1)
const at=s=>P.seen.filter(q=>q[0]===s).map(q=>q[1]);assert.deepStrictEqual([at(1),at(2),at(7),at(14),at(17)],[[4],[],[],[],[10]]);assert.deepStrictEqual([at(11),at(13),at(18),at(19)],[[1],[1],[1],[1]])
assert(M.zso_small===true&&P.hud.map_nome[1]==='map.area.zso_test'&&P.notes.length===1&&P.go===0)
assert(M.area_extraction_amount[1]===0&&M.area_different_building[1]===0&&M.area_obj_total_amount[1]===0)
// a normal trip, to the Forest or elsewhere, is left alone
for(const o of[{go:false},{area:3},{area:4,go:false}]){P=game(o);assert(P.M.zso_small===undefined&&!P.exits.length&&!P.notes.length&&!Object.keys(P.rails).length&&P.hud.map_nome[1]==='b'&&P.go===0);assert.deepStrictEqual(P.seen.map(q=>q[0]),[...Array(21).keys()])}
// a guest makes the same map, and leaves the setting to the host
P=game({host:false});assert(P.exits.length===2&&P.go===1)
// the button only starts a real trip and only knows a setting that exists
const ui=fs.readFileSync(path.join(__dirname,'..','Screen files','files','zso_testmap.ui'),'utf8')
assert(ui.includes('"zsoverhaul.testmap:go"')&&/id\s*=\s*"?zsoverhaul\.testmap"?/.test(fs.readFileSync(path.join(DIR,'meta.ini'),'utf8'))&&/^build /m.test(ui))
console.log('ok: the clearing, two exits, the railway, other maps untouched, host and guest')
