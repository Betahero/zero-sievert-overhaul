"""Builds the "ZS Overhaul - Weapon Looks" module: new pictures and real names for every gun and attachment.
   python3 build_looks.py <reference folder with gamedata/, sprites/ and sprites.csv>
The art is text in tools/looks (guns.txt, parts.txt) plus icons.py; needs Pillow."""
import csv, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'looks'))
import art, icons
from PIL import Image
REF = sys.argv[1]; VER = 'v0.10.1'
OUT = os.path.join(HERE, '..', 'Mods', 'ZS Overhaul - Weapon Looks')

def load(f):
    t = open(os.path.join(REF, 'gamedata', f), encoding='utf-8-sig').read()
    t = re.sub(r',(\s*[}\]])', r'\1', re.sub(r'(?m)^\s*//.*$', '', t))
    return json.loads(t)['data']
def vanilla(n):
    for f in (n + '.png', n + '_00.png'):
        p = os.path.join(REF, 'sprites', f)
        if os.path.exists(p): return Image.open(p).convert('RGBA')
    raise SystemExit('no original picture for ' + n)
SP = {r['sprite']: (int(r['origin_x']), int(r['origin_y'])) for r in csv.DictReader(open(os.path.join(REF, 'sprites.csv')))}
W = {k: v for k, v in load('weapon.json').items() if 'weapon' in v and not k.startswith('no_')}
M = load('w_mod.json')

# ---- names ----------------------------------------------------------------
NAMES = json.load(open(os.path.join(HERE, 'weapon_names.json')))
WORDS = [('EC-74u','AKS-74U'),('EC-101','AK-101'),('EC-12','AK-12'),('EC74','AK-74'),('EC','AK'),('Tacto SAVV Pistol','SAW pistol'),('Thukov','Zhukov'),
 ('Aggrexxor','Aggressor'),('Pentagoon','Hexagon'),('YUAS','UAS'),('B mag magazine GEN T3','PMAG GEN M3'),('B mag 40 round','PMAG 40 round'),('APAR','ADAR'),('CC12','AA-12'),
 ('ETS','APS'),('N4o1','M4A1'),('TR-15','AR-15'),('LYUA-C','LVOA-C'),('Lone Moon','Lone Star'),('CAK XRU','KAC URX'),('KV-rail','QD rail'),('TNR mt16','SMR Mk16'),
 ('Macpul','Magpul'),('N-LOK','M-LOK'),('CAK CBSS','KAC QDSS'),('SafeFire','SureFire'),('PSR','PRS'),('KTR','CTR'),('Sha-12','ASh-12'),('OUG','AUG'),('RP 2000','F2000'),
 ('TVS','PWS'),('PPD-3C','RRD-4C'),('ZPWW','SRVV'),('Karlson','Carlson'),('DKT-2','DTK-2'),('annikilator','Annihilator'),('revenge','Vendetta'),
 ('EDL','DVL-10'),('Fanaz','FAMAS'),('G76','G36'),('Grusa','Groza'),('BEQ','AN/PEQ'),('N1o/skop magazine','M1A/SCAR-H magazine'),('N1o','M1A'),('archangel','Archangel'),
 ('Carret N82','Barrett M82'),('NC 47','Mk47'),('Nozin','Mosin'),('NB153','MP-153'),('NB5','MP5'),('NP9','MP9'),('F90','P90'),('BB 91','PP-91'),('BBsH','PPSh'),
 ('Boulder','Protecta'),('Renindon','Remington'),('PRK','RPK-16'),('Paiga','Saiga'),('Skop','SCAR'),('Batko MKM','Tapco SKS'),('MKM','SKS'),('Stas 12','SPAS-12'),
 ('VS-98','SV-98'),('FRD','SVD'),('STV-40','SVT-40'),('ZZ VEL','AS Val'),('9E-91','9A-91'),('Sector','Vector'),('Ospray','Osprey'),('Hexaboom','Hexagon'),
 ('TBS','PBS'),('Hybris','Hybrid'),('Obsidiun','Obsidian'),('762x25','7.62x25'),('762x39','7.62x39'),('762x54','7.62x54R'),('suppressor 45','suppressor .45 ACP')]
