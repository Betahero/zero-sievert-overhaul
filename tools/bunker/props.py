"""Draws the pictures of Object 12: furniture, the vault door, the hatches and the keycard. No game pictures are used."""
import os, sys, zlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bosses'))
from art import Pic, png, ramp

LINE = (16, 16, 18)
STEEL = ramp('2b2e31 43484c 61686c 858d90 b0b7b8')
GREEN = ramp('1f2a22 33432f 4c6142 6b8259 93a97c')
WOOD  = ramp('2e2118 4a3524 6b4d32 8d6a46 b28f63')
SAND  = ramp('3a3324 5a5038 7c7050 a0936c c4b88e')
RUST  = ramp('2f1b14 52301f 7a4a2b a36a3c c9935c')
GLOW  = ramp('0f3a20 1c6b34 35a84c 7ddf73 d4ffb8')
GOLD  = ramp('4a3510 7c5c1c b08a2e d9b64c f4df8c')
RED   = ramp('3d0f10 6e1b1a a32c26 d14f3c f09070')

class Prop(Pic):
    def rect(s, x, y, w, h, c):
        for j in range(y, y+h):
            for i in range(x, x+w): s.dot(i, j, c)
    def box(s, x, y, w, top, front, col):
        """A block seen from the game's angle: a lit top and a darker front, with a dark line around."""
        s.rect(x, y, w, top+front, LINE)
        s.rect(x+1, y+1, w-2, top-1, col[3]); s.rect(x+1, y+1, w-2, 1, col[4])
        s.rect(x+1, y+top, w-2, front-1, col[2]); s.rect(x+w-2, y+top, 1, front-1, col[1]); s.rect(x+1, y+top+front-2, w-2, 1, col[1])
    def wear(s, col, seed, share=.07):
        for (x, y), c in list(s.p.items()):
            if c in col[1:4] and zlib.crc32(b'%d,%d,%d' % (x, y, seed)) % 1000 < share*1000: s.p[x, y] = col[col.index(c)-1]

def crate():
    p = Prop(16, 24); p.box(0, 2, 16, 8, 14, WOOD)
    for y in (13, 17): p.rect(1, y, 14, 1, WOOD[1])
    for x in (3, 12): p.rect(x, 10, 1, 13, WOOD[3])
    for x in (5, 10): p.rect(x, 4, 1, 5, WOOD[2])
    p.wear(WOOD, 1); return p
def ammo():
    p = Prop(32, 24); p.box(0, 6, 17, 6, 12, GREEN); p.box(15, 8, 17, 6, 10, GREEN); p.box(5, 0, 18, 6, 8, GREEN)
    for x, y in ((6, 15), (21, 17), (12, 8)): p.rect(x, y, 5, 2, GOLD[2]); p.dot(x+2, y, GOLD[3])
    p.wear(GREEN, 2); return p
def barrel():
    p = Prop(16, 24); g = p.p
    for y in range(3, 23):
        for x in range(2, 14):
            k = [1, 1, 2, 2, 3, 4, 3, 3, 2, 2, 1, 1][x-2]
            g[x, y] = LINE if x in (2, 13) or y == 22 else RUST[k-1 if y in (9, 15) else k]
    p.rect(3, 2, 10, 5, STEEL[2]); p.rect(4, 1, 8, 1, LINE); p.rect(4, 7, 8, 1, LINE); p.rect(4, 3, 8, 3, STEEL[1]); p.rect(9, 4, 2, 1, LINE)
    p.rect(6, 11, 4, 3, GOLD[3]); p.dot(7, 12, LINE); p.dot(8, 12, LINE); p.wear(RUST, 3); return p
def sandbags():
    p = Prop(48, 22)
    for row, (y, off) in enumerate(((13, 0), (7, 5), (1, 0))):
        x = off
        while x + 10 <= 48:
            for j in range(9):
                for i in range(12):
                    if (i in (0, 11) and j in (0, 8)) or x+i >= 48: continue
                    e = i in (0, 11) or j in (0, 8)
                    p.p[x+i, y+j] = LINE if e else SAND[4 if j == 1 else 3 if j < 4 else 2 if j < 7 else 1]
            x += 11
    p.wear(SAND, 4, .12); return p
