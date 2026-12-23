"""Writes the module "ZS Overhaul - Test Room". Change the plan here, then run:
   python3 build_room.py [the game's indoor tiles as one picture] [preview.png]
The two arguments are only for a preview picture. The script itself is room/init.script."""
import os, shutil, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'bosses'))
import art
OUT = os.path.join(HERE, '..', 'Mods', 'ZS Overhaul - Test Room')
VER = 'v0.9.1'

# ---------------- the plan, one character per 16 pixel tile ----------------
# '#' stops people and bullets. The game draws a wall one tile higher than it stands and shows its front on the last
# two tiles, so every wall is at least four tiles tall. L ladder, G ghoul, B bandit, * lamp.
PLAN = """
####################################
####################################
####################################
#..........##..........##..........#
#....G.G...##..........##..........#
#....*.....##....*.....##....*.....#
#..........##..........##..........#
#..........##......................#
#..######..##..............######..#
#..######..##..............######..#
#..######..##..............######..#
#..######..##..............######..#
#..........##..........##..........#
#......................##..........#
#......................##..........#
#....*...........*.....##....*.....#
#................L.....##..........#
#......................##.....B....#
#..........##..........##..........#
#..........##..........##..........#
####################################
""".split()
W, H = len(PLAN[0]), len(PLAN)
# ----------------------------------------------------------------------------

def solid(x, y): return not (0 <= x < W and 0 <= y < H) or PLAN[y][x] == '#'
def top(x, y): return solid(x, y+1) and solid(x, y+2)          # the flat top of a wall, seen from above
def face(x, y): return solid(x, y) and not top(x, y)           # the front of a wall

def top_tile(x, y):
    if not top(x, y): return 0
    l, r = not top(x-1, y), not top(x+1, y)
    if not top(x, y+1): return 1879 if l else 1881 if r else 1880
    if not top(x, y-1): return 992 if l else 994 if r else 993
    if l: return 1024
    if r: return 1026
    for dx, dy, t in ((1,1,1152), (-1,1,1153), (1,-1,1184), (-1,-1,1185)):
        if not top(x+dx, y+dy): return t
    return 0
def face_tile(x, y):
    if not face(x, y): return 0
    low = 32 if face(x, y-1) else 0
    ends = [not (top(x+d, y) or face(x+d, y)) for d in (-1, 1)]
    return low + (1911 if ends[0] else 1913 if ends[1] else 1912)
def floor_tile(x, y): return 0 if solid(x, y) else 842          # also under the see-through edge of a wall's top

def walls():
    """The '#' tiles as few rectangles: left, top, right, bottom."""
    left, out = {(x, y) for y in range(H) for x in range(W) if solid(x, y)}, []
    while left:
        x, y = min(left, key=lambda c: (c[1], c[0])); x2 = x; y2 = y+1
        while (x2, y) in left: x2 += 1
        while all((i, y2) in left for i in range(x, x2)): y2 += 1
        left -= {(i, j) for i in range(x, x2) for j in range(y, y2)}
        out.append([x, y, x2, y2])
    return out
def find(c): return [[x, y] for y in range(H) for x in range(W) if PLAN[y][x] == c]

def hatch():
    p = art.Pic(24, 24); s = p.p
    for y in range(24):
        for x in range(24):
            r = max(abs(x-11.5), abs(y-11.5))
            if r < 11: s[x, y] = (30, 30, 33) if r > 10 else (122, 120, 112) if x+y < 23 else (88, 87, 82)
            if r < 8: s[x, y] = (14, 14, 17) if y > 5 else (26, 26, 30)
    for y in range(5, 20):
        s[8, y] = s[15, y] = (150, 126, 60)
        if y % 3 == 0:
            for x in range(9, 15): s[x, y] = (118, 98, 48)
    return p
def ladder():
    p = art.Pic(24, 24); s = p.p
    for y in range(24):
        for x in range(24):
            r = ((x-11.5)**2+(y-11.5)**2)**.5
            if r < 11: s[x, y] = (104, 103, 98) if (x+y) % 4 else (92, 91, 86)
    for y in range(1, 23):
        for x in (7, 8, 15, 16): s[x, y] = (178, 150, 72) if x in (7, 15) else (120, 98, 44)
        if y % 4 == 1:
            for x in range(9, 15): s[x, y] = (150, 126, 60)
    return p

def rows(f): return ',\n'.join('    ['+','.join(str(f(x, y)) for x in range(W))+']' for y in range(H))
def pairs(l): return ','.join('['+','.join(map(str, p))+']' for p in l)

assert all(len(r) == W for r in PLAN) and all(PLAN[y][x] == '#' for y in range(H) for x in (0, W-1))
for c in 'LGB':
    for x, y in find(c): assert floor_tile(x, y), (c, x, y)
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(os.path.join(OUT, 'sprites'))
art.png(os.path.join(OUT, 'sprites', 'hatch.png'), [hatch()])
art.png(os.path.join(OUT, 'sprites', 'ladder.png'), [ladder()])
s = open(os.path.join(HERE, 'room', 'init.script'), encoding='utf-8').read()
for k, v in {'W':W, 'H':H, 'WALLS':pairs(walls()), 'FLOOR':rows(floor_tile), 'FACE':rows(face_tile), 'TOP':rows(top_tile),
             'LADDER':','.join(map(str, find('L')[0])), 'GHOULS':pairs(find('G')), 'BANDITS':pairs(find('B')), 'LAMPS':pairs(find('*'))}.items():
    s = s.replace('@@'+k+'@@', str(v))
assert '@@' not in s and max(map(len, s.split('\n'))) < 4000
open(os.path.join(OUT, 'init.script'), 'w', encoding='utf-8', newline='\n').write(s)
open(os.path.join(OUT, 'meta.ini'), 'w', newline='\n').write(f'[mod]\nname=ZS Overhaul - Test Room\ndescription=A plain underground test room behind an open hatch near the train. No loot. Switch it off when you do not need it.\nversion={VER}\nauthor=Eriq\ntags=overhaul\nid=zsoverhaul.testroom\ncoop=required\n\n')
src, ic = hatch(), art.Pic(256, 256)
for y in range(256):
    for x in range(256): ic.p[x, y] = src.p.get(((x-8)//10, (y-8)//10), (58, 58, 56))
art.png(os.path.join(OUT, 'icon.png'), [ic])
print('built', VER, W, 'x', H, 'tiles,', len(walls()), 'walls,', len(s), 'characters of script')

if len(sys.argv) > 2:
    from PIL import Image
    tiles, im = Image.open(sys.argv[1]).convert('RGBA'), Image.new('RGBA', (W*16, H*16), (0, 0, 0, 255))
    n = tiles.width//16
    def put(t, x, y):
        t = tiles.crop((t % n*16, t//n*16, t % n*16+16, t//n*16+16)); im.alpha_composite(t, (x*16, y*16))
    for f in (floor_tile, face_tile, top_tile):
        for y in range(H):
            for x in range(W):
                if f(x, y): put(f(x, y), x, y)
        if f == face_tile:
            lad = Image.open(os.path.join(OUT, 'sprites', 'ladder.png')).convert('RGBA'); x, y = find('L')[0]
            im.alpha_composite(lad, (x*16-4, y*16-4))
    im.resize((W*32, H*32), 0).save(sys.argv[2])
