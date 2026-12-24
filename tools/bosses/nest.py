"""Draws the pictures of the Broodmother's nest. Built from simple shapes, like art.py; no game pictures are used."""
import math, random
from art import Pic, ramp, OUT, BONE, SAC, HOT
SILK = ramp('5f5e66 85848c a9a8ad cbcacb ecebe6')

def line(p, x1, y1, x2, y2, c, sag=0):
    n = int(max(abs(x2-x1), abs(y2-y1)))*2+1
    for i in range(n+1):
        t = i/n; p.dot(x1+(x2-x1)*t, y1+(y2-y1)*t+sag*4*t*(1-t), c)

def web(w, h, spokes, rings, seed):
    """A web lying on the ground, seen from the game's angle, with torn places."""
    r = random.Random(seed); p = Pic(w, h); cx, cy = w/2, h/2
    ends = []
    for i in range(spokes):
        a = 2*math.pi*(i+r.uniform(-.25, .25))/spokes; k = r.uniform(.78, .98)
        ends.append((math.cos(a)*(w/2-1)*k, math.sin(a)*(h/2-1)*k))
    for j in range(1, rings+1):
        t = (j/(rings+.4))**.9
        for i in range(spokes):
            if r.random() < .13+.2*t*t: continue
            (ax, ay), (bx, by) = ends[i], ends[(i+1) % spokes]
            mx, my = (ax+bx)/2*.80, (ay+by)/2*.80                                 # threads sag toward the middle
            pts = [(cx+ax*t, cy+ay*t), (cx+mx*t, cy+my*t), (cx+bx*t, cy+by*t)]
            c = SILK[1 if j % 2 else 2]
            line(p, *pts[0], *pts[1], c); line(p, *pts[1], *pts[2], c)
    for x, y in ends: line(p, cx, cy, cx+x, cy+y, SILK[3])
    for _ in range(spokes*2):
        x, y = r.choice(ends); t = r.uniform(.2, .9); p.dot(cx+x*t, cy+y*t, SILK[4])
    return p

def strands(p, x, y, n, seed, reach, floor):
    """Threads that hold something to the ground."""
    r = random.Random(seed)
    for i in range(n):
        s = -1 if i % 2 else 1
        line(p, x, y+r.uniform(0, 6), x+s*r.uniform(.6, 1)*reach, floor-r.uniform(0, 3), SILK[2+i % 2], 2)

def sac(mode):
    p = Pic(34, 32); strands(p, 17, 12, 6, 5, 16, 30)
    if mode == 'open':
        p.ball(17, 25, 10, 5.5, SAC); p.ball(17, 23.5, 7.5, 3.2, ramp('1b0f12 1b0f12 2b1518 3b1c1c 4a2422'), line=False)
        for a, h in ((-8, 7), (-4, 4), (3, 6), (8, 5)): p.limb(17+a, 24, 1.8, 17+a*1.35, 24-h, .6, SAC, False)
        for x, y in ((6, 28), (27, 29), (29, 26)): p.dot(x, y, SAC[3])
    else:
        body = p.ball(17, 17, 10, 12.5, SAC)
        for i, (x, y, q) in enumerate(((13, 13, 3), (20, 11, 2.6), (19, 19, 3.6), (12, 21, 2.8), (17, 26, 2.2))):  # what is inside
            for (a, b) in p.ball(x, y, q, q, HOT if mode == 'lit' else SAC, line=False): pass
            p.dot(x, y, OUT if mode != 'lit' else HOT[0]); p.dot(x+1, y, OUT if mode != 'lit' else HOT[0])
        for y0 in (10, 20): line(p, 8, y0, 26, y0+3, SILK[3], 3)
        line(p, 11, 26, 23, 7, SILK[2], 0)
    return p.outline()

def cocoon():
    """Somebody who did not get away, slumped over in silk."""
    G = ramp('3e3b42 5e5b62 817e84 a5a2a5 c9c7c5'); p = Pic(36, 38); r = random.Random(4); strands(p, 17, 9, 10, 9, 17, 36)
    p.limb(22, 30, 5.6, 14, 17, 7.4, G); p.limb(14, 17, 7, 12, 10, 4.6, G, False); p.limb(22, 30, 5.6, 25, 33, 3.4, G, False)
    body = [q for q in p.p if p.id.get(q)]
    for i in range(11):                                                             # wound around, never quite even
        y = 7+i*2.7; x = 12+(y-10)*.45; line(p, x-8, y+r.uniform(1, 4), x+8, y+r.uniform(-3, 1), G[1] if i % 3 else SILK[4], 1.6)
    keep = set(body); [p.p.pop(q) for q in list(p.p) if q not in keep and p.p[q] in (G[1], SILK[4]) and q[1] < 33]
    p.ball(10, 10, 2.2, 2.6, ramp('241a18 3a2a26 5c463c 7d6352 957a66'), line=False); p.dot(9, 10, OUT); p.dot(11, 10, OUT)   # part of a face
    p.limb(20, 20, 1.5, 27, 24, 1.1, ramp('241a18 3a2a26 5c463c 7d6352 957a66')); p.limb(27, 24, .9, 28, 28, .5, BONE, False)  # one hand got out
    return p.outline()