# names that need more than a word swap, mostly parts that all had the same name
PART = {'ak74_handguard_s_1':'AK plum handguard','ak74_handguard_s_2':'AK wooden handguard','ak74_handguard_s_3':'AK black handguard','ak74_stock_s_1':'AK plum stock',
 'ak74_stock_s_2':'AK wooden stock','ak74_stock_s_3':'AK black stock','ak74_grip_s_2':'AK wooden pistol grip','ak74_grip_s_3':'AK black pistol grip',
 'ak74_magazine_s_2':'AK steel magazine','ak74_magazine_s_3':'AK polymer magazine','ak74_handguard_2_b':'AK Magpul MOE handguard','ak74_handguard_2_y':'AK Magpul MOE handguard desert',
 'ak74_handguard_moe_grey':'AK Magpul MOE handguard grey','ak74_stock_2':'AK skeleton stock','ak74_stock_3':'AK triangle folding stock','ak74_stock_4':'AK telescopic stock',
 'ak74u_handguard_1':'AKS-74U wooden handguard','ak74u_handguard_2':'AKS-74U polymer handguard','ar15_stock_wm':'AR-15 War Machine stock','ar15_stock_prs':'AR-15 Magpul PRS stock',
 'scope_bravo':'SIG BRAVO4 scope','scope_elcan':'ELCAN SpecterDR scope','scope_eotech_1':'EOTech holographic sight','scope_holosun':'Holosun red dot','scope_microdot':'Trijicon micro dot',
 'scope_kobra':'Kobra red dot','scope_leupold':'Leupold scope','scope_mrs':'MRS red dot','scope_pso':'PSO-1 scope','scope_pu':'PU scope','scope_lpvo':'Vortex 1-6x scope','scope_vuduu':'EOTech Vudu scope',
 'foregrip_1':'angled foregrip','foregrip_1_desert':'angled foregrip desert','foregrip_1_green':'angled foregrip green','foregrip_2':'textured vertical foregrip','foregrip_3':'ribbed vertical foregrip',
 'foregrip_4':'stubby foregrip','foregrip_5':'long canted foregrip','foregrip_6':'short canted foregrip','foregrip_7':'hand stop foregrip','foregrip_7_desert':'hand stop foregrip desert','foregrip_7_green':'hand stop foregrip green',
 'famas_grip_2':'FAMAS pistol grip with full guard','g36_stock_2_desert':'G36 advanced stock desert','mp153_stock_2':'MP-153 pistol grip stock','mp5_handguard_1':'MP5 slim handguard','mp5_handguard_2':'MP5 rail handguard',
 'mp5_stock_1':'MP5 fixed stock','mp5_stock_2':'MP5 retractable stock','scar_stock_2':'SCAR long stock','tapco_handguard_1':'Tapco SKS short handguard','tapco_handguard_2':'Tapco SKS long handguard',
 'val_magazine_1':'AS Val 20 round magazine','val_magazine_3':'VSS 10 round magazine','ar15_stock_2':'AR-15 sniper stock','laser_box_tan':'AN/PEQ laser desert',
 'm1a_handguard_1':'M1A wooden stock','silencer_762x51':'suppressor 7.62x51','silencer_762x51_ghillie':'suppressor 7.62x51 ghillie'}
def part_name(k):
    if k[4:] in PART: return PART[k[4:]]
    n = M[k]['basic']['name']
    for a, b in WORDS: n = re.sub(r'(?<![A-Za-z0-9])' + re.escape(a) + r'(?![A-Za-z])', b, n)
    return n
PNAMES = {k: part_name(k)[0].upper() + part_name(k)[1:] for k in M}
json.dump(PNAMES, open(os.path.join(HERE, 'attachment_names.json'), 'w'), indent=1)

# ---- pictures -------------------------------------------------------------
shutil.rmtree(os.path.join(OUT, 'sprites'), ignore_errors=True); os.makedirs(os.path.join(OUT, 'sprites'))
G = art.grids(os.path.join(HERE, 'looks', 'guns.txt')); P = art.grids(os.path.join(HERE, 'looks', 'parts.txt'))
def save(im, n): im.save(os.path.join(OUT, 'sprites', n + '.png'), optimize=True)
lines, drawn, relit = [], {}, []
for k, v in W.items():
    b = v['basic']; old = vanilla(b['sprite_inv']); src = b['sprite_inv']
    if k in G:
        im = art.paint(old.size, G[k]); drawn[src] = k
        im.paste((0, 0, 0, 0), (old.getbbox()[2], 0, im.width, im.height))   # the muzzle must end where the game puts brakes
        save(im, k)
    elif src in drawn: pass
    else: save(art.restyle(old), k); drawn[src] = k; relit.append(k)
    f = k if k in G or drawn[src] == k else drawn[src]
    lines.append((k, NAMES[k], f, f, SP[b['sprite_ingame']]))
