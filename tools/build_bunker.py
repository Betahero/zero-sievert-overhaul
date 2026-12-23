"""Writes the module "ZS Overhaul - Bunker" (Object 12). Change the plan here, then run:
   python3 build_bunker.py [the game's indoor tiles as one picture] [preview.png]
The two arguments are only for a preview picture. The script itself is bunker/init.script, the pictures are in bunker/props.py."""
import os, shutil, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'bunker'))
import props
from plan import Plan
OUT, VER = os.path.join(HERE, '..', 'Mods', 'ZS Overhaul - Bunker'), 'v0.10.0'

# ---------------- the plan ----------------
# '#' wall (at least four tiles tall), '=' the vault door. L ladder, * lamp, + green lamp.
# People: G guard, B breacher, M marksman, W where guards arrive during the alarm. Mutants: g ghoul, h strong ghoul, z zombie, p spider. O boss.
# Containers: c weapon box I, a ammo, m medicine, e electronics, t attachments, r weapon box II, l weapon box III, s safe, v gun crate, n gear locker.
# Furniture, named at its left end: q crate, A ammo crates, b barrel, S sandbags, D desk, R server rack, T tank, X broken tank, K locker, E lab table.
PLAN = """
################################################################################
################################################################################
################################################################################
################################################################################
##KKK...c...KK..A..a.################R...####.R.T...X...T.R.m.##################
##.........W.........################....####.................##################
##..G.*.........*....################.................h.......##################
##...................################............+.......+....##################
##...S.......S.......################.......................b.##################
##............B......################.............E.....E.....##################
##.W.....G...........################.........b...............##################
##......b........b...################....####...............Wt##################
##..q.....M..........################....####..g..D.....g.....##################
##..qq..................q........b.......####.................##################
##............S..........................#######################################
##...........................*...........#######################################
##A............B.........................#######################################
##....*..........*............qq.........#######################################
##.......W....qq..b..################....###################b.s..r..v..n..l..###
##D..................################.W..###################.................###
##########....#######################...b###.RRR.K..D....###...*....qq...*..K###
##########....#######################....###..........p..###.................###
##########....#######################.............+.......=......S..........K###
##########.*..#######################.....................=.............b....###
##########....#######################.+.............E.....=..q...............###
##########....#######################........E..g.........=.........*....O..t###
##########....#######################.....................=..................###
##########....#######################.....................=..........A.......###
####.K..D.......KKb..################....###...T......X..###.q.............b.###
####.................################....###......+.z....###.....S...........###
####...*........*....################....###............e###...*.........*..m###
####.................################....###.R...........###.................###
####b................################....###################.A....qq.........###
####........q........################q.W.#######################################
####........q........################....#######################################
####m.L...S..........################....#######################################
####..............A..################....#######################################
####.................################....####.K.E...D...E..R..e.m###############
#####################################..+.........................###############
#####################################.......................p....###############
#####################################............+..E.....+......###############
#####################################..................g......W..###############
#####################################............p...............###############
#####################################....####.T.....X........b.K.###############
################################################################################
################################################################################
""".split()
P = Plan(PLAN)

CHESTS = {'c':'weapon_box_common', 'a':'weapon_box_ammo_2', 'm':'medication', 'e':'electronic_box', 't':'attachment',
          'r':'weapon_box_rare', 'l':'weapon_box_legendary', 's':'safe', 'v':'zso_vault_guns', 'n':'zso_vault_gear'}
# ----------------------------------------------------------------------------

gate = P.find('=')
GATE = [min(x for x, y in gate)-1, min(y for x, y in gate), max(x for x, y in gate)+2, max(y for x, y in gate)+1]

def check():
    known = set('#.=L*+GBMWghzpO') | set(CHESTS) | set(props.PROPS)
    seen, taken = {tuple(P.find("L")[0])}, set()
    assert not P.too_thin(), P.too_thin()
    for y in range(P.H):
        for x in range(P.W):
            c = P.t[y][x]; assert c in known, (c, x, y)
            if c in props.PROPS:
                for i in range(props.PROPS[c][1]):
                    assert not P.solid(x+i, y) and (x+i, y) not in taken and (i == 0 or P.t[y][x+i] in '.'+c), ('no room for', c, x, y)
                    taken.add((x+i, y))
    for c in CHESTS:
        for x, y in P.find(c): assert not P.solid(x, y+1), ('half hidden by the wall', c, x, y)
    for x, y in gate: assert not P.solid(x, y)
    todo = list(seen)                                              # everything can be reached from the ladder
    while todo:
        x, y = todo.pop()
        for q in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if q not in seen and not P.solid(*q) and q not in taken: seen.add(q); todo.append(q)
    for y in range(P.H):
        for x in range(P.W):
            if not P.solid(x, y) and (x, y) not in taken: assert (x, y) in seen, ('cut off', x, y)

def find_props():
    out, y = [], 0
    for y in range(P.H):
        x = 0
        while x < P.W:
            c = P.t[y][x]
            if c in props.PROPS: out.append([c, x, y+1, props.PROPS[c][1]]); x += props.PROPS[c][1]
            else: x += 1
    return out

def rows(f): return ',\n'.join('    ['+','.join(str(f(x, y)) for x in range(P.W))+']' for y in range(P.H))
def pairs(l): return ','.join('['+','.join(map(str, p))+']' for p in l)
def lines(l, n=12): return ',\n'.join('    '+pairs(l[i:i+n]) for i in range(0, len(l), n))

