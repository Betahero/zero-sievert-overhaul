"""Writes the module "ZS Overhaul - Bosses". Change numbers here, then run:
   python3 build_bosses.py
Chances and attack numbers are at the top of bosses/init.script. Pictures are drawn by bosses/art.py."""
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'bosses'))
import art, nest
OUT = os.path.join(HERE, '..', 'Mods', 'ZS Overhaul - Bosses')
VER = 'v0.15.3'

# ---------------- numbers to tune ----------------
# Health is before the game's own difficulty and co-op bonus. A normal Big has 500 health and 40 bite damage in this mod.
NPC = {
 'zso_brute': {'copy_from':'big','name':'Brute','hp':420,'damage_melee':36,'spd_alerted':2.3,'experience':120,'chest_dropped':'zso_drop_brute'},
 'zso_behemoth': {'copy_from':'big','name':'Behemoth','hp':1400,'damage_melee':50,'spd_alerted':1.7,'experience':320,'chest_dropped':'zso_drop_behemoth'},
 'zso_broodmother': {'copy_from':'spider','name':'Broodmother','hp':900,'damage_melee':28,'spd_not_alerted':0.5,'spd_alerted':1.5,'experience':260,'chest_dropped':'zso_drop_broodmother'},
 'zso_juggernaut': {'npc_preset':'bandit_veteran','name':'Juggernaut','hp':140,'arma':'pkm','armor':'armor_bandit_6','backpack':'{no_backpack}','ammo_value':3,'spd_alerted':0.5,'experience':90,'chest_dropped':'zso_drop_juggernaut',
   'ai':{'profile':'bandit','training':'veteran','traits':{'aggression':[0.8,1],'risk_tolerance':[0.8,1]}}},
 'zso_warden': {'npc_preset':'bandit_master','name':'The Warden','hp':320,'arma':'pkm','armor':'armor_loner_heavy','backpack':'{no_backpack}','ammo_value':4,'spd_alerted':0.55,'experience':200,'chest_dropped':'zso_drop_warden',
   'ai':{'profile':'bandit','training':'master','traits':{'aggression':[0.5,0.7],'risk_tolerance':[0.5,0.7]}}},
 'zso_warden_guard': {'npc_preset':'bandit_skilled','name':"Warden's Guard",'hp':75,'arma':['ak_74','akm','pp19_bizon'],'armor':'armor_bandit_7','experience':30,
   'ai':{'profile':'bandit','training':'skilled','traits':{'aggression':[0.8,1]}}},
}
JUGGERNAUT = {'makeshift_camp':0.8,'industrial_area':1,'swamp':0.8,'mall':0.8,'city':1,'npp_outskirts':0.8}   # share of roaming squads
# bosses a quest can ask for: maps, enemy ids, items. Only used to notice the quest, see zsb_quest_needs in init.script.
QUEST = {'bandit_boss':(['forest'],['bandit_boss'],['quest_document_2']), 'bandit_boss_outpost':(['makeshift_camp'],['bandit_boss_outpost'],[]),
 'killa':(['mall'],['killa'],[]), 'watcher_devil':(['mall'],['watcher_devil'],[]),
 'rotking':(['forest','makeshift_camp','industrial_area','swamp','mall','city','npp_outskirts'],['rotking'],['quest_documents_rotking'])}
# The game always starts these two; now init.script decides. The freed place goes to a normal squad.
WALKERS = {'makeshift_camp':'boss_arman','swamp':'boss_phantom'}

def chest(name, sprite, lo, hi, items, rar=(60,15,3,0), human=False):
    rar = [n if any(r == q for _,r in items) else 0 for n,q in zip(rar, ('uncommon','rare','epic','legendary'))]
    return {'always_seen':False,'chance_uncommon':rar[0],'chance_rare':rar[1],'chance_epic':rar[2],'chance_legendary':rar[3],
        'decay_items':False,'destroy_when_empty':False,'from_enemy':True,'is_drop':human,'item_min':lo,'item_max':hi,
        'items':[{'item':i,'rarity':r} if r else {'item':i} for i,r in items],
        'max_durability':False,'name':name,'sound_type':'body' if human else 'meat','special_items':[],'sprite':sprite}
