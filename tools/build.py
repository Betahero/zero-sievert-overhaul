"""Writes the five overhaul modules. Change numbers here, then run:
   python3 build.py <game gamedata folder> <docs function-name list or ->
It writes ../Mods/, checks every ID and AI setting against the game's own data,
and prints a before/after summary."""
import colorsys, json, os, re, sys, struct, zlib
GD = sys.argv[1]
NAMES = sys.argv[2] if len(sys.argv) > 2 else '-'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Mods')
VER = 'v0.7.2'

def load(f):
    s = open(os.path.join(GD, f), encoding='utf-8-sig').read()
    s = re.sub(r'^\s*//.*$', '', s, flags=re.M)
    return json.loads(re.sub(r',(\s*[}\]])', r'\1', s))['data']

# ---------------- numbers to tune ----------------
# caliber: damage x, recoil x, precision +
CALIBERS = {
 'a9x18':    (1.15, 0.85, 0), 'a762x25': (1.15, 0.95, 0), 'a9x19':  (1.20, 0.90, 0),
 'a45':      (1.35, 1.00, 0), 'a57x28':  (1.15, 0.85, 4), 'a545x39':(1.20, 0.85, 2),
 'a556x45':  (1.25, 0.95, 4), 'a762x39': (1.35, 1.10, 0), 'a9x39':  (1.20, 0.95, 0),
 'a127x55':  (1.30, 1.15, 0), 'a762x51': (1.35, 1.10, 2), 'a762x54r':(1.35, 1.10, 0),
 'a50bmg':   (1.25, 1.10, 0), 'a12x70':  (1.20, 1.05, 0),
}
# npc: hp, melee (None = leave)
MUTANTS = {'ghoul':(32,20),'ghoul_2':(52,30),'blink':(50,45),'wolf_brown':(42,25),'boar':(90,40),
 'boar_zombie':(160,26),'big':(500,40),'spider':(48,14),'rat_v2':(68,20),'nw_bear':(690,55)}
BOSSES = {'arman':155,'bandit_boss':155,'bandit_boss_city':260,'boss_condo':235,'bandit_boss_outpost':195,
 'killa':155,'phantom':210,'horizon_commander_voss':195,'rotking':155}
AMMO_TIER = {'crimson_intermediate':2,'crimson_skilled':3,'crimson_expert':4,
 'green_army_intermediate':2,'green_army_skilled':3,'green_army_expert':4}
AI = {
 'bandit': {
  'traits': {'aggression':[0.6,0.9],'risk_tolerance':[0.55,0.85],'patience':[0.1,0.35],'teamwork':[0.1,0.35]},
  'abandonment': {'health_ratio':0.25},
  'engagement': {'advance_weight':3.2,'hold_weight':0.4},
  'pursuit': {'search_seconds':25}},
 'green_army': {
  'traits': {'aggression':[0.45,0.6],'patience':[0.65,0.8],'teamwork':[0.9,1]},
  'interception': {'chance':0.8,'hold_max_seconds':4},
  'flank': {'chance':1,'cooldown_seconds':6},
  'engagement': {'flank_weight':2},
  'pursuit': {'search_seconds':45}},
 'crimson_corp': {
  'traits': {'patience':[0.7,0.9],'reposition_preference':[0.65,0.85],'teamwork':[0.9,1]},
  'interception': {'chance':0.9,'hold_max_seconds':5},
  'flank': {'chance':1,'cooldown_seconds':5},
  'engagement': {'flank_weight':2.5},
  'pursuit': {'search_seconds':50}},
}
ROAMING = {'swamp':{'weights':{'ghoul_1':4}}, 'npp_outskirts':{'weights':{'wolf_1':1,'ghoul_1':2}},
 'forest':{'weights':{'ghoul_1':2}}, 'makeshift_camp':{'weights':{'wolf_1':1,'boar_1':1}},
 'industrial_area':{'weights':{'ghoul_1':1}}, 'mall':{'weights':{'ghoul_1':1}}, 'city':{'weights':{'ghoul_1':1}}}
# new enemy types: preset, changed fields, squad size, {map: weight}, quests needed
VARIANTS = {
 'zso_bandit_breacher': ('bandit_skilled', {'name':'Bandit Breacher','hp':85,'arma':['mp_133','toz34','saiga12'],
    'armor':'armor_bandit_7','experience':35,
    'ai':{'profile':'bandit','training':'skilled','traits':{'aggression':[0.85,1],'risk_tolerance':[0.8,1]},'pursuit':{'chase_chance':1}}},
    2, {'forest':2,'makeshift_camp':2,'industrial_area':3,'mall':2}, []),
 'zso_bandit_marksman': ('bandit_skilled', {'name':'Bandit Marksman','arma':['mosin','sks','svt_40'],
    'armor':'armor_bandit_3','experience':35,
    'ai':{'profile':'bandit','training':'expert','traits':{'aggression':[0.1,0.25],'patience':[0.8,1]}}},
    1, {'forest':3,'npp_outskirts':1,'makeshift_camp':2,'swamp':2,'industrial_area':2}, []),
 'zso_army_assault': ('green_army_veteran', {'name':'Army Assault Trooper','hp':90,'arma':['groza_1','groza_4','ak_15'],
    'armor':'armor_faction1_2','experience':60,
    'ai':{'profile':'green_army','training':'veteran','traits':{'aggression':[0.75,0.95]}}},
    4, {'industrial_area':2,'swamp':2,'npp_outskirts':1,'mall':2,'city':2}, []),
 'zso_crimson_recon': ('crimson_expert', {'name':'Crimson Recon','arma':['sr_25','scar_h_1','r700_modern'],
    'armor':'armor_faction2_recon','experience':55,
    'ai':{'profile':'crimson_corp','training':'veteran','traits':{'aggression':[0.2,0.35],'patience':[0.85,1]}}},
    2, {'industrial_area':2,'swamp':2,'npp_outskirts':1,'mall':2,'city':2}, ['new_arrivals']),
 'zso_hunter_stalker': ('hunter_veteran', {'name':'Night Stalker','arma':['vintar_bc','as_val','ak_9'],
    'armor':'armor_loner_coat','experience':70,
    'ai':{'profile':'hunter','training':'veteran','traits':{'patience':[0.7,0.9]},'awareness':{'night_sight_multiplier':1}}},
    1, {'forest':2,'swamp':3,'industrial_area':2,'city':2}, []),
 'zso_watcher_zealot': ('watcher_expert', {'name':'Watcher Zealot','hp':110,'arma':['saiga12','vector','protecta_1'],
    'armor':'armor_watcher_3','experience':80,
    'ai':{'profile':'watcher','training':'expert','traits':{'aggression':[0.9,1],'risk_tolerance':[0.9,1]},'pursuit':{'chase_chance':1}}},
    2, {'swamp':2,'mall':3,'npp_outskirts':1,'city':3}, ['gate_sewer','the_crystal']),
}
# new enemy types carry their own loot: body tier, and the look of their clothes (hue, saturation, brightness)
VARIANT_LOOT = {'zso_bandit_breacher':'intermediate','zso_bandit_marksman':'intermediate','zso_army_assault':'veteran',
 'zso_crimson_recon':'expert','zso_hunter_stalker':'veteran','zso_watcher_zealot':'veteran'}
VARIANT_LOOK = {'zso_bandit_breacher':('s_bandit_coat','move',(12,0.55,1.0)),'zso_bandit_marksman':('s_bandit_expert','run',(75,0.45,0.95)),
 'zso_army_assault':('s_ga_standard_3','move',(38,0.55,1.15)),'zso_crimson_recon':('s_cc_recon','move',(0,0.05,1.15)),
 'zso_hunter_stalker':('s_hunter_coat','move',(225,0.32,0.75)),'zso_watcher_zealot':('s_watcher_3','move',(285,0.35,1.05))}