def desk():
    p = Prop(32, 28); p.box(0, 10, 32, 8, 10, STEEL); p.rect(3, 20, 9, 5, STEEL[1]); p.rect(6, 22, 3, 1, STEEL[4])
    p.rect(9, 0, 14, 12, LINE); p.rect(10, 1, 12, 9, GLOW[0])                                  # an old terminal
    for y, w in ((2, 7), (4, 10), (6, 5), (8, 8)): p.rect(11, y, w, 1, GLOW[3] if y == 4 else GLOW[2])
    p.rect(8, 13, 14, 3, STEEL[1]); p.rect(9, 13, 12, 1, STEEL[2]); p.rect(25, 12, 4, 4, SAND[4]); p.rect(26, 13, 2, 1, STEEL[2])
    p.wear(STEEL, 5, .05); return p
def rack():
    p = Prop(16, 36); p.box(0, 0, 16, 5, 31, STEEL[:1]+STEEL[:4])
    for n, y in enumerate(range(7, 32, 5)):
        p.rect(2, y, 12, 4, LINE); p.rect(3, y+1, 6, 1, STEEL[1])
        p.dot(11, y+1, GLOW[3] if n % 2 else RED[3]); p.dot(12, y+2, GLOW[2] if n % 3 else GOLD[3])
    return p
def tank():
    """A glass cylinder with something in it."""
    p = Prop(32, 46); g = p.p
    p.box(3, 32, 26, 5, 9, STEEL); p.box(5, 0, 22, 4, 5, STEEL)
    for y in range(8, 34):
        for x in range(7, 25):
            k = 3 if x in (9, 10) else 2 if 8 < x < 20 else 1
            g[x, y] = LINE if x in (7, 24) else GLOW[k]
    for (x, y, r) in ((16, 15, 3), (16, 21, 4), (15, 26, 3)):
        for j in range(-r, r+1):
            for i in range(-r, r+1):
                if i*i+j*j <= r*r+1: g[x+i, y+j] = GLOW[0]
    for x, y in ((12, 19), (11, 20), (21, 20), (21, 21), (14, 30), (17, 30)): g[x, y] = GLOW[0]
    for x, y in ((20, 11), (12, 13), (21, 28), (19, 24)): g[x, y] = GLOW[4]
    p.rect(14, 38, 4, 2, GLOW[3]); return p
def broken():
    p = Prop(32, 46); p.box(3, 32, 26, 5, 9, STEEL); p.box(5, 0, 22, 4, 5, STEEL); g = p.p
    for x in range(7, 25):
        for y in range(34 - [6, 9, 4, 7, 2, 3, 1, 2, 1, 1, 2, 1, 4, 3, 7, 5, 9, 8][x-7], 34): g[x, y] = LINE if x in (7, 24) else GLOW[1 if x % 3 else 2]
        for y in range(8, 8 + [5, 3, 4, 2, 1, 1, 2, 1, 1, 1, 2, 1, 1, 3, 2, 4, 3, 6][x-7]): g[x, y] = LINE if x in (7, 24) else GLOW[2]
    for x, y in ((2, 43), (4, 44), (28, 43), (30, 41), (14, 43), (19, 44)): g[x, y] = GLOW[3]
    return p
def locker():
    p = Prop(16, 34); p.box(0, 0, 16, 4, 30, GREEN); p.rect(8, 5, 1, 27, GREEN[0])
    for y in (8, 10, 12):
        p.rect(3, y, 3, 1, GREEN[0]); p.rect(11, y, 3, 1, GREEN[0])
    p.dot(6, 18, STEEL[4]); p.dot(10, 18, STEEL[4]); p.wear(GREEN, 7); return p
def table():
    p = Prop(32, 24); p.box(0, 5, 32, 9, 10, STEEL[1:]+STEEL[4:])
    p.rect(4, 2, 4, 7, LINE); p.rect(5, 3, 2, 5, GLOW[2]); p.rect(10, 4, 4, 5, LINE); p.rect(11, 5, 2, 3, RED[2])
    p.rect(18, 7, 9, 4, SAND[4]); p.rect(19, 8, 6, 1, STEEL[1]); p.rect(19, 10, 4, 1, STEEL[1]); return p