def siren(path):
    """Two rising wails, made from a plain formula."""
    import math, struct, subprocess, wave
    rate, t, data = 22050, 0.0, bytearray()
    for i in range(int(rate*3.4)):
        s = i/rate; p = s % 1.7
        f = 330 + 330*min(1, p/1.1) if p < 1.35 else 660 - 900*(p-1.35)
        t += 2*math.pi*f/rate
        v = (math.sin(t) + .45*math.sin(2*t) + .3*math.sin(3*t) + .12*math.sin(5*t)) / 1.6
        loud = min(1, p/.08, (1.7-p)/.2, (3.4-s)/.3)
        data += struct.pack('<h', int(15000*v*loud))
    tmp = path+'.wav'
    with wave.open(tmp, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(bytes(data))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-c:a', 'libvorbis', '-q:a', '3', '-bitexact', path], check=True)
    os.remove(tmp)

check()
names = {c: f[0].__name__ for c, f in props.PROPS.items()}
furniture = find_props()
PICS = {names[c]: f[0]() for c, f in props.PROPS.items()}
PICS['door'] = props.door((GATE[3]-GATE[1])*16+16)
PICS['hatch'], PICS['hatch_open'], PICS['ladder'] = props.hatch(False), props.hatch(True), props.ladder()
def anchor(n, p): return (p.w//2, p.h//2) if n in ('hatch', 'hatch_open', 'ladder') else (p.w//2, p.h) if n == 'door' else (0, p.h)

SOUND = os.path.join(HERE, 'bunker', 'siren.ogg')
if not os.path.exists(SOUND): siren(SOUND)
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(os.path.join(OUT, 'sprites')); os.makedirs(os.path.join(OUT, 'sounds'))
shutil.copy(SOUND, os.path.join(OUT, 'sounds', 'siren.ogg'))
for n, p in PICS.items(): props.png(os.path.join(OUT, 'sprites', n+'.png'), [p])
props.png(os.path.join(OUT, 'sprites', 'keycard.png'), [props.keycard()])
props.png(os.path.join(OUT, 'icon.png'), [props.icon()])

s = open(os.path.join(HERE, 'bunker', 'init.script'), encoding='utf-8').read()
values = {'W':P.W, 'H':P.H, 'WALLS':lines(P.walls()), 'FLOOR':rows(P.floor_tile), 'FACE':rows(P.face_tile), 'TOP':rows(P.top_tile),
    'LADDER':','.join(map(str, P.find('L')[0])), 'BOSS':','.join(map(str, P.find('O')[0])), 'GATE':','.join(map(str, GATE)),
    'LAMPS':pairs(P.find('*')), 'GREEN':pairs(P.find('+')), 'ARRIVALS':pairs(P.find('W')),
    'CHESTS':',\n'.join('    ["%s",%d,%d]' % (CHESTS[P.t[y][x]], x, y) for y in range(P.H) for x in range(P.W) if P.t[y][x] in CHESTS),
    'PROPS':',\n'.join('    ["%s",%d,%d,%d]' % (names[c], x, y, w) for c, x, y, w in furniture),
    'SPRITES':'\n'.join('_pic("%s",%d,%d)' % ((n,)+anchor(n, p)) for n, p in PICS.items())}
values.update({c: pairs(P.find(c)) for c in 'GBMghzp'})
for k, v in values.items(): s = s.replace('@@'+k+'@@', str(v))
assert '@@' not in s and max(map(len, s.split('\n'))) < 4000
open(os.path.join(OUT, 'init.script'), 'w', encoding='utf-8', newline='\n').write(s)
open(os.path.join(OUT, 'meta.ini'), 'w', newline='\n').write(f'[mod]\nname=ZS Overhaul - Bunker\ndescription=Object 12: a sealed bunker under the Industrial Area with a guard post, labs, a vault and an alarm. Needs a keycard.\nversion={VER}\nauthor=Eriq\ntags=overhaul\nid=zsoverhaul.bunker\ncoop=required\n\n')
print('built', VER, P.W, 'x', P.H, 'tiles,', len(P.walls()), 'walls,', len(furniture), 'pieces of furniture,', len(s), 'characters of script')

if len(sys.argv) > 2:
    from PIL import Image, ImageDraw
    tiles, im = Image.open(sys.argv[1]).convert('RGBA'), Image.new('RGBA', (P.W*16, P.H*16), (0, 0, 0, 255))
    n = tiles.width//16
    def layer(f):
        for y in range(P.H):
            for x in range(P.W):
                t = f(x, y)
                if t: im.alpha_composite(tiles.crop((t % n*16, t//n*16, t % n*16+16, t//n*16+16)), (x*16, y*16))
    def stamp(name, x, y):
        p = PICS[name]; ax, ay = anchor(name, p); q = Image.new('RGBA', (p.w, p.h))
        for k, c in p.p.items(): q.putpixel(k, c+(255,))
        im.alpha_composite(q, (x-ax, y-ay))
    layer(P.floor_tile); layer(P.face_tile)
    lx, ly = P.find('L')[0]; stamp('ladder', lx*16+8, ly*16+8)
    for c, x, y, w in sorted(furniture, key=lambda f: f[2]): stamp(names[c], x*16, y*16)
    stamp('door', (GATE[0]+GATE[2])*8, GATE[3]*16)
    d = ImageDraw.Draw(im); COL = dict.fromkeys(CHESTS, (235, 190, 70)) | dict.fromkeys('GBM', (225, 70, 60)) | dict.fromkeys('ghzp', (120, 210, 90)) | {'O': (200, 90, 230)}
    for c, col in COL.items():
        for x, y in P.find(c): d.ellipse((x*16+3, y*16+3, x*16+12, y*16+12), fill=col, outline=(0, 0, 0))
    layer(P.top_tile)
    im.resize((P.W*32, P.H*32), 0).convert('RGB').save(sys.argv[2])