# new mutants: made from a normal mutant with this chance (%) when it spawns.
# base, name, chance, changed fields, look, sprites, extra items on the body
NEW_MUTANTS = {
 'zso_howler': ('ghoul','Howler',12,{'hp':38,'damage_melee':14,'prob_attack':2,'experience':16},(200,0.12,1.5),('s_ghoul_idle','s_ghoul_move','s_ghoul_dead'),1),
 'zso_bloater': ('ghoul','Bloater',12,{'hp':95,'damage_melee':24,'spd_not_alerted':0.5,'spd_alerted':1.0,'experience':18},(95,0.6,1.0),('s_ghoul_idle','s_ghoul_move','s_ghoul_dead'),1),
 'zso_blood_blink': ('blink','Blood Blink',20,{'hp':62,'damage_melee':38,'spd_alerted':2.8,'prob_attack':8,'experience':30},(355,0.55,0.9),('s_blink_idle','s_blink_run','s_blink_dead'),2),
 'zso_alpha_wolf': ('wolf_brown','Alpha Wolf',18,{'hp':105,'damage_melee':34,'spd_alerted':2.3,'prob_attack':6,'experience':22},(18,0.35,1.7),('s_lupo_idle1','s_lupo_run','s_lupo_dead'),2),
 'zso_venom_spider': ('spider','Venom Spider',25,{'hp':42,'damage_melee':16,'spd_alerted':2.2,'experience':26},(130,0.45,1.3),('s_enemy_spider_idle','s_enemy_spider_move','s_enemy_spider_dead'),2),
 'zso_ironhide': ('boar','Ironhide Boar',22,{'hp':210,'damage_melee':46,'spd_alerted':1.4,'experience':42},(210,0.12,1.0),('s_enemy_cinghiale_idle','s_enemy_cinghiale_run','s_enemy_cinghiale_dead'),2),
}
BURST = {'fuse':80,'damage_max':70,'damage_min':20,'radius_max_damage':34,'radius_min_damage':62}  # steps, health, pixels
HOWL_RANGE, HOWL_REST = 480, 25      # pixels, seconds between howls
VENOM = (-25, 6)                     # % walking speed, seconds
# the exact colours in those sprites (skin, eyes and black outlines are left out on purpose)
PALETTES = {
 's_ghoul_idle':'968177 7a6560 5f4c4b b0a18b 453738 4c423d 3e3431 312726 5a5247',
 's_blink_idle':'506275 2b3545 b3c2ca 333e4a 1c222c 727b80',
 's_lupo_idle1':'3a4450 1c232d 282f37 14181f 859aa9 6c8294 4a5965',
 's_enemy_spider_idle':'382d36 5b4f58 211a20 262225 5a565a',
 's_enemy_cinghiale_idle':'7b4b3b 603b2e 422920 8e5744 321f18 36231d 241f1d 2c1e19 3c2720 605e5e 4a3d3a',
 's_bandit_coat':'3a6262 1f3535 2c4b4b 132222 58858d 497373 233c3c 1b2e2e 132020 365257 2d4747',
 's_bandit_expert':'810532 3a6262 1f3535 5a0529 58858d 310314 172524 220311 233336',
 's_ga_standard_3':'455945 2a362b 171e18 192019',
 's_cc_recon':'853545 a0474b 6f313e 37181f 52202a b4505a 632c2e c7585d 441e26 220e13 6f3137 7b3639',
 's_hunter_coat':'5a4e44 1b1b22 423934 907858 796755 262018 37302a 282320 3b3b4a 594a36 4b3f34 24242d',
 's_watcher_3':'364f66 1f2938 859aa9 121820 161f28',
}
# Other poses the game picks by itself, by base mutant. Each needs the new colours too, or the old skin shows.
POSES = {
 'ghoul':['s_ghoul_attack1'],
 'blink':['s_blink_attack1'],
 'wolf_brown':['s_lupo_a1','s_lupo_a2','s_lupo_eat','s_lupo_idle2','s_lupo_ringhio','s_lupo_sleep','s_lupo_ululato'],
 'spider':[],
 'boar':['s_enemy_cinghiale_'+x for x in ('frenata','gore','hit','raspare','root','walk')],
}
# blueprints: result item, {container: chance %}, traders that stop selling it
BLUEPRINTS = {
 'svd':('SVD',{'weapon_box_common':2,'weapon_box_rare':8,'human_expert_normal':2,'phantom':20,'zso_drop_bandit_marksman':18},['faction1']),
 'sr3mp':('SR-3MP',{'weapon_box_common':2,'weapon_box_rare':7,'human_veteran_normal':2,'bandit_boss_lazar':20,'zso_drop_bandit_breacher':10},['faction1']),
 'as_val':('AS VAL',{'weapon_box_rare':7,'safe':2,'human_veteran_normal':2,'bandit_boss_lazar':25,'zso_drop_hunter_stalker':15},[]),
 'vintar_bc':('VSS Vintorez',{'arman':35,'weapon_box_legendary':10,'zso_drop_hunter_stalker':15},[]),
 'scar_h_1':('SCAR-H',{'weapon_box_legendary':10,'air_drop':10,'human_master_normal':3,'zso_drop_crimson_recon':12},['crimson_trader_1']),
 'aa12':('AA-12',{'boss_condo':35,'air_drop':8,'zso_drop_bandit_breacher':4},['crimson_trader_1']),
 'ak_308':('AK-308',{'killa':35,'weapon_box_legendary':8,'human_master_normal':3,'zso_drop_army_assault':4},[]),
 'mk47':('MK47',{'bandit_boss_valentin':35,'air_drop':8,'human_master_normal':3,'zso_drop_watcher_zealot':8},[]),
 'val_heavy':('AS VAL Heavy',{'commander_voss':35,'rotking':20,'zso_drop_watcher_zealot':8},[]),
 'ash12':('ASh-12',{'commander_voss':30,'air_drop':6,'zso_drop_army_assault':4},[]),
 'mod_silencer_556x45_coil':('5.56 coil silencer',{'weapon_box_common':3,'weapon_box_rare':8,'safe':4,'human_veteran_normal':3},[]),
 'mod_silencer_9x39_long':('long 9x39 silencer',{'weapon_box_common':2,'weapon_box_rare':8,'safe':4,'human_expert_normal':2,'zso_drop_hunter_stalker':10},[]),
 'mod_silencer_762x51_ghillie':('7.62x51 wrapped silencer',{'weapon_box_rare':8,'safe':3,'phantom':25,'zso_drop_crimson_recon':12,'zso_drop_bandit_marksman':10},[]),
}
KIT_PRICE = 5000      # Machined Gun Parts, sold by traders only
KIT_SHARE = 0.7       # share of the item's value a craft costs in parts
KIT_TRADERS = {'bar':8,'faction1':12,'crimson_trader_1':12}
# How many fit in one stack, by how many inventory cells the item covers. Stacks that are already bigger stay as they are,
# so grenades (4, Krampus's Gift 3) and canned meat, fish and pet food (4) are not in here.
STACK_KIT = {1:5, 4:2}
STACK_INJECTOR = 3
STACK_SMALL = {'anti_bleed_gel':4,'bandage':4,'bandage_military':4,'bandage_sterilizzata':4,'pills_anti_rad':4}
STACK_FOOD = {1:3, 2:2, 4:2}
KITS = ['medikit_1','medikit_2','medikit_3','medikit_long','med_wound_1','med_wound_2']
# Cells of everything in those groups that covers more than one (from the size of its inventory picture).
CELLS = {'med_wound_2':4,'pasta':4,'coke':2,'fruit_juice':2,'milk':2,'milk_rotten':2,'mre':2,'red_wine':2,'vodka':2,
         'water_bottle':2,'water_bottle_rotten':2,'whisky':2}
LOOT_KEY = 'H'        # hold it over items in an open container to pick them up; players can change it in the game
# chest: min, max, uncommon, rare, epic, legendary
CHESTS = {
 'wood_box':(1,3,45,18,6,0.5),'cabinet':(2,5,40,18,7,1),'bag':(4,7,40,20,9,2),'tool_box':(4,6,35,15,8,0.6),
 'medication':(4,6,50,25,8,0),'weapon_box_common':(5,7,43,16,4,0),
 'safe':(3,6,25,14,8,2),'weapon_box_rare':(9,13,45,28,14,0),'weapon_box_legendary':(5,6,55,38,22,0),
 'map_stash':(5,8,45,30,12,2),'air_drop':(40,44,40,26,11,2),'phantom_stash':(15,22,60,38,22,8),
 'bandit_boss_lazar':(12,16,60,32,20,6),'bandit_boss_valentin':(15,23,60,32,22,8),'boss_condo':(14,20,60,32,22,8),
 'killa':(13,16,60,30,16,5),'arman':(15,18,55,30,15,0),'phantom':(7,10,55,28,14,0),
}
BODIES = {'rookie':(30,7,2.5,0.2),'intermediate':(40,14,5,0.5),'veteran':(68,40,21,4),'master':(80,52,32,9)}
# medicine: setter, value
MEDS = [('medikit_1','Duration',240),('medikit_2','Duration',180),('medikit_3','Duration',120),
 ('medikit_long','Hp',80),('bandage','Duration',180),('bandage_sterilizzata','Hp',20),('med_wound_1','Wound',20)]