def door(h):
    """The vault door from the front side: a steel slab with a wheel and warning stripes."""
    p = Prop(32, h); p.rect(0, 0, 32, h, LINE); p.rect(1, 1, 30, h-2, STEEL[2]); p.rect(1, 1, 30, 1, STEEL[4]); p.rect(1, 1, 1, h-2, STEEL[3]); p.rect(29, 1, 2, h-2, STEEL[1])
    for y in list(range(3, 9)) + list(range(h-9, h-3)):
        for x in range(3, 28): p.p[x, y] = GOLD[3] if (x+y) % 8 < 4 else LINE
    cy = h//2
    for y in range(-10, 11):
        for x in range(-10, 11):
            r = (x*x+y*y)**.5
            if r <= 10.3: p.p[16+x, cy+y] = LINE if r > 9.3 or 6 < r <= 7 else STEEL[4 if x+y < -2 else 3] if r > 7 else STEEL[3] if abs(x) < 2 or abs(y) < 2 else STEEL[1]
    for y in range(14, h-12, 13):
        for x in (4, 26): p.rect(x, y, 2, 2, STEEL[4]); p.dot(x+1, y+1, STEEL[0])
    p.wear(STEEL, 9, .05); return p
def hatch(open_):
    p = Prop(28, 28); g = p.p
    for y in range(28):
        for x in range(28):
            r = max(abs(x-13.5), abs(y-13.5))
            if r < 13.5: g[x, y] = LINE if r > 12.5 else GOLD[3] if r > 10 and (x+y) % 8 < 4 else LINE if r > 10 else STEEL[3 if x+y < 27 else 2]
            if open_ and r < 9: g[x, y] = (9, 9, 11) if y > 8 else (22, 22, 26)
    if open_:
        for y in range(6, 22):
            g[10, y] = g[17, y] = STEEL[3]
            if y % 3 == 0: p.rect(11, y, 6, 1, STEEL[2])
    else:
        for y in range(-7, 8):
            for x in range(-7, 8):
                r = (x*x+y*y)**.5
                if r < 7.5: g[14+x, 14+y] = LINE if r > 6.6 or 4 < r < 5 else RED[3] if r >= 5 else STEEL[4] if abs(x) < 1 or abs(y) < 1 else STEEL[1]
    return p
def ladder():
    p = Prop(24, 24); g = p.p
    for y in range(24):
        for x in range(24):
            r = ((x-11.5)**2+(y-11.5)**2)**.5
            if r < 11: g[x, y] = STEEL[2] if (x+y) % 4 else STEEL[1]
    for y in range(1, 23):
        for x in (7, 8, 15, 16): g[x, y] = GOLD[3] if x in (7, 15) else GOLD[1]
        if y % 4 == 1: p.rect(9, y, 6, 1, GOLD[2])
    return p
def keycard():
    p = Prop(16, 16); p.rect(1, 3, 14, 10, LINE); p.rect(2, 4, 12, 8, SAND[4]); p.rect(2, 4, 12, 2, RED[2])
    p.rect(3, 7, 3, 3, GOLD[3]); p.dot(4, 8, GOLD[1]); p.rect(8, 7, 5, 1, STEEL[1]); p.rect(8, 9, 3, 1, STEEL[2]); p.rect(2, 11, 12, 1, SAND[3]); return p
def icon():
    s, p = hatch(False), Pic(256, 256)
    for y in range(256):
        for x in range(256): p.p[x, y] = s.p.get(((x-2)//9, (y-2)//9), (34, 35, 36))
    return p

# letter in the plan: picture, tiles wide
PROPS = {'q': (crate, 1), 'A': (ammo, 2), 'b': (barrel, 1), 'S': (sandbags, 3), 'D': (desk, 2), 'R': (rack, 1), 'T': (tank, 2), 'X': (broken, 2), 'K': (locker, 1), 'E': (table, 2)}