CHEST = {
 'zso_drop_brute': chest('Brute','s_big_dead',8,12,[('raw_meat',0),('ghoul_tentacles',0),('devourer_tooth','uncommon')]),
 'zso_drop_behemoth': chest('Behemoth','s_big_dead',14,20,[('devourer_meat',0),('raw_meat',0),('devourer_tooth','uncommon'),('injector4','rare'),('injector7','epic')],(70,22,6,0)),
 'zso_drop_broodmother': chest('Broodmother','s_enemy_spider_dead',14,20,[('spider_web',0),('spider_eye',0),('injector1','rare'),('injector7','epic')],(0,20,6,0)),
 'zso_drop_juggernaut': chest('Juggernaut','s_bandit_scrap_2_dead',8,13,[('bandage_military',0),('ammo_762x54R_snb','uncommon'),('medikit_1','uncommon'),('repair_armor_1_high','rare'),('repair_weapon2_high','rare'),('injector4','epic')],(50,18,5,0),True),
 'zso_drop_warden': chest('The Warden','s_hunter_heavy_dead',16,24,[('bandage_military',0),('medikit_1','uncommon'),('ammo_762x54R_snb','uncommon'),('mre','uncommon'),('repair_armor_1_high','uncommon'),('med_wound_1','rare'),('repair_armor_2_high','rare'),('repair_weapon3_high','rare'),('repair_weapon3_low','epic'),('injector7','epic'),('repair_armor_2_low','legendary'),('injector4','legendary')],(50,22,15,5),True),
}
CHEST['zso_nest_victim'] = chest('Silk-wrapped body','s_pg1_dead',3,6,[('bandage',0),('spider_web',0),('water_bottle',0),('ammo_9x18',0),('ammo_762x39',0),('medikit_1','uncommon'),('injector1','uncommon'),('repair_weapon2_low','rare'),('repair_armor_1_low','rare')],(35,12,0,0))
# A name that starts with "zso_vault" gets the better odds of the Tiers folder.
CHEST['zso_vault_nest'] = chest('Silk-wrapped pack','s_chest_bag',3,4,[('as_val',0),('vintar_bc',0),('armor_un_2',0),('backpack14',0),('svd','uncommon'),('armor_m_3','uncommon'),('injector4','uncommon'),('scar_h_1','rare'),('sr3mp','rare'),('armor_loner_3','rare'),('injector7','rare'),('armor_horizon','epic'),('fn2000','epic')],(45,22,7,0))
# picture: frame width, height, and the point that stands on the enemy's position; hit area as left, top, right, bottom
SIZE = {'behemoth':(104,72,46,52,(14,20,84,67)), 'brute':(76,56,30,36,(12,9,48,51)), 'brood':(104,60,44,42,(8,10,82,55)),
        'jugg':(28,28,13,20,(6,7,20,27)), 'warden':(28,28,13,20,(6,5,20,27)), 'wardenb':(28,28,13,20,None)}
BIG = {'idle':'s_big_idle','move':'s_big_move','attack':'s_big_attack1','roar':'s_big_aggro','roar2':'s_big_ruggito'}
SPIDER = {'idle':'s_enemy_spider_idle','move':'s_enemy_spider_move'}
IDS = {'behemoth':('zso_behemoth',BIG), 'brute':('zso_brute',BIG), 'brood':('zso_broodmother',SPIDER), 'jugg':('zso_juggernaut',{}), 'warden':('zso_warden',{})}
# -------------------------------------------------

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)

def data(usage, d): return json.dumps({'version':1 if usage == 'npc' else 0,'usage':usage,'data':d}, indent=2)+'\n'

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(os.path.join(OUT, 'sprites'))
load, skins, bodies = [], [], []
def sprite(name, pics, ox, oy):
    art.png(os.path.join(OUT, 'sprites', name+'.png'), pics)
    load.append(f'SpriteLoad("zso_{name}","sprites/{name}.png",{len(pics)},false,{ox},{oy})')