MED_FIELD = {'Duration':'duration','Hp':'hp','Wound':'wound'}
DRINKS = {'vodka':-0.7,'whisky':-1.5}
DRAIN = {'food':0.75,'water':0.8}
WOUND = (35, 3)   # a hit of at least this much damage adds this much wound
# -------------------------------------------------

for t,v in BODIES.items():
    for size,(a,b) in {'low':(4,7),'normal':(6,11),'high':(12,20),'very_high':(22,30)}.items():
        CHESTS['human_%s_%s' % (t,size)] = (a,b)+v

files = {}
def meta(n, desc, tags, ver=VER):
    return ('[mod]\nname=ZS Overhaul - %s\ndescription=%s\nversion=%s\nauthor=Eriq\ntags=%s\nid=zsoverhaul.%s\ncoop=required\n\n'
            % (n, desc, ver, tags, n.lower()))
API = 'if ( ModApiGetVersion() < 5 ) {\n    ShowMessage("ZS Overhaul needs ZERO Sievert 1.5 or newer.")\n    return\n}\n'

rows = ''.join('    ["%s", %s, %s, %s],\n' % ((c,)+v) for c,v in CALIBERS.items()).rstrip(',\n')
weapons = load('weapon.json')
ids = [k for k,v in weapons.items() if v.get('weapon',{}).get('caliber') in CALIBERS]
idrows = ''.join('    "%s",\n' % i for i in ids).rstrip(',\n')
files['Weapons'] = {
 'meta.ini': meta('Weapons','Deadlier fights for both sides, with a clear job for each caliber.','weapons,overhaul'),
 'init.script': '-- ZS Overhaul: Weapons\n-- NPCs use the same guns, so every change works both ways.\n' + API + '''
-- caliber, damage multiplier, recoil multiplier, precision added
let _calibers = [
%s
]
let _weapons = [
%s
]
let _i = 0
let _changed = 0
while ( _i < ArrayLength(_weapons) ) {
    let _id = _weapons[_i]
    if ( ItemExists(_id) ) {
        let _caliber = WeaponGetCaliber(_id)
        let _c = 0
        while ( _c < ArrayLength(_calibers) ) {
            let _row = _calibers[_c]
            if ( _row[0] == _caliber ) {
                WeaponSetDamage(_id,Round(WeaponGetDamage(_id) * _row[1]))
                WeaponSetRecoil(_id,Round(WeaponGetRecoil(_id) * _row[2]))
                WeaponSetPrecision(_id,WeaponGetPrecision(_id) + _row[3])
                _changed += 1
            }
            _c += 1
        }
    }
    _i += 1
}
ShowDebugMessage("[ZS Overhaul] weapons changed: " + String(_changed))
''' % (rows, idrows)}

def js(usage, version, data): return json.dumps({'version':version,'usage':usage,'data':data}, indent=2) + '\n'
npc = {k:{'hp':h,'damage_melee':m} for k,(h,m) in MUTANTS.items()}
npc.update({k:{'hp':h} for k,h in BOSSES.items()})
npc.update({k:dict(npc_preset=p,**f) for k,(p,f,_,_,_) in VARIANTS.items()})
templates = {}
for k,(p,f,n,maps,q) in VARIANTS.items():
    templates[k] = {'npc_id':k,'members':n}
    if q: templates[k]['requires_quests_complete'] = q
    for m,w in maps.items(): ROAMING.setdefault(m,{}).setdefault('weights',{})[k] = w
vchests = load('chest.json')
drops_new = {}
for k,t in VARIANT_LOOT.items():
    c = dict(vchests['human_%s_normal' % t]); c.pop('_comment',None)
    if 'human_%s_normal' % t in CHESTS:
        c['item_min'],c['item_max'],c['chance_uncommon'],c['chance_rare'],c['chance_epic'],c['chance_legendary'] = CHESTS['human_%s_normal' % t]
    c['special_items'] = []; drops_new[k.replace('zso_','zso_drop_')] = c
for k,(base,_,_,_,_,_,extra) in NEW_MUTANTS.items():
    c = dict(vchests[base]); c['item_min'] += extra; c['item_max'] += extra; drops_new[k.replace('zso_','zso_drop_')] = c

def tint(hexes, look):
    """Pairs of colours: same shading, new hue, saturation and brightness."""
    h,sat,gain = look; out = []
    for x in hexes.split():
        r,g,b = (int(x[i:i+2],16)/255 for i in (0,2,4))
        l = min(1,(0.299*r+0.587*g+0.114*b)*gain)
        q = colorsys.hls_to_rgb(h/360, l, sat); lum = 0.299*q[0]+0.587*q[1]+0.114*q[2]
        q = [min(1,v*(l/lum if lum else 1)) for v in q]
        out.append('["#%s","#%s"]' % (x.upper(),''.join('%02X' % round(v*255) for v in q)))
    return '[' + ','.join(out) + ']'
looks = [(k,look,PALETTES[sp[0]],sp) for k,(_,_,_,_,look,sp,_) in NEW_MUTANTS.items()] + \
 [(k,look,PALETTES[b],(b+'_idle',b+'_'+m,b+'_dead')) for k,(b,m,look) in VARIANT_LOOK.items()]
lookrows = '\n'.join('_look(["%s","%s","%s","%s","%s",%s])' % ((k,)+tuple(sp)+(k.replace('zso_','zso_drop_'),tint(pal,look))) for k,look,pal,sp in looks)
poserows = ''
for k,(base,_,_,_,look,sp,_) in NEW_MUTANTS.items():
    poserows += '_swaps = %s\n' % tint(PALETTES[sp[0]],look)
    poserows += ''.join('_pose("%s","%s",SpriteFromKey("%s_%s"))\n' % (k,sp[i],k,n) for i,n in enumerate(('idle','move')))
    poserows += ''.join('_pose("%s","%s",SpriteCreateRecoloured("%s_%s",SpriteGet("%s"),_swaps))\n' % (k,x,k,x,x) for x in POSES[base])
for k,(b,m,_) in VARIANT_LOOK.items():
    poserows += ''.join('_pose("%s","%s_%s",SpriteFromKey("%s_%s"))\n' % (k,b,x,k,n) for x,n in (('idle','idle'),(m,'move')))
drawrows = '\n'.join('ObjectAddScript("obj_enemy_%s","%s",%s)' % (b,e,f) for b in dict.fromkeys(v[0] for v in NEW_MUTANTS.values())
                     for e,f in (('draw_normal_event','zso_paint'),('draw_end_event','zso_unpaint')))