def curtain():
    """A web hung between two dead, broken trees."""
    W = ramp('17120f 2a201a 40322a 594839 75614c'); p = Pic(64, 58); r = random.Random(6)
    p.limb(8, 53, 5, 12, 30, 3.6, W); p.limb(12, 30, 3.6, 9, 9, 2, W, False); p.limb(9, 9, 1.7, 5, 1, .5, W, False)
    p.limb(11, 24, 1.8, 24, 10, .7, W, False); p.limb(18, 16, 1, 19, 7, .4, W, False); p.limb(10, 18, 1.4, 2, 12, .5, W, False)
    p.limb(55, 54, 4.6, 53, 36, 3.2, W); p.limb(53, 36, 3, 56, 24, 1.5, W, False); p.limb(56, 24, 1.3, 53, 17, .5, W, False); p.limb(54, 33, 1.5, 43, 22, .6, W, False)
    for x, s_ in ((8, 1), (55, -1)):
        for a_ in (-7, 0, 7): p.limb(x, 52, 2.4, x+a_, 55.5, .8, W, False)
    ends = [(23, 11), (36, 13), (44, 22), (53, 33), (52, 46), (40, 51), (26, 52), (12, 47), (12, 33), (13, 22)]; cx, cy = 31, 33
    for j in range(1, 7):
        t = j/6.6
        for i in range(len(ends)):
            if r.random() < .16: continue
            (ax, ay), (bx, by) = ends[i], ends[(i+1) % len(ends)]
            f = lambda x, y, k: (cx+(x-cx)*k, cy+(y-cy)*k)
            m = f((ax+bx)/2, (ay+by)/2, t*.84); c = SILK[1 if j % 2 else 2]
            line(p, *f(ax, ay, t), *m, c); line(p, *m, *f(bx, by, t), c)
    for x, y in ends: line(p, cx, cy, x, y, SILK[3])
    return p.outline()

def bones(seed):
    r = random.Random(seed); p = Pic(30, 18)
    for i in range(4):
        x, y, a = r.uniform(6, 23), r.uniform(8, 14), r.uniform(-.5, .5); q = 5
        x2, y2 = x+math.cos(a)*q, y+math.sin(a)*q*.6
        p.limb(x-math.cos(a)*q, y-math.sin(a)*q*.6, .9, x2, y2, .9, BONE); p.ball(x2, y2, 1.5, 1.3, BONE)
    p.ball(9, 6.5, 4.4, 3.8, BONE); p.dot(8, 7, OUT); p.dot(11, 7, OUT); p.dot(8, 8, OUT); p.dot(11, 8, OUT); p.dot(9, 10, BONE[0]); p.dot(11, 10, BONE[0])
    return p.outline()

# name: picture, the point that stands on its place
def pictures():
    return {'web_1': (web(168, 120, 13, 9, 1), 84, 60), 'web_2': (web(92, 64, 10, 6, 4), 46, 32), 'web_3': (web(56, 38, 8, 4, 8), 28, 19),
            'sac': (sac('shut'), 17, 29), 'sac_lit': (sac('lit'), 17, 29), 'sac_open': (sac('open'), 17, 29),
            'cocoon': (cocoon(), 19, 35), 'curtain': (curtain(), 31, 55), 'bones_1': (bones(2), 15, 14), 'bones_2': (bones(7), 15, 14)}
# where they stand, from the middle: picture, x, y. The inner ones keep the middle open for the fight.
PLAN = [('web_1',0,4),('web_2',-78,-30),('web_2',74,-38),('web_2',-66,46),('web_2',80,40),('web_3',0,-74),('web_3',6,80),
 ('sac',-58,-46),('sac',-34,-62),('sac',60,-52),('sac',82,-18),('sac',-84,14),('sac',58,60),
 ('cocoon',-92,-22),('cocoon',30,-80),('cocoon',94,18),('curtain',-10,-98),('curtain',-104,48),('curtain',106,-58),
 ('bones_1',-30,56),('bones_2',36,-30),('bones_1',72,12),('bones_2',-48,8)]
# signs on the way in
SIGNS = [('web_3',150,-70),('web_3',-165,40),('web_3',40,170),('web_2',-120,-150),('web_3',215,60),('web_3',-60,-215),('web_3',-230,-80),('web_2',130,165),('web_3',-120,205),
 ('bones_1',185,-10),('bones_2',-150,110),('bones_1',95,-175),('bones_2',-20,235),('cocoon',-190,-30),('cocoon',165,115),('curtain',60,-165),('curtain',-175,150)]