poses = art.poses()
for name, pics in poses.items():
    kind = name.split('_')[0]
    if name.endswith('_gun'): sprite(name, pics, 9, 6); continue
    w, h, ox, oy, _ = SIZE[kind]
    assert all((p.w, p.h) == (w, h) for p in pics), name
    sprite(name, pics, ox, oy)
for kind, (npc, game) in IDS.items():
    w, h, ox, oy, (l, t, r, b) = SIZE[kind]
    m = art.Pic(w, h)
    for y in range(t, b+1):
        for x in range(l, r+1): m.p[x, y] = (255, 255, 255)
    sprite(kind+'_mask', [m], ox, oy)
    for pose, base in game.items(): skins.append(f'_skin("{npc}","{base}","zso_{kind}_{pose}")')
    bodies.append(f'_body("{npc}","zso_{kind}_dead","zso_{kind}_mask")')

nests = nest.pictures()
for name, (pic, ox, oy) in nests.items(): sprite('nest_'+name, [pic], ox, oy)

s = open(os.path.join(HERE, 'bosses', 'init.script'), encoding='utf-8').read()
s = s.replace('@@SPRITES@@', '\n'.join(load)).replace('@@SKINS@@', '\n'.join(skins)).replace('@@BODIES@@', '\n'.join(bodies))
s = s.replace('@@NEST@@', '\n'.join(f'_nest("{n}")' for n in nests)).replace('@@PLAN@@', ',\n'.join(f'    ["{n}",{x},{y}]' for n, x, y in nest.PLAN+nest.SIGNS))
for k in ('brute','behemoth','broodmother'): s = s.replace(f'@@HP_{k.upper()}@@', str(NPC['zso_'+k]['hp']))
assert '@@' not in s and max(map(len, s.split('\n'))) < 4000
write(os.path.join(OUT, 'init.script'), s)
write(os.path.join(OUT, 'gamedata', 'npc.json'), data('npc', NPC))
write(os.path.join(OUT, 'gamedata', 'chest.json'), data('chests', CHEST))
maps = {}
for t, share in (('zso_juggernaut',JUGGERNAUT),):
    for m, n in share.items(): maps.setdefault(m, {'weights':{}})['weights'][t] = n
for m, t in WALKERS.items():
    maps[m]['forced_first_group'] = ''
    maps[m]['weights'][t] = 0
write(os.path.join(OUT, 'gamedata', 'roaming.json'), data('roaming', {'spawning':{'templates':{
    'zso_juggernaut':{'npc_id':'zso_juggernaut','members':1},
    'zso_warden':{'npc_id':'zso_warden','members':1,'unique':True},
    'zso_warden_backup':{'npc_id':'zso_warden_guard','members':3}}, 'maps':maps,
    'quest_boosts':{f'zsb_quest_{k};':{'template':'bandit_1','maps':m,'kill_ids':kill,'collect_items':item,'guaranteed_groups':0,'weight_multiplier':1} for k,(m,kill,item) in QUEST.items()}}}))
write(os.path.join(OUT, 'meta.ini'), f'[mod]\nname=ZS Overhaul - Bosses\ndescription=Giant mutants and heavily armored men, three of them bosses with their own attacks.\nversion={VER}\nauthor=Eriq\ntags=ai,overhaul\nid=zsoverhaul.bosses\ncoop=required\n\n')
# picture for the mod list: the Behemoth's head and shoulders
src, ic = poses['behemoth_roar2'][1], art.Pic(256, 256)
for y in range(256):
    for x in range(256):
        sx, sy = 40+x//4, 1+y//4
        ic.p[x, y] = src.p.get((sx, sy), (58-y//8, 34-y//12, 30-y//14))
art.png(os.path.join(OUT, 'icon.png'), [ic])
print('built', VER, len(load), 'pictures,', len(s), 'characters of script')