mutrows = ',\n'.join('    ["%s","%s",%s,"%s",%s]' % (k,base,chance,name,f['hp']) for k,(base,name,chance,f,_,_,_) in NEW_MUTANTS.items())
for k,(base,name,_,f,_,_,_) in NEW_MUTANTS.items(): npc[k] = dict(copy_from=base,name=name,**f)
enemies = "-- ZS Overhaul: Enemies\n-- Most changes are in the gamedata folder. This script adds the new looks and the new mutants.\n" + API + """
SoundLoad("zso_howl","sounds/howl.ogg")

-- In co-op the game sends the sprites of enemies and bodies as bare numbers, and a mod's sprite can have another
-- number on the other computer. So enemies and bodies keep the game's own sprites, and every computer puts the new
-- colours on by itself.
-- body container: normal body, recoloured body, enemy
zso_bodies = {}

-- enemy, sprites (idle, moving, dead), body container, colour swaps
-- One call per enemy and no loop: the game stops a script whose loop runs longer than a second.
let _look = func(_r) {
    if ( NpcExists(_r[0]) ) {
        let _idle = SpriteCreateRecoloured(_r[0] + "_idle",SpriteGet(_r[1]),_r[5])
        let _move = SpriteCreateRecoloured(_r[0] + "_move",SpriteGet(_r[2]),_r[5])
        let _dead = SpriteCreateRecoloured(_r[0] + "_dead",SpriteGet(_r[3]),_r[5])
        -- Keep the normal look if the game could not make all three.
        if ( _idle != -1 and _move != -1 and _dead != -1 ) {
            NpcSetSpriteIdle(_r[0],SpriteGet(_r[1]))
            NpcSetSpriteMoving(_r[0],SpriteGet(_r[2]))
            NpcSetSpriteDead(_r[0],SpriteGet(_r[3]))
            StructSet(zso_bodies,_r[4],[SpriteGet(_r[3]),_dead,_r[0]])
        }
        if ( ChestExists(_r[4]) ) {
            NpcSetChestDropped(_r[0],_r[4])
        }
    }
}
%s

-- No "let" here: event functions can only see mod variables.
-- new mutant, normal mutant, chance %%, name, health
zso_mutants = [
%s
]
zso_howl_timer = -1
zso_body_timer = -1
zso_venom_left = 0
zso_fall_x = 0
zso_fall_y = 0

-- For each new enemy: pairs of a normal sprite and its recoloured copy.
zso_skins = {}
let _pose = func(_type,_from,_to) {
    if ( _to != -1 ) {
        if ( StructExists(zso_skins,_type) == false ) {
            StructSet(zso_skins,_type,[])
        }
        ArrayPush(StructGet(zso_skins,_type),[SpriteGet(_from),_to])
    }
}
let _swaps = []
%s
-- The game hands events a reference; this gets the enemy itself, so its values can be changed.
zso_self = func(_ref) {
    let _found = ObjectGetAllInstances(_ref)
    if ( ArrayLength(_found) > 0 ) {
        return _found[0]
    }
    return undefined
}

zso_row = func(_id) {
    let _n = 0
    while ( _n < ArrayLength(zso_mutants) ) {
        if ( zso_mutants[_n][0] == _id ) {
            return zso_mutants[_n]
        }
        _n += 1
    }
    return undefined
}

-- The game chooses the sprite for every pose itself. So a new enemy wears its colours only while it is drawn,
-- and gets the game's own sprite back right after. Poses and their timing stay as the game made them.
zso_paint = func(_npc) {
    let _m = zso_self(_npc)
    if ( _m != undefined ) {
        let _poses = StructGet(zso_skins,_m.npc_id)
        if ( _poses != undefined ) {
            let _n = 0
            while ( _n < ArrayLength(_poses) ) {
                if ( _poses[_n][0] == _m.sprite_index ) {
                    _m.zso_real = _poses[_n][0]
                    _m.sprite_index = _poses[_n][1]
                    return
                }
                _n += 1
            }
        }
    }
}

zso_unpaint = func(_npc) {
    let _m = zso_self(_npc)
    if ( _m != undefined ) {
        if ( StructExists(_m,"zso_real") ) {
            if ( _m.zso_real != undefined ) {
                _m.sprite_index = _m.zso_real
                _m.zso_real = undefined
            }
        }
    }
}
%s

-- The same for the human squads, which the game draws in its own way.
FilterAssignFunction("npc_draw",func(_show,_npc) {
    if ( StructExists(zso_self(_npc),"npc_id") ) {
        zso_paint(_npc)
    }
    return _show
})
EventAssignFunction("npc_draw_end",func(_npc) {
    zso_unpaint(_npc)
})

-- Bodies are containers. The number the game sends is chest_sprite, so only sprite_index gets the new colours.
zso_body_object = -1
zso_body_at = 0
-- Done when a raid starts, because the loading of this script has no time left for a loop.
zso_find_body_object = func() {
    let _o = 0
    while ( _o < 600 and zso_body_object == -1 ) {
        if ( ObjectGetName(_o) == "obj_chest_general" ) {
            zso_body_object = _o
        }
        _o += 1
    }
}

zso_paint_body = func(_c) {
    let _look = undefined
    if ( StructExists(_c,"tipo") ) {
        _look = StructGet(zso_bodies,_c.tipo)
    }
    if ( _look != undefined ) {
        if ( _c.sprite_index == _look[0] ) {
            _c.sprite_index = _look[1]
        }
    }
}

-- People fall over for a moment before their body shows. That picture is a thing of its own.
zso_paint_falls = func() {
    let _any = GetInstanceOfObject("obj_weapon_feel_fall")
    if ( _any != -1 ) {
        let _all = ObjectGetAllInstances(zso_self(_any).object_index)
        let _n = 0
        while ( _n < ArrayLength(_all) ) {
            let _f = _all[_n]
            let _body = undefined
            if ( _f.waiting == false and InstanceExists(_f.chest) ) {
                _body = zso_self(_f.chest)
            }
            if ( _body != undefined ) {
                let _look = StructGet(zso_bodies,_body.tipo)
                if ( _look != undefined ) {
                    if ( _f.dead_spr == _look[0] ) {
                        _f.dead_spr = _look[1]
                    }
                    let _poses = StructGet(zso_skins,_look[2])
                    let _p = 0
                    while ( _p < ArrayLength(_poses) ) {
                        if ( _f.spr == _poses[_p][0] ) {
                            _f.spr = _poses[_p][1]
                        }
                        _p += 1
                    }
                }
            }
            _n += 1
        }
    }
}

-- A raid has hundreds of containers. Look at the first and last few, where new bodies are, and at some others in turn.
zso_paint_bodies = func() {
    if ( zso_body_object == -1 or GameIsInRaid() == false ) {
        return
    }
    zso_paint_falls()
    let _all = ObjectGetAllInstances(zso_body_object)
    let _count = ArrayLength(_all)
    let _n = 0
    while ( _n < 28 and _n < _count ) {
        let _at = _n
        if ( _count > 28 ) {
            if ( _n >= 8 and _n < 16 ) {
                _at = _count - 1 - (_n - 8)
            }
            if ( _n >= 16 ) {
                if ( zso_body_at >= _count ) {
                    zso_body_at = 0
                }
                _at = zso_body_at
                zso_body_at += 1
            }
        }
        zso_paint_body(_all[_at])
        _n += 1
    }
}

-- The falling animation of a boar has the normal colours. End it at once, which shows the body.
zso_end_fall = func() {
    let _any = GetInstanceOfObject("obj_nw_anim_once")
    if ( _any != -1 ) {
        let _all = ObjectGetAllInstances(zso_self(_any).object_index)
        let _n = 0
        while ( _n < ArrayLength(_all) ) {
            let _a = _all[_n]
            if ( _a.sprite_index == SpriteGet("s_enemy_cinghiale_die") and PointDistance(_a.x,_a.y,zso_fall_x,zso_fall_y) < 4 ) {
                _a.image_index = 7
            }
            _n += 1
        }
    }
}

-- Some normal mutants become a new type as they spawn.
EventAssignFunction("npc_spawned",func(_npc,_npc_id) {
    if ( GameIsInRaid() and CoopIsAuthority() ) {
        let _roll = Random(100)
        let _n = 0
        while ( _n < ArrayLength(zso_mutants) ) {
            let _r = zso_mutants[_n]
            if ( _r[1] == _npc_id ) {
                if ( _roll >= 0 and _roll < _r[2] and NpcExists(_r[0]) ) {
                    let _m = zso_self(_npc)
                    if ( _m != undefined ) {
                        if ( _m.quest_contract_is_me != true ) {
                            _m.zso_type = _r[0]
                            _m.zso_howl_at = 0
                            _m.npc_id = _r[0]
                            _m.npc_name = _r[3]
                            if ( _r[0] == "zso_alpha_wolf" ) {
                                -- The game's own switch for a wolf that fights alone instead of running to a pack.
                                _m.prologue_relentless = true
                            }
                            NpcInstanceSetHp(_npc,_r[4])
                        }
                    }
                }
                -- One roll decides between the types that share a normal mutant.
                _roll -= _r[2]
            }
            _n += 1
        }
    }
})

-- A killing hit counts as the normal mutant, so hunting quests still progress.
EventAssignFunction("npc_damaged",func(_npc,_damage,_hp_after,_attacker) {
    if ( _hp_after <= 0 ) {
        let _m = zso_self(_npc)
        if ( _m != undefined ) {
            let _r = zso_row(_m.npc_id)
            if ( _r != undefined ) {
                _m.npc_id = _r[1]
            }
        }
    }
})

EventAssignFunction("npc_died",func(_npc,_npc_id,_killer,_offscreen,_x,_y) {
    if ( _offscreen == false ) {
        -- The body gets its sprite two steps later.
        TimerCreate(0.05,func(_t) { zso_paint_bodies() })
        let _m = zso_self(_npc)
        if ( _m != undefined ) {
            if ( StructExists(_m,"zso_type") ) {
                -- Back to the new type, so the body has its own loot.
                _m.npc_id = _m.zso_type
                if ( _m.zso_type == "zso_ironhide" ) {
                    zso_fall_x = _x
                    zso_fall_y = _y
                    TimerCreate(0,func(_t) { zso_end_fall() })
                }
                if ( _m.zso_type == "zso_bloater" and CoopIsAuthority() ) {
                    -- A Bloater bursts a moment after it falls. Step away, or use it on its friends.
                    let _made = GrenadeSpawn("grenade_rgd5",_x,_y,0,0)
                    if ( _made != undefined ) {
                        let _g = zso_self(_made)
                        -- Must be one of the game's own sprites. In co-op the game sends a grenade's sprite as a bare number,
                        -- and a mod's sprite can have another number on the other computer, which crashes the game.
                        _g.sprite_index = SpriteGet("s_grenade_blast_chemical_32")
                        -- The game still throws a grenade its minimum distance when asked for 0. This keeps it at the body.
                        _g.throw_min = 0
                        _g.detonation_point = 0.01
                        _g.distance_travelled = 1
                        _g.fuse_time = %d
                        _g.damage_max = %d
                        _g.damage_min = %d
                        _g.radius_max_damage = %d
                        _g.radius_min_damage = %d
                    }
                }
            }
        }
    }
})

-- Bites with an extra effect. The damage itself is not changed here.
FilterAssignFunction("player_damage",func(_value,_player,_source,_cause) {
    if ( _cause == "mutant_melee" and _value > 0 ) {
        let _m = zso_self(_source)
        if ( _m != undefined ) {
            if ( _m.npc_id == "zso_blood_blink" ) {
                PlayerAddBleed(1)
            }
            if ( _m.npc_id == "zso_venom_spider" ) {
                PlayerAddModifier("zso_venom","walk_speed",%d)
                zso_venom_left = %d
            }
        }
    }
    return _value
})

zso_howl = func(_h) {
    SoundPlayAt("zso_howl",_h.x,_h.y,%d)
    -- Roaming squads may come to look, too.
    RoamingAddNoise(_h.x,_h.y)
    let _prey = zso_self(_h.target)
    let _groups = [obj_enemy_ghoul,obj_enemy_blink,obj_enemy_spider]
    let _g = 0
    while ( _g < ArrayLength(_groups) ) {
        let _all = ObjectGetAllInstances(_groups[_g])
        let _n = 0
        while ( _n < ArrayLength(_all) ) {
            let _o = _all[_n]
            if ( _o.state == "mutant_patrol" and PointDistance(_o.x,_o.y,_h.x,_h.y) < %d ) {
                _o.last_seen_x = _prey.x
                _o.last_seen_y = _prey.y
                _o.enemy_seen = true
                _o.search_target_id = _h.target
                _o.state = "mutant_alert"
            }
            _n += 1
        }
        _g += 1
    }
}

zso_second = func() {
    if ( zso_venom_left > 0 ) {
        zso_venom_left -= 1
        if ( zso_venom_left == 0 ) {
            PlayerRemoveModifier("zso_venom")
        }
    }
    if ( GameIsInRaid() and CoopIsAuthority() ) {
        let _all = ObjectGetAllInstances(obj_enemy_ghoul)
        let _n = 0
        while ( _n < ArrayLength(_all) ) {
            let _h = _all[_n]
            if ( _h.npc_id == "zso_howler" ) {
                if ( _h.zso_howl_at > 0 ) {
                    _h.zso_howl_at -= 1
                } else {
                    if ( _h.state == "mutant_alert" and InstanceExists(_h.target) ) {
                        _h.zso_howl_at = %d
                        zso_howl(_h)
                    }
                }
            }
            _n += 1
        }
    }
}

EventAssignFunction("enter_raid",func() {
    if ( TimerExists(zso_howl_timer) == false ) {
        zso_howl_timer = TimerCreate(1,func(_t) { zso_second() },true)
    }
    zso_find_body_object()
    if ( TimerExists(zso_body_timer) == false ) {
        zso_body_timer = TimerCreate(0.25,func(_t) { zso_paint_bodies() },true)
    }
})
EventAssignFunction("enter_hub",func() {
    zso_venom_left = 0
    PlayerRemoveModifier("zso_venom")
})
ShowDebugMessage("[ZS Overhaul] enemies loaded")
""" % ((lookrows, mutrows, poserows, drawrows, BURST['fuse'], BURST['damage_max'], BURST['damage_min'], BURST['radius_max_damage'], BURST['radius_min_damage'],
        VENOM[0], VENOM[1], HOWL_RANGE, HOWL_RANGE, HOWL_REST))
