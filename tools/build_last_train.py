"""Writes the module "ZS Overhaul - Last Train". Change the depot's plan here, then run:
   python3 build_last_train.py
The script itself is last_train/init.script, the pictures are in last_train/pictures.py."""
import math, os, shutil, struct, subprocess, sys, wave
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'last_train'))
import pictures
from pictures import PICS, PROPS, png
from plan import Plan
OUT, VER = os.path.join(HERE, '..', 'Mods', 'ZS Overhaul - Last Train'), 'v0.15.4'

# ---------------- the depot's plan ----------------
# '#' wall (at least four tiles tall). L ladder, * lamp. People: G guard, B breacher, M marksman.
# Containers: a ammo, m medicine, r weapon box II, l weapon box III, v strongbox.
# Furniture, named at its left end: q crate, A ammo crates, b barrel, S sandbags, D desk, R server rack, K locker.
PLAN = """
########################################
########################################
########################################
########################################
##KK..b.....A...######..v....l...r..b.##
##..............######................##
##...*......b...######...*........*...##
##..............######.........G......##
##..qq..........######..S.........S...##
##......A.................B..........q##
##...................................a##
##.........b......................M..q##
##..............######...qq...........##
##.L.....*......######...*....b...*...##
##..............######................##
##b....qq...K..m######.D.....A....R.b.##
########################################
########################################
""".split()
CHESTS = {'a': 'weapon_box_ammo_2', 'm': 'medication', 'r': 'weapon_box_rare', 'l': 'weapon_box_legendary', 'v': 'zso_vault_train'}
# --------------------------------------------------
P = Plan(PLAN)

def check():
    """Everything fits and can be reached from the ladder."""
    known = set('#.L*GBM') | set(CHESTS) | set(PROPS)
    assert not P.too_thin(), P.too_thin()
    taken = set()
    for y in range(P.H):
        for x in range(P.W):
            c = P.t[y][x]; assert c in known, (c, x, y)
            if c in PROPS:
                for i in range(PROPS[c][1]):
                    assert P.t[y][x+i] == (c if i == 0 else '.') and (x+i, y) not in taken, ('no room for', c, x, y)
                    taken.add((x+i, y))
    start = tuple(P.find('L')[0]); seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for q in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if q not in seen and not P.solid(*q) and q not in taken: seen.add(q); todo.append(q)
    for y in range(P.H):
        for x in range(P.W): assert P.solid(x, y) or (x, y) in taken or (x, y) in seen, ('cut off', x, y)

def horn(path):
    """A long two-tone train horn, made from a plain formula."""
    rate, data, long = 22050, bytearray(), 3.2
    for i in range(int(rate*long)):
        s = i/rate; v = 0
        for f in (233, 277, 349):
            f *= 1 - .03*max(0, s-2.6)
            for n, a in ((1, 1), (2, .7), (3, .5), (4, .3), (5, .2)): v += a*math.sin(2*math.pi*f*n*s)
        blow = 1 if s < .7 or s > 1.0 else 0
        edge = min(1, s/.06, abs(s-.7)/.08 if s < 1 else (s-1)/.08, (long-s)/.7)
        data += struct.pack('<h', int(3300*v*blow*max(0, edge)))
    tmp = path+'.wav'
    with wave.open(tmp, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(bytes(data))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', 'aecho=0.8:0.6:180|310:0.3|0.2', '-c:a', 'libvorbis', '-q:a', '3', '-bitexact', path], check=True)
    os.remove(tmp)

def rows(f): return ',\n'.join('    ['+','.join(str(f(x, y)) for x in range(P.W))+']' for y in range(P.H))
def pairs(l): return ','.join('['+','.join(map(str, p))+']' for p in l)
def lines(l, n=12): return ',\n'.join('    '+pairs(l[i:i+n]) for i in range(0, len(l), n))

check()
names = {c: f[0].__name__ for c, f in PROPS.items()}
furniture = [(c, x, y+1, PROPS[c][1]) for y in range(P.H) for x in range(P.W) for c in P.t[y][x] if c in PROPS]
art = {n: f() for n, f in PICS.items()}
art.update({names[c]: PROPS[c][0]() for c in sorted({f[0] for f in furniture})})
def anchor(n, p): return (p.w//2, p.h//2) if n == 'ladder' else (p.w//2, p.h) if n in PICS else (0, p.h)

SOUND = os.path.join(HERE, 'last_train', 'horn.ogg')
if not os.path.exists(SOUND): horn(SOUND)
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(os.path.join(OUT, 'sprites')); os.makedirs(os.path.join(OUT, 'sounds'))
shutil.copy(SOUND, os.path.join(OUT, 'sounds', 'horn.ogg'))
for n, p in art.items(): png(os.path.join(OUT, 'sprites', n+'.png'), [p])
png(os.path.join(OUT, 'icon.png'), [pictures.icon()])

s = open(os.path.join(HERE, 'last_train', 'init.script'), encoding='utf-8').read()
values = {'W': P.W, 'H': P.H, 'WALLS': lines(P.walls()), 'FLOOR': rows(P.floor_tile), 'FACE': rows(P.face_tile), 'TOP': rows(P.top_tile),
    'LADDER': ','.join(map(str, P.find('L')[0])), 'LAMPS': pairs(P.find('*')),
    'CHESTS': ',\n'.join('    ["%s",%d,%d]' % (CHESTS[c], x, y) for c in CHESTS for x, y in P.find(c)),
    'PROPS': ',\n'.join('    ["%s",%d,%d,%d]' % (names[c], x, y, w) for c, x, y, w in furniture),
    'SPRITES': '\n'.join('_pic("%s",%d,%d)' % ((n,)+anchor(n, p)) for n, p in art.items())}
values.update({c: pairs(P.find(c)) for c in 'GBM'})
for k, v in values.items(): s = s.replace('@@'+k+'@@', str(v))
assert '@@' not in s and max(map(len, s.split('\n'))) < 4000
open(os.path.join(OUT, 'init.script'), 'w', encoding='utf-8', newline='\n').write(s)
open(os.path.join(OUT, 'meta.ini'), 'w', newline='\n').write(f'[mod]\nname=ZS Overhaul - Last Train\ndescription=A freight yard in the Industrial Area. Call the night train from the station phone, loot the yard and get out before the storm.\nversion={VER}\nauthor=Eriq\ntags=overhaul\nid=zsoverhaul.lasttrain\ncoop=required\n\n')
print('built', VER, P.W, 'x', P.H, 'tiles,', len(P.walls()), 'walls,', len(furniture), 'pieces of furniture,', len(s), 'characters of script')