for k, m in M.items():
    b = m['basic']; old = vanilla(b['sprite_ingame']); o = SP[b['sprite_ingame']]
    if k in P: im, o = art.part(old.size, o, P[k])
    else: im = art.restyle(old); relit.append(k)
    save(im, k)
    size = vanilla(b['sprite_inv']).size; st = im.crop(im.getbbox()); ic = Image.new('RGBA', size)
    if k + '_i' in icons.I: ic = art.icon(size, icons.I[k + '_i'])
    elif k in P:
        if st.width <= 17: st = art.scale2x(art.squash(st, size[0] // 2, size[1] // 2))
        ic.paste(st, ((size[0] - st.width) // 2, (size[1] - st.height) // 2))
    else: ic = art.restyle(vanilla(b['sprite_inv']))
    save(ic, k + '_i')
    lines.append((k, PNAMES[k], k + '_i', k, o))

# ---- script ---------------------------------------------------------------
q = json.dumps
s = ['-- ZS Overhaul: Weapon Looks', '-- New pictures and real names for the guns and attachments. Item ids, sizes and stats stay as they were.',
 '-- Written out line by line on purpose: the game stops a loop that runs longer than a second.',
 'if ( ModApiGetVersion() < 5 ) {', '    ShowMessage("ZS Overhaul needs ZERO Sievert 1.5 or newer.")', '    return', '}', '']
done = set()
for k, n, inv, game, (ox, oy) in lines:
    i, g = 'zso_look_' + inv, 'zso_hold_' + game
    if i not in done: s.append(f'SpriteLoad("{i}","sprites/{inv}.png",1,false,0,0)'); done.add(i)
    if g not in done: s.append(f'SpriteLoad("{g}","sprites/{game}.png",1,false,{ox},{oy})'); done.add(g)
    s += [f'ItemSetSpriteInventory("{k}","{i}")', f'ItemSetSpriteIngame("{k}","{g}")', f'ItemSetName("{k}",{q(n)})']
s += ['', '-- The upgraded parts and legendary guns of the Tiers folder wear the same pictures.', 'let _dress = func(_prefix,_rows) {', '    let _n = 0', '    while ( _n < ArrayLength(_rows) ) {',
 '        let _id = _prefix + _rows[_n][0]', '        if ( ItemExists(_id) ) {', '            ItemSetSpriteInventory(_id,"zso_look_" + _rows[_n][1])', '            ItemSetSpriteIngame(_id,"zso_hold_" + _rows[_n][2])', '        }', '        _n += 1', '    }', '}']
# One row per line: the game refuses to load a script with a line longer than 4095 characters.
def rows(var, group): return [f'let {var} = ['] + ',\n'.join(f'    ["{k}","{i}","{g}"]' for k, n, i, g, o in lines if k in group).split('\n') + [']']
s += rows('_parts', M) + rows('_guns', W)
s += [f'_dress("zso_t{t}_",_parts)' for t in range(1, 6)] + ['_dress("zso_t6_",_guns)', '', '-- The Blueprints folder loads first and copied the old names.']
bp = open(os.path.join(OUT, '..', 'ZS Overhaul - Blueprints', 'init.script'), encoding='utf-8').read()
text = re.search(r'ItemSetDescription\(_row\[0\],(.*)\)\n', bp).group(1)   # the blueprint's own description, with the new name in it
for old, new in (('_row[4]', '_name'), ('_row[2]', '_parts_needed'), ('_row[3]', '_scrap_needed')): text = text.replace(old, new)
assert '_row' not in text
s += ['let _bp = func(_id,_name,_parts_needed,_scrap_needed) {', '    if ( ItemExists("zso_bp_" + _id) ) {', '        ItemSetName("zso_bp_" + _id,"Blueprint: " + _name)', f'        ItemSetDescription("zso_bp_" + _id,{text})', '    }', '}']
found = re.findall(r'\["zso_bp_(\w+)", "\1", (\d+), (\d+), ""\]', bp); assert found
s += [f'_bp("{i}",{q({**NAMES, **PNAMES}[i])},{a},{b})' for i, a, b in found]
s.append('ShowDebugMessage("[ZS Overhaul] weapon looks loaded")')
open(os.path.join(OUT, 'init.script'), 'w', newline='\n').write('\n'.join(s) + '\n')
open(os.path.join(OUT, 'meta.ini'), 'w', newline='\n').write(f'[mod]\nname=ZS Overhaul - Weapon Looks\ndescription=Redrawn guns and attachments that look and are named like the real ones.\nversion={VER}\nauthor=Eriq\ntags=weapons,sprites,overhaul\nid=zsoverhaul.looks\ncoop=required\n')
im = Image.new('RGBA', (64, 64), (34, 39, 44, 255)); a = Image.open(os.path.join(OUT, 'sprites', 'akm.png')); H = Image.new('RGBA', (64, 32))
OR = {k: o for k, n, i, g, o in lines}; H.alpha_composite(a)
for slot in ('stock', 'grip', 'barrel', 'handguard', 'magazine', 'scope'):
    d = W['akm']['weapon']['mods'][slot]; t = Image.new('RGBA', H.size); t.paste(Image.open(os.path.join(OUT, 'sprites', d['default_id'] + '.png')), (d['x'] - OR[d['default_id']][0], d['y'] - OR[d['default_id']][1])); H.alpha_composite(t)
im.alpha_composite(H, (7, 14)); im = im.resize((256, 256), 0); im.save(os.path.join(OUT, 'icon.png'))
print(len(lines), 'items,', len(os.listdir(os.path.join(OUT, 'sprites'))), 'pictures; relit rather than redrawn:', ', '.join(relit))
dup = {n for n in PNAMES.values() if list(PNAMES.values()).count(n) > 1}; print('same name twice:', dup or 'none')