files['Enemies'] = {
 'meta.ini': meta('Enemies','Six new human squads, six new mutants, factions that fight differently, tougher bosses.','ai,overhaul'),
 'init.script': enemies,
 'gamedata/ai_profiles.json': js('ai_profiles',0,AI),
 'gamedata/chest.json': js('chests',0,drops_new),
 'gamedata/npc.json': js('npc',1,npc),
 'gamedata/npc_preset.json': js('npc_preset',1,{k:{'ammo_value':v} for k,v in AMMO_TIER.items()}),
 'gamedata/roaming.json': js('roaming',0,{'spawning':{'templates':templates,'maps':ROAMING}})}

crow = ''.join('    ["%s", %s, %s, %s, %s, %s, %s],\n' % ((c,)+v) for c,v in CHESTS.items()).rstrip(',\n')
stacks = dict(STACK_SMALL)
for i in KITS: stacks[i] = STACK_KIT[CELLS.get(i,1)]
for i in load('injector.json'): stacks[i] = STACK_INJECTOR
for i in load('consumable.json'): stacks[i] = STACK_FOOD[CELLS.get(i,1)]
for f in ('medication.json','injector.json','consumable.json'):
    for i,v in load(f).items():
        if i in stacks and stacks[i] <= v['basic']['stack_max']: del stacks[i]
stackrows = ''.join('if ( ItemExists("%s") ) { ItemSetStackLimit("%s",%d) }\n' % (i,i,n) for i,n in stacks.items())
files['Loot'] = {
 'meta.ini': meta('Loot','Less junk, fewer easy top finds, better rewards from danger. A key that moves items.','loot,overhaul','v0.15.0'),
 'init.script': '-- ZS Overhaul: Loot\n-- Quest containers are never touched.\n' + API + '''
-- container, min items, max items, uncommon %%, rare %%, epic %%, legendary %%
let _chests = [
%s
]
let _i = 0
while ( _i < ArrayLength(_chests) ) {
    let _r = _chests[_i]
    if ( ChestExists(_r[0]) ) {
        ChestSetItemCount(_r[0],_r[1],_r[2])
        -- The game's order is uncommon, rare, legendary, epic.
        ChestSetItemDropChance(_r[0],_r[3],_r[4],_r[6],_r[5])
    }
    _i += 1
}

-- Hold the key and move the mouse over items: they go from the container to the backpack, or the other way round.
-- Bigger stacks for medicine, injectors, food and drinks.
%s
zso_hovered = undefined
zso_no_room = undefined

-- Food you cooked yourself can feed you better, so it doesn't go on a stack of found food.
zso_same_maker = func(_a,_b) {
    let _mine = false
    let _yours = false
    if ( StructExists(_a,"created_from_player") ) { _mine = _a.created_from_player == true }
    if ( StructExists(_b,"created_from_player") ) { _yours = _b.created_from_player == true }
    return _mine == _yours
}

-- Puts as much of an item as possible on the stacks already carried.
zso_fill_stacks = func(_loot,_bag) {
    let _max = ItemGetStackLimit(_loot.item)
    if ( _max < 2 or ItemGetCategory(_loot.item) == "container" or StructExists(_loot,"mod_data") ) {
        return false
    }
    let _n = 0
    while ( _n < ArrayLength(_bag) ) {
        let _have = _bag[_n]
        if ( _have.item == _loot.item and _have.quantity < _max and _loot.quantity > 0 and zso_same_maker(_have,_loot) ) {
            let _move = _max - _have.quantity
            if ( _move > _loot.quantity ) {
                _move = _loot.quantity
            }
            _have.quantity += _move
            _loot.quantity -= _move
        }
        _n += 1
    }
    return _loot.quantity <= 0
}

-- The game gives the backpack a fresh copy. This keeps what the copy leaves out, such as a jammed gun.
zso_finish_copy = func(_loot,_before) {
    let _now = InventoryGetItems()
    let _n = 0
    while ( _n < ArrayLength(_now) ) {
        let _new = _now[_n]
        if ( _new.item == _loot.item ) {
            let _old = false
            let _m = 0
            while ( _m < ArrayLength(_before) ) {
                if ( _before[_m] == _new ) {
                    _old = true
                }
                _m += 1
            }
            if ( _old == false ) {
                if ( StructExists(_loot,"jammed") ) {
                    _new.jammed = _loot.jammed
                }
                if ( StructExists(_loot,"weapon_fire_mode") ) {
                    _new.weapon_fire_mode = _loot.weapon_fire_mode
                }
                if ( StructExists(_loot,"created_from_player") ) {
                    _new.created_from_player = _loot.created_from_player
                }
            }
        }
        _n += 1
    }
}

zso_pick_up = func(_loot) {
    let _bag = InventoryGetItems()
    if ( zso_fill_stacks(_loot,_bag) ) {
        LootTake(_loot)
        return
    }
    -- The copy goes in first. So with a full backpack the item simply stays where it is.
    if ( InventoryAdd(_loot) ) {
        zso_finish_copy(_loot,_bag)
        let _max = ItemGetStackLimit(_loot.item)
        if ( _loot.quantity > _max and _max > 0 ) {
            _loot.quantity -= _max
        } else {
            LootTake(_loot)
        }
    } else {
        if ( zso_no_room == undefined ) {
            CoopNotice("No room in your backpack.",2)
        }
        zso_no_room = _loot
    }
}

zso_letters = ["A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","P","Q","R","S","T","U","V","W","X","Y","Z"]
zso_loot_key = "%s"
zso_box_open = false
zso_asking = false
zso_bag_hover = undefined
zso_bag_text = false
zso_key_read = false
zso_taken_key = false
-- Moving items needs the overhaul's screen files (see "Screen files" in the README). 0 = not known yet, 1 = there, 2 = missing.
-- Without them picking up still works the old way.
zso_screens = 0
zso_sent = undefined
zso_sent_from_box = false
zso_sent_steps = 0

-- These show up on the overhaul's settings page, and in the host's list on the co-op screen.
let _keys = ["A","B","C","D","E","G","H","I","K","L","N","O","P","Q","R","S","T","U","V","W","X","Y","Z","Mouse 3","Mouse 4","Mouse 5"]
CoopSettingRegister("loot_key",{ label: "Loot key", values: _keys, labels: _keys, default: "%s" })
CoopSettingRegister("put_away",{ label: "Loot key also puts items away", values: [1,0], labels: ["On","Off"], default: 1 })

-- Mouse buttons are "Mouse 3" (middle), "Mouse 4" and "Mouse 5" (side). Left and right already move items and open menus.
zso_key_down = func(_key) {
    if ( _key == "Mouse 3" ) { return MouseCheckButton(mb_middle) }
    if ( _key == "Mouse 4" ) { return MouseCheckButton(mb_side1) }
    if ( _key == "Mouse 5" ) { return MouseCheckButton(mb_side2) }
    return KeyboardCheck(Ord(_key))
}

-- The key is each player's own. A player who joined a game would get the host's setting, so they use the copy in their save.
zso_joined = func() {
    return CoopIsActive() and CoopIsHost() == false
}

zso_read_key = func() {
    let _saved = FileDataRead("zso_loot_key","%s")
    if ( zso_joined() ) {
        zso_loot_key = _saved
        return
    }
    -- Before v0.15.0 the key was only kept in the save.
    if ( FileDataRead("zso_key_moved",false) == false ) {
        if ( FileDataExists("zso_loot_key") ) {
            CoopSettingSet("loot_key",_saved)
        }
        FileDataWrite("zso_key_moved",true)
    }
    zso_loot_key = CoopGetSetting("loot_key")
    if ( zso_loot_key != _saved ) {
        FileDataWrite("zso_loot_key",zso_loot_key)
    }
}

zso_set_key = func(_key) {
    zso_loot_key = _key
    FileDataWrite("zso_loot_key",_key)
    if ( zso_joined() == false ) {
        CoopSettingSet("loot_key",_key)
    }
    zso_asking = false
}

-- "other inventory" is an open container or body, "stash" is the stash. Traders are left alone.
EventAssignFunction("inventory_item_hover",func(_loot,_where) {
    if ( _where == "other inventory" or _where == "stash" ) {
        zso_hovered = _loot
    }
    if ( _where == "player inventory" ) {
        zso_bag_hover = _loot
    }
})

EventAssignFunction("container_opened",func(_chest,_id,_first) {
    zso_read_key()
    zso_box_open = true
    zso_asking = false
})

-- The key button, under the container's grid.
EventAssignFunction("draw_gui",func() {
    if ( zso_box_open ) {
        if ( InventoryIsOpen() == false ) {
            zso_box_open = false
            zso_asking = false
            return
        }
        let _x = MouseGuiX()
        let _y = MouseGuiY()
        let _over = _x >= 1208 and _x <= 1720 and _y >= 936 and _y <= 974
        if ( MouseCheckButtonPressed(mb_left) ) {
            zso_asking = _over and zso_asking == false
            zso_taken_key = false
        }
        if ( zso_asking ) {
            let _n = 0
            while ( _n < ArrayLength(zso_letters) ) {
                let _letter = zso_letters[_n]
                if ( KeyboardCheckPressed(Ord(_letter)) ) {
                    -- By default these three close the container or open another screen.
                    if ( _letter == "F" or _letter == "J" or _letter == "M" ) {
                        zso_taken_key = true
                    } else {
                        zso_set_key(_letter)
                        _n = ArrayLength(zso_letters)
                    }
                }
                _n += 1
            }
            if ( MouseCheckButtonPressed(mb_middle) ) { zso_set_key("Mouse 3") }
            if ( MouseCheckButtonPressed(mb_side1) ) { zso_set_key("Mouse 4") }
            if ( MouseCheckButtonPressed(mb_side2) ) { zso_set_key("Mouse 5") }
        }
        let _text = "Loot key: " + zso_loot_key + ". Click to change"
        if ( zso_screens == 2 and zso_bag_text and zso_key_down(zso_loot_key) ) {
            _text = "Ctrl+click puts an item in"
        }
        if ( zso_asking ) {
            _text = "Press a letter or mouse button 3-5"
            if ( zso_taken_key ) {
                _text = "The game uses that one. Press another"
            }
        }
        let _shade = "#292423"
        if ( _over or zso_asking ) {
            _shade = "#4A403C"
        }
        DrawRectangle(1208,936,1720,974,_shade,1)
        DrawText(1464,955,_text,"#E2E2E2",1,1,fa_center,fa_middle)
    }
})

-- Asks the screen files to move the item. They answer on the item itself: 2 = done, 3 = no room, 4 = it has to stay.
zso_send = func(_loot,_from_box) {
    _loot.zso_move = 1
    zso_sent = _loot
    zso_sent_from_box = _from_box
    zso_sent_steps = 0
}

zso_wait_answer = func() {
    let _loot = zso_sent
    let _answer = 1
    if ( StructExists(_loot,"zso_move") ) {
        _answer = _loot.zso_move
    }
    zso_sent_steps += 1
    if ( _answer == 1 and zso_sent_steps < 15 and InventoryIsOpen() ) {
        return
    }
    StructRemove(_loot,"zso_move")
    zso_sent = undefined
    if ( _answer > 1 ) {
        zso_screens = 1
        if ( _answer > 2 ) {
            if ( _answer == 3 and zso_no_room == undefined ) {
                if ( zso_sent_from_box ) {
                    CoopNotice("No room in your backpack.",2)
                } else {
                    CoopNotice("No room in there.",2)
                }
            }
            zso_no_room = _loot
        }
        return
    }
    if ( InventoryIsOpen() ) {
        zso_screens = 2
    }
}

ObjectAddScript("obj_player","step_normal_event",func(_player) {
    let _loot = zso_hovered
    let _mine = zso_bag_hover
    zso_hovered = undefined
    zso_bag_hover = undefined
    zso_bag_text = _mine != undefined
    if ( InventoryIsOpen() == false ) {
        zso_key_read = false
    }
    if ( zso_sent != undefined ) {
        zso_wait_answer()
        return
    }
    if ( _loot == undefined and _mine == undefined ) {
        if ( zso_no_room != undefined and zso_key_down(zso_loot_key) == false ) {
            zso_no_room = undefined
        }
        return
    }
    if ( InventoryIsOpen() == false or zso_asking ) {
        return
    }
    let _stash = StashIsOpen()
    -- Opening the stash is not an event, so the key is read at the first item the mouse meets there.
    if ( _stash and zso_key_read == false ) {
        zso_key_read = true
        zso_read_key()
    }
    if ( zso_key_down(zso_loot_key) == false ) {
        zso_no_room = undefined
        return
    }
    if ( _loot != undefined ) {
        if ( _loot != zso_no_room and _loot.quantity > 0 ) {
            if ( zso_screens == 2 ) {
                if ( _stash == false ) {
                    zso_pick_up(_loot)
                }
            } else {
                zso_send(_loot,true)
            }
        }
        return
    }
    if ( zso_screens == 2 or CoopGetSetting("put_away") != 1 ) {
        return
    }
    if ( _mine != zso_no_room and _mine.quantity > 0 and (_stash or zso_box_open) ) {
        -- Quest items may only go in the stash.
        if ( _stash or (ItemIsQuestItem(_mine.item) == false and ItemCanBeSold(_mine.item)) ) {
            zso_send(_mine,false)
        }
    }
})
ShowDebugMessage("[ZS Overhaul] loot loaded")
''' % (crow, stackrows, LOOT_KEY, LOOT_KEY, LOOT_KEY)}

s = '-- ZS Overhaul: Survival\n' + API + '\n-- Hunger and thirst fall more slowly in raids.\n'
s += ''.join('StatDrainSet("%s",%s,"raid")\n' % x for x in DRAIN.items())
s += '\n-- Healing in a fight takes longer. Times are in steps, 60 per second.\n'
s += ''.join('if ( ItemExists("%s") ) { ItemMedicalSet%s("%s",%s) }\n' % (i,f,i,v) for i,f,v in MEDS)
s += '\n-- Alcohol clears less radiation, so pills matter.\n'
s += ''.join('if ( ItemExists("%s") ) { ItemConsumableSetRadiation("%s",%s) }\n' % (i,i,v) for i,v in DRINKS.items())
s += '''
-- A heavy hit leaves a wound, which lowers maximum health until treated.
EventAssignFunction("player_damaged",func(_player,_damage,_hp_after) {
    if ( _damage >= %d and _hp_after > 0 ) {
        if ( GameIsInRaid() ) {
            PlayerAddWound(%d)
        }
    }
})
ShowDebugMessage("[ZS Overhaul] survival loaded")
''' % WOUND
files['Survival'] = {'meta.ini': meta('Survival','Fewer top-ups, riskier healing, wounds that matter.','survival,overhaul'), 'init.script': s}

mods = load('w_mod.json')
def value(i): return (weapons.get(i) or mods[i])['basic']['value']
def kits(i): return max(1, int(value(i)*KIT_SHARE/KIT_PRICE + .5))
bprows = ''.join('    ["zso_bp_%s", "%s", %d, %d, ""],\n' % (i,i,kits(i),10 if i in weapons else 4) for i,(n,_,_) in BLUEPRINTS.items()).rstrip(',\n')
drops = ''.join('    ["%s", "zso_bp_%s", %s],\n' % (c,i,p) for i,(_,d,_) in BLUEPRINTS.items() for c,p in d.items()).rstrip(',\n')
b = '-- ZS Overhaul: Blueprints\n-- Find a blueprint and keep it: it lets you build the item from parts that only traders sell.\n' + API + """
SpriteLoad("zso_blueprint","sprites/blueprint.png",1,0,0,0)
SpriteLoad("zso_gun_parts","sprites/gun_parts.png",1,0,0,0)

if ( ItemExists("zso_gun_parts") == false ) {
    ItemBarterCreate("zso_gun_parts")
    ItemSetName("zso_gun_parts","Machined Gun Parts")
    ItemSetDescription("zso_gun_parts","Precision parts for building weapons from a blueprint. Only traders can get them.")
    ItemSetPriceValue("zso_gun_parts",%d)
    ItemSetWeight("zso_gun_parts",0.4)
    ItemSetStackLimit("zso_gun_parts",20)
    ItemSetSpriteInventory("zso_gun_parts","zso_gun_parts")
    ItemSetSpriteIngame("zso_gun_parts","zso_gun_parts")
%s}

-- No "let" here: event functions can only see mod variables.
-- blueprint, result, gun parts, weapon scrap, name
zso_blueprints = [
%s
]

let _i = 0
while ( _i < ArrayLength(zso_blueprints) ) {
    let _row = zso_blueprints[_i]
    -- Use the game's own name for the item, in the player's language.
    _row[4] = ItemGetName(_row[1])
    if ( ItemExists(_row[0]) == false ) {
        ItemBarterCreate(_row[0])
        ItemSetName(_row[0],"Blueprint: " + _row[4])
        ItemSetDescription(_row[0],"Keep it in your backpack or stash to craft the " + _row[4] + " at the workbench, under Extras. It is not used up. Each one needs " + String(_row[2]) + " Machined Gun Parts and " + String(_row[3]) + " weapon scrap.")
        ItemSetPriceValue(_row[0],3000)
        ItemSetWeight(_row[0],0.1)
        ItemSetStackLimit(_row[0],1)
        ItemSetSpriteInventory(_row[0],"zso_blueprint")
        ItemSetSpriteIngame(_row[0],"zso_blueprint")
    }
    -- Added now, because the game builds its crafting list before the hideout opens.
    -- Extras is the list the workbench shows; weapon recipes have no list of their own.
    CraftingRecipeCreate(CraftingType_Extras,Base_Module_Workshop,1,[[_row[0],1],["zso_gun_parts",_row[2]],["scrap_weapon",_row[3]]],[_row[1],1])
    _i += 1
}

-- container, blueprint, chance %%
let _drops = [
%s
]
let _d = 0
while ( _d < ArrayLength(_drops) ) {
    let _drop = _drops[_d]
    if ( ChestExists(_drop[0]) ) {
        ChestAddSpecialItem(_drop[0],_drop[1],_drop[2])
    }
    _d += 1
}

-- These guns now come from blueprints and loot, not from the shop.
%s
-- Hands back every blueprint the player is owed: one just used, or one learned in an older version.
zso_give_back = func() {
    let _full = false
    let _n = 0
    while ( _n < ArrayLength(zso_blueprints) ) {
        let _id = zso_blueprints[_n][0]
        if ( FileDataRead(_id,0) == 1 ) {
            if ( InventoryAdd({ item : _id, quantity : 1 }) ) {
                FileDataWrite(_id,0)
            } else {
                _full = true
            }
        }
        _n += 1
    }
    if ( _full ) {
        CoopNotice("No room for your blueprint. Free some backpack space: you get it back next time you enter the hideout.",6)
    }
}

EventAssignFunction("craft_completed",func(_item,_quantity) {
    let _found = false
    let _n = 0
    while ( _n < ArrayLength(zso_blueprints) ) {
        if ( zso_blueprints[_n][1] == _item ) {
            FileDataWrite(zso_blueprints[_n][0],1)
            _found = true
        }
        _n += 1
    }
    if ( _found ) {
        zso_give_back()
    }
})

EventAssignFunction("enter_hub",func() {
    TimerCreate(2,func(_t) { zso_give_back() })
})
ShowDebugMessage("[ZS Overhaul] blueprints loaded")
""" % (KIT_PRICE, ''.join('    TraderAddItem("%s","zso_gun_parts",%d)\n' % x for x in KIT_TRADERS.items()), bprows, drops,
       ''.join('TraderRemoveItem("%s","%s")\n' % (t,i) for i,(_,_,ts) in BLUEPRINTS.items() for t in ts))
files['Blueprints'] = {'meta.ini': meta('Blueprints','Find blueprints in raids and craft weapons from trader-only parts.','crafting,items,overhaul'),
 'init.script': b}

def raw(w,h,px):
    c = lambda t,b: struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
    d = b''.join(b'\0'+b''.join(bytes(px(x,y)) for x in range(w)) for y in range(h))
    return b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+c(b'IDAT',zlib.compress(d))+c(b'IEND',b'')
def art(rows, pal): return raw(len(rows[0]),len(rows),lambda x,y: pal[rows[y][x]])
SPRITES = {'blueprint': art(['................','..dddddddddddd..','..dbbbbbbbbbbd..','..dbwwwwwwwwbd..','..dbwbbbbbbwbd..','..dbwbwwwwbwbd..','..dbwbwbbwbwbd..','..dbwbwbbwbwbd..','..dbwbwwwwbwbd..','..dbwbbbbbbwbd..','..dbwwwwwwwwbd..','..dbbbbbbbbbbd..','..dbbwwwwwbbbd..','..dbbbbbbbbbbd..','..dddddddddddd..','................'],
   {'.':(0,0,0,0),'d':(24,44,82,255),'b':(46,88,150,255),'w':(206,224,244,255)}),
 'gun_parts': art(['................','................','.dddddddddddddd.','.dllllllllllmmd.','.dddddddddddddd.','................','...dddd..dddd...','..dllmmddllmmd..','..dl..mddl..md..','..dl..mddl..md..','..dmmmmddmmmmd..','...dddd..dddd...','.dddddddddd.....','.dllllmmmmd.....','.dddddddddd.....','................'],
   {'.':(0,0,0,0),'d':(38,40,44,255),'l':(176,182,190,255),'m':(116,122,132,255)})}

def png(rgb):
    n = 256; rows = b''
    for y in range(n):
        r = b'\0'
        for x in range(n):
            d = ((x-128)**2+(y-128)**2)**.5
            on = d < 22 or (38 < d < 100 and __import__('math').degrees(__import__('math').atan2(y-128,x-128)) % 120 < 60)
            r += bytes(rgb if on else (24,26,24))
        rows += r
    c = lambda t,b: struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
    return b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+c(b'IDAT',zlib.compress(rows))+c(b'IEND',b'')
COL = {'Weapons':(208,72,52),'Enemies':(214,150,46),'Loot':(98,164,84),'Survival':(76,140,184),'Blueprints':(70,110,200)}

# ---------------- checks ----------------
err = []
npcs, presets, chests, meds, food = load('npc.json'), load('npc_preset.json'), load('chest.json'), load('medication.json'), load('consumable.json')
ai, roam = load('ai_profiles.json'), load('roaming.json')
err += ['no npc '+k for k in npc if k not in npcs and k not in VARIANTS and k not in NEW_MUTANTS]
armors, traders, barter = load('armor.json'), load('trader.json'), load('barter.json')
for k,(p,f,n,maps,q) in VARIANTS.items():
    if p not in presets: err.append('variant preset '+p)
    err += ['variant weapon '+w for w in f['arma'] if w not in weapons]
    if f['armor'] not in armors: err.append('variant armor '+f['armor'])
    err += ['variant field '+x for x in f if x not in presets[p]]
    err += ['variant map '+m for m in maps if m not in roam['spawning']['maps']]
    known_q = {x for t in roam['spawning']['templates'].values() for x in t.get('requires_quests_complete',[])}
    err += ['variant quest '+x for x in q if x not in known_q]
    AI_ALL = {g for g in ai['_defaults']}|{'profile'}
    err += ['variant ai '+g for g in f['ai'] if g not in AI_ALL]
    if f['ai']['profile'] not in ai: err.append('variant profile '+k)
for k,(base,_,chance,f,_,_,_) in NEW_MUTANTS.items():
    if base not in npcs or base not in chests: err.append('mutant base '+base); continue
    err += ['mutant field '+x for x in f if x not in npcs[base]]
REQ = {'always_seen','chance_epic','chance_legendary','chance_rare','chance_uncommon','decay_items','destroy_when_empty','from_enemy','is_drop','item_max','item_min','items','max_durability','name','sound_type','special_items','sprite'}
err += ['chest fields '+k for k,c in drops_new.items() if REQ-set(c)]
for base in {v[0] for v in NEW_MUTANTS.values()}:
    if sum(v[2] for v in NEW_MUTANTS.values() if v[0]==base) > 100: err.append('mutant chance '+base)
for i,(n,d,ts) in BLUEPRINTS.items():
    if i not in weapons and i not in mods: err.append('blueprint item '+i)
    err += ['blueprint chest '+c for c in d if c not in chests and c not in drops_new]
    err += ['blueprint trader %s %s' % (t,i) for t in ts if i not in [x['item'] for x in traders[t]['items']]]
err += ['kit trader '+t for t in KIT_TRADERS if t not in traders]
if 'scrap_weapon' not in barter: err.append('no scrap_weapon')
err += ['no preset '+k for k in AMMO_TIER if k not in presets]
err += ['no chest '+k for k in CHESTS if k not in chests]
err += ['no med '+i for i,_,_ in MEDS if i not in meds] + ['no drink '+i for i in DRINKS if i not in food]
err += ['weapon without caliber rule '+k for k,v in weapons.items() if v.get('weapon',{}).get('caliber','not_ammo') not in list(CALIBERS)+['not_ammo','a357magnum'] and k not in ('no_item','no_weapon')]
for p,groups in AI.items():
    if p not in ai: err.append('no ai profile '+p); continue
    for g,vals in groups.items():
        for k,v in vals.items():
            base = dict(ai['_defaults'].get(g,{})); base.update(ai[p].get(g,{}))
            if k not in base: err.append('unknown ai setting %s.%s.%s' % (p,g,k))
            if isinstance(v,list) and not 0 <= v[0] <= v[1] <= 1: err.append('ai range '+k)
        m = dict(ai['_defaults'].get(g,{})); m.update(ai[p].get(g,{})); m.update(vals)
        for k in m:
            if k.endswith('min_seconds') and k.replace('min','max') in m and m[k] > m[k.replace('min','max')]: err.append('ai min>max '+k)
for m,v in ROAMING.items():
    err += ['roaming %s %s' % (m,t) for t in v['weights'] if t not in VARIANTS and t not in roam['spawning']['templates']]
for c,(a,b,u,r,e,l) in CHESTS.items():
    if not (0 <= a <= b and 100 >= u >= r >= e >= l >= 0): err.append('chest numbers '+c)
known = set(open(NAMES).read().split()) if NAMES != '-' else None
for mod,fs in files.items():
    for f,t in fs.items():
        if f.endswith('.json'): json.loads(t)
        if f.endswith('.script'):
            code = re.sub(r'"(?:\\.|[^"\\])*"','""', re.sub(r'--.*','',t))
            for a,b in ('()','[]','{}'):
                if code.count(a) != code.count(b): err.append('%s unbalanced %s' % (mod,a))
            if '&&' in code or '||' in code or '++' in code: err.append(mod+' bad operator')
            if known:
                err += ['%s unknown function %s' % (mod,n) for n in set(re.findall(r'\b([A-Z]\w+)\(',code)) if n not in known]
for mod,fs in files.items():
    err += ['%s has a script line over 4,095 characters, which the game refuses' % mod for l in fs['init.script'].split('\n') if len(l) > 4095]
if err: print('\n'.join(err)); sys.exit(1)

for mod,fs in files.items():
    d = os.path.join(OUT,'ZS Overhaul - '+mod)
    for f,t in fs.items():
        p = os.path.join(d,f); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8',newline='\n').write(t)
    if mod == 'Blueprints':
        os.makedirs(os.path.join(d,'sprites'),exist_ok=True)
        for n,b in SPRITES.items(): open(os.path.join(d,'sprites',n+'.png'),'wb').write(b)
    open(os.path.join(d,'icon.png'),'wb').write(png(COL[mod]))
import shutil
d = os.path.join(OUT,'ZS Overhaul - Enemies')
os.makedirs(os.path.join(d,'sounds'),exist_ok=True)
shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)),'howl.ogg'), os.path.join(d,'sounds','howl.ogg'))
print('OK: %d weapons, %d npcs, %d chests' % (len(ids),len(npc),len(CHESTS)))
for i in ('makarov','mp5','ak_74','m4a1','akm','mosin','svd','mp_133'):
    w = weapons[i]['weapon']; d,r,p = CALIBERS[w['caliber']]
    print(i,'damage',w['damage'],'->',int(w['damage']*d+.5),'recoil',w['recoil'],'->',int(w['recoil']*r+.5))
for i,f,v in MEDS: print(i,f,meds[i]['medicine'][MED_FIELD[f]],'->',v)
for i in BLUEPRINTS: print('blueprint',i,'value',value(i),'parts',kits(i),'cost',kits(i)*KIT_PRICE)
print('missing weapons:',[k for k in weapons if k not in ids])
