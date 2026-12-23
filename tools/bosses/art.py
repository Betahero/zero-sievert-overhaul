"""Draws the pictures of the five new enemies as PNG strips, one strip per pose.
Everything is built here from simple shapes; no game pictures are used.
   python3 art.py <output folder> [contact sheet.png]"""
import math, os, struct, sys, zlib

# ---- a tiny painter ----
OUT = (8, 7, 10)
def ramp(s): return [tuple(int(c[i:i+2], 16) for i in (0, 2, 4)) for c in s.split()]
FLESH = ramp('24161c 3d2830 5c3d48 7f5863 a37b83')      # Behemoth
BELLY = ramp('3b2527 5b3a38 84574e a97a69 c79d86')
BONE  = ramp('4a4034 786a52 a89772 d2c49b f0e8ca')
GHOUL = ramp('2b2824 48423a 6b6052 91836c b8a98a')      # Brute
SORE  = ramp('3a1518 5e1f22 8c2f2e b84a3e dd7a5c')
CHITIN= ramp('17131c 2a2333 40364e 5d5070 85779a')      # Broodmother
SAC   = ramp('55301f 854a28 b87236 dda250 f6d584')
HOT   = ramp('8c2410 c8431a f07a22 ffb545 ffe79a')

class Pic:
    def __init__(s, w, h): s.w, s.h, s.p, s.id = w, h, {}, {}; s.n = 0; s.top = {}
    def shape(s, box, inside, col, line=True):
        """inside(x,y) gives None or (nx,ny) inside the unit circle, which sets the light."""
        s.n += 1; got = {}
        for y in range(max(0, int(box[1])), min(s.h, int(box[3])+2)):
            for x in range(max(0, int(box[0])), min(s.w, int(box[2])+2)):
                r = inside(x+.5, y+.5)
                if r is not None: got[x, y] = r
        for (x, y), (nx, ny) in got.items():
            nz = math.sqrt(max(0, 1-nx*nx-ny*ny))
            lit = -.38*nx - .70*ny + .55*nz
            k = 0 if lit < -.12 else 1 if lit < .22 else 2 if lit < .60 else 3 if lit < .84 else 4
            edge = line and any((x+a, y+b) not in got and (x+a, y+b) in s.p for a, b in ((1,0),(-1,0),(0,1),(0,-1)))
            s.top[x, y] = 0 if edge else k
        for q in got: s.id[q] = s.n
        for q in got: s.p[q] = col[s.top[q]]
        return got
    def ball(s, cx, cy, rx, ry, col, rot=0, line=True):
        c, n = math.cos(rot), math.sin(rot); m = max(rx, ry)
        def f(x, y):
            dx, dy = x-cx, y-cy; u, v = (dx*c+dy*n)/rx, (-dx*n+dy*c)/ry
            return (u*c-v*n, u*n+v*c) if u*u+v*v <= 1 else None
        return s.shape((cx-m, cy-m, cx+m, cy+m), f, col, line)
    def limb(s, x1, y1, r1, x2, y2, r2, col, line=True):
        L = math.hypot(x2-x1, y2-y1) or 1e-6; m = max(r1, r2)
        def f(x, y):
            t = max(0, min(1, ((x-x1)*(x2-x1)+(y-y1)*(y2-y1))/L/L)); r = r1+(r2-r1)*t
            u, v = (x-x1-(x2-x1)*t)/r, (y-y1-(y2-y1)*t)/r
            return (u, v) if u*u+v*v <= 1 else None
        return s.shape((min(x1, x2)-m, min(y1, y2)-m, max(x1, x2)+m, max(y1, y2)+m), f, col, line)
    def spike(s, x, y, a, size, wide, col):
        """A horn or plate growing from x,y in direction a (degrees, 90 is up)."""
        s.limb(x, y, wide, x+math.cos(math.radians(a))*size, y-math.sin(math.radians(a))*size, .45, col)
    def dot(s, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < s.w and 0 <= y < s.h: s.p[x, y] = c
    def spots(s, area, col, share, seed, ox, oy):
        """Rough skin: single pixels one shade darker or lighter, fixed to the body."""
        for (x, y) in area:
            if s.p.get((x, y)) not in col: continue
            v = zlib.crc32(b'%d,%d,%d' % (x-round(ox), y-round(oy), seed)) % 1000 / 1000
            k = col.index(s.p[x, y])
            if v < share and k > 0: s.p[x, y] = col[k-1]
            elif v > 1-share/2 and 0 < k < 4: s.p[x, y] = col[k+1]
    def outline(s):
        add = {(x+a, y+b) for x, y in s.p for a, b in ((1,0),(-1,0),(0,1),(0,-1))} - set(s.p)
        for x, y in add:
            if 0 <= x < s.w and 0 <= y < s.h: s.p[x, y] = OUT
        return s

def png(path, pics):
    w = sum(p.w for p in pics); h = pics[0].h; rows = bytearray()
    for y in range(h):
        rows.append(0)
        for p in pics:
            for x in range(p.w): rows += bytes(p.p[x, y]+(255,)) if (x, y) in p.p else b'\0\0\0\0'
    ch = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))+ch(b'IDAT', zlib.compress(bytes(rows), 9))+ch(b'IEND', b''))

def leg(p, hip, foot, bend, r, col, claw=None, dark=False):
    """Two-part leg with the knee pushed sideways by bend."""
    mx, my = (hip[0]+foot[0])/2, (hip[1]+foot[1])/2
    dx, dy = foot[0]-hip[0], foot[1]-hip[1]; L = math.hypot(dx, dy) or 1
    k = (mx-dy/L*bend, my+dx/L*bend); c = [col[0]]+col[:4] if dark else col
    p.limb(*hip, r[0], *k, r[1], c); p.limb(*k, r[1], *foot, r[2], c)
    p.ball(foot[0]+r[2]*.5, foot[1], r[2]*1.35, r[2]*.8, c)
    if claw:
        for i in range(3): p.limb(foot[0]+r[2]*(.5+i*.45), foot[1]+.3, .9, foot[0]+r[2]*(.5+i*.45)+1.8, foot[1]+1.4, .5, claw, False)

# ---- Behemoth: 104 x 72, ground at y 68 ----
def behemoth(bob=0, legs=(0,0,0,0), lift=(0,0,0,0), rear=0, jaw=1, lean=0, glow=0, dead=False):
    p = Pic(104, 72); G = 66
    if dead:
        p.limb(20,60,5,10,66,4,FLESH); p.limb(62,60,6,84,65,4.5,FLESH)
        b = p.ball(42,56,29,12,FLESH); p.ball(44,63,20,5,BELLY)
        for i,x in enumerate((20,29,38,47,56)): p.spike(x,47+abs(i-2)*.9,112-i*4,7,3,BONE)
        p.spots(b,FLESH,.16,1,42,56)
        p.ball(72,60,10,7.5,FLESH); p.spike(75,55,60,9,2.4,BONE); p.limb(74,65,2.6,82,66,1.8,SORE)
        for x in (76,79,82): p.dot(x,64,BONE[4])
        p.dot(75,58,OUT); p.dot(76,58,OUT)
        return p.outline()
    sx, sy = 60+lean, 31+bob-rear                        # shoulders
    hx, hy = 25+lean*.3, 42+bob*.6                        # hips
    fx = lambda i, x: x+legs[i]
    # far side
    leg(p,(hx+5,hy+4),(fx(0,32),G-1-lift[0]),-4,(7,5,4),FLESH,BONE,True)
    leg(p,(sx+5,sy+6),(fx(1,72),G-1-lift[1]),5,(8.5,6.5,6),FLESH,BONE,True)
    # body
    a = p.limb(hx,hy,14,sx-6,sy+3,18,FLESH)
    p.limb(hx+6,hy+11,5,sx-4,sy+17,7,BELLY,False)
    p.spots(a,FLESH,.15,2,hx,hy)
    for i in range(6):                                    # plates along the spine
        t = i/5; x = hx-9+(sx-2-hx+9)*t; y = hy-9+(sy-15-hy+9)*t-math.sin(t*3.1)*4
        p.spike(x,y+3,128-i*9,8+math.sin(t*3.1)*6,3.6,BONE)
    for i,(u,v) in enumerate(((0,2),(3,5),(5,1),(8,4),(10,-1),(14,3),(17,0),(20,4))):  # glowing cracks
        x, y = hx+2+u*1.5, hy-3+v-u*.45
        p.dot(x,y,HOT[2+(i+glow)%3]); p.dot(x+1,y+(i%2),HOT[1+(i+glow)%3])
    # head, low between the shoulders
    nx, ny = sx+17, sy+5-rear*.4
    p.limb(sx+4,sy+2,12,nx-2,ny,10,FLESH)
    p.limb(nx-2,ny+6+jaw,5,nx+9,ny+7+jaw*1.5,3.4,FLESH)     # jaw
    if jaw > 2: p.ball(nx+4,ny+4+jaw*.6,5.5,jaw*.9,SORE)
    h = p.ball(nx+1,ny,10.5,8.5,FLESH); p.spots(h,FLESH,.12,3,nx,ny)
    p.limb(nx+3,ny+2,5,nx+10,ny+2.5,3.6,FLESH)
    for i in range(4):
        p.dot(nx+4+i*2.4,ny+6,BONE[4]); p.dot(nx+4+i*2.4,ny+7,BONE[3]); p.dot(nx+5+i*2.4,ny+5+jaw*1.6,BONE[4])
    p.spike(nx-3,ny-6,62,13,3,BONE); p.spike(nx+4,ny-6,42,11,2.6,BONE)
    for d,c in ((0,HOT[4]),(1,HOT[3]),(2,HOT[2])): p.dot(nx+4+d,ny-1,c)
    p.dot(nx+4,ny-2,OUT); p.dot(nx+5,ny-2,OUT); p.dot(nx+6,ny-2,OUT)
    # near side
    leg(p,(hx,hy+4),(fx(2,20),G+1-lift[2]),-5,(9.5,6.5,5),FLESH,BONE)
    leg(p,(sx-4,sy+5),(fx(3,58),G+1-lift[3]),6,(11.5,8,7.2),FLESH,BONE)
    p.spike(sx-9,sy-4,118,8,3.4,BONE); p.spike(sx-3,sy-6,84,9,3.4,BONE)
    return p.outline()

# ---- Brute: 76 x 56, ground at y 52 ----
def brute(bob=0, step=0, lift=(0,0), arm=(0,0), swing=0, jaw=1, lean=0, dead=False):
    p = Pic(76, 56); G = 50
    if dead:
        p.limb(16,46,4,6,50,3,GHOUL); b = p.ball(27,44,17,8,GHOUL); p.spots(b,GHOUL,.2,4,27,44)
        p.ball(24,40,7,3.5,SORE); p.limb(38,46,4,53,50,3.4,GHOUL); p.ball(46,45,7,6,GHOUL)
        p.dot(48,44,OUT); p.dot(49,44,OUT); p.dot(50,47,BONE[4]); p.dot(48,48,BONE[4])
        return p.outline()
    cx, cy = 28+lean, 24+bob; hx, hy = 24+lean*.4, 37+bob*.5
    leg(p,(hx+4,hy),(hx+7-step,G-1-lift[0]),-3,(5.5,4.2,3.4),GHOUL,None,True)
    hand = (cx+17+arm[0], min(G-2,cy+21+arm[1]))
    leg(p,(cx+7,cy-3),hand,5,(6,4.6,4.6),GHOUL,BONE,True)
    a = p.limb(hx,hy-1,9,cx,cy-3,13.5,GHOUL); p.spots(a,GHOUL,.2,5,cx,cy)
    p.limb(hx+5,hy-1,4,cx+7,cy+4,6,BELLY,False)
    for i in range(3): p.limb(cx+4,cy+1+i*3,.7,cx+11-i,cy+2+i*3,.7,[GHOUL[1]]*5,False)   # ribs
    s = p.ball(cx-7,cy-10,7.5,6,SORE); p.spots(s,SORE,.25,6,cx,cy)                          # tumour on the back
    for x,y in ((-10,-13),(-6,-13),(-8,-9),(-3,-11)): p.dot(cx+x,cy+y,HOT[4]); p.dot(cx+x+1,cy+y,HOT[3])
    nx, ny = cx+12, cy-8
    p.limb(cx+5,cy-5,8,nx,ny+1,5.5,GHOUL)
    p.limb(nx,ny+4+jaw,3.6,nx+5,ny+5+jaw*1.4,2.4,GHOUL)
    if jaw > 1.5: p.ball(nx+4,ny+3+jaw*.7,3,jaw*.8,SORE)
    h = p.ball(nx+1.5,ny-.5,7,6.5,GHOUL); p.spots(h,GHOUL,.15,7,nx,ny)
    for i in range(3): p.dot(nx+2.5+i*2,ny+4.4,BONE[4]); p.dot(nx+3+i*2,ny+4.6+jaw*1.3,BONE[3])
    for x in (3,4): p.dot(nx+x,ny-1,OUT); p.dot(nx+x,ny-2,OUT)
    p.dot(nx+4,ny-1,(255,214,90)); p.dot(nx+7,ny-1,(255,214,90)); p.dot(nx+7,ny-2,OUT)
    leg(p,(hx-2,hy),(hx-3+step,G+1-lift[1]),-3,(6.5,5,3.8),GHOUL,None)
    hand = (cx-1-arm[0]+swing*16, min(G,cy+23-arm[1]-abs(swing)*17))
    leg(p,(cx-5,cy-4),hand,6 if swing < .5 else -4,(8.5,6.2,6),GHOUL,BONE)
    p.ball(hand[0]-1,hand[1]-5,5.6,2.2,ramp('2a2d33 464b54 6b727e 949daa c3cad3'))           # broken shackle
    return p.outline()

# ---- Broodmother: 104 x 60, ground at y 56 ----
def brood(t=0, walk=False, bob=0, dead=False):
    p = Pic(104, 60); G = 55
    cx, cy = 58, 33+bob; ax, ay = 31, 27+bob*.7
    def spider_leg(i, near):
        side = (-1.5,-.55,.5,1.45)[i]; ph = t*2*math.pi+(i*math.pi/2)+(0 if near else math.pi)
        st = math.sin(ph)*4.5 if walk else 0; up = max(0,math.cos(ph))*5 if walk else 0
        hip = (cx+side*6-(0 if near else 1), cy+(3 if near else 0))
        knee = (cx+side*17+st*.5, cy-(17 if near else 20)-up*.4+abs(side)*3)
        foot = (cx+side*24+st+(0 if near else 3), G-(0 if near else 3)-up)
        c = CHITIN if near else [CHITIN[0]]+CHITIN[:4]
        p.limb(*hip,3.2,*knee,2.3,c); p.limb(*knee,2.5,*foot,1.0,c)
        p.ball(*knee,2.7,2.7,c); m = ((knee[0]*2+foot[0])/3,(knee[1]*2+foot[1])/3)
        p.ball(*m,1.9,1.4,SAC if near else [SAC[0]]*5,0,False)
    if dead:
        b = p.ball(34,43,24,13,CHITIN); p.spots(b,CHITIN,.15,8,34,43); p.ball(66,47,13,8,CHITIN)
        for i,(x,y) in enumerate(((22,37),(31,33),(41,35),(28,43),(38,44))): p.ball(x,y,4,3.4,SAC if i%2 else SORE)
        for i in range(5):
            x = 48+i*8; p.limb(x,46,2.4,x+(i-2)*3,31,2,CHITIN); p.limb(x+(i-2)*3,31,2,x+(i-2)*3+7,38+i,1,CHITIN)
        return p.outline()
    for i in range(4): spider_leg(i, False)
    b = p.ball(ax,ay,25,18.5,CHITIN,-.12); p.spots(b,CHITIN,.14,9,ax,ay)
    pulse = math.sin(t*2*math.pi)*.5
    for i,(x,y,r) in enumerate(((-15,-3,5),(-7,-10,5.4),(3,-11,5),(-5,1,6),(6,-1,5.2),(-14,7,4.2),(1,10,4.6),(13,-6,4))):
        e = p.ball(ax+x,ay+y,r+(pulse if i%2 else -pulse),r*.9,SAC)
        p.dot(ax+x+1,ay+y+1,SAC[0]); p.dot(ax+x,ay+y+1,SAC[0])                       # something inside
    p.ball(cx-7,cy-2,7,7,CHITIN); h = p.ball(cx+4,cy,13,10,CHITIN); p.spots(h,CHITIN,.12,10,cx,cy)
    p.limb(cx-2,cy-7,1.2,cx+9,cy-6,1,SORE,False)
    for i in range(4): spider_leg(i, True)
    fx = cx+14
    p.ball(fx-1,cy+3,6.5,6,CHITIN)
    for d in (0,4): p.limb(fx+d-1,cy+7,2.2,fx+d+1,cy+14,.8,SORE)
    for x,y in ((-3,0),(1,-1),(4,1),(-1,3),(3,4)): p.dot(fx+x,cy+y,(255,70,56)); p.dot(fx+x+1,cy+y,(190,24,34))
    p.dot(fx+1,cy-2,(255,190,170))
    return p.outline()

# ---- armoured men: drawn pixel by pixel, facing right, feet on the bottom row ----
JUG = """
.........oooo...........
.......oohhhhoo.........
......ohhHHHHhho........
......ohHHHHHHhoo.......
......ohhhoooooo........
......odhovvVVwo........
......oddhoooooo........
...ooooddhhhdddo........
..ohhhhodddddoohhoo.....
.ohHHHhhooooohHHHhho....
.ohHHhhdoppphhHHhhdo....
.odhhhddpPPPPphhhddo....
.oddddoopPrrPppddddo....
..oooomopPrrPppoooo.....
..ohhomopPPPPppomhho....
..odhooopPPPPppoohdo....
..oggoooppppppoooggo....
..oggo.obybbybbo.oggo...
...oo..odddoodddo.oo....
.......odddo.dddo.......
.......okkho.okkho......
.......okkkoookkkoo.....
.......ooooo.oooooo.....
""".strip('\n').split('\n')
WAR = """
...o......ooooo.........
...or...oohhhhhoo.......
...oo..ohhHHHHHhho......
....o.ohhHHooooHHoo.....
....ooohHHoeeEeewoo.....
....odohhHoooooooo......
....odhhhhhhHHhho.......
..ooooddhhhhhdddoooo....
.osohhhoddddddoohhhoso..
osohHHHhooooooohHHHhoso.
.oohHHHhhopppPohHHHhhoo.
.ohhHHhhdpPPPPPohHhhddo.
.odhhhdddpPccPPpohhdddo.
.oddddooopPccPPpooddddo.
..oooohmopPPPPPpomoooo..
..ohhhomopPPPPPpomhhho..
..odhhoooppPPPppoohhdo..
..ogggo.oppppppo.oggGo..
..ogggo.obybybybo.oggo..
...ooo.odddoodddo..oo...
.......ohhdo.ohhdo......
.......odddo.odddo......
.......okkkho.okkkho....
.......okkkkoookkkkoo...
.......oooooo.ooooooo...
""".strip('\n').split('\n')
def man(rows, pal, w, h, up=0, feet=(0,0), broken=False, dead=False):
    p = Pic(w, h); n = len(rows); cut = n-5; top = h-n
    cells = {}
    for y,row in enumerate(rows):
        for x,c in enumerate(row):
            if c == '.': continue
            if y < cut: q = (x+2, y+top+up)
            else:                                     # the two boots move on their own
                left = x < (12 if n < 24 else 13); q = (x+2, y+top-feet[0 if left else 1])
                if y == cut and up: cells.setdefault((x+2,y+top+up), c)
            cells[q] = c
    for (x,y),c in cells.items():
        if broken and c in 'pPr' and zlib.crc32(b'%d,%d' % (x,y-up)) % 100 < 46: c = 'x' if (x+y) % 3 else 'o'
        if broken and c in 'hH' and zlib.crc32(b'%d,%d' % (y-up,x)) % 100 < 22: c = 'd'
        if (x,y) and 0 <= x < w and 0 <= y < h: p.p[x,y] = pal[c]
    if dead:                                          # on the back, rotated a quarter turn
        q = Pic(w, h); xs = [k[0] for k in p.p]; mid = (min(xs)+max(xs))//2
        for (x,y),c in p.p.items():
            X, Y = w-1-(y-top)-max(0,(w-n)//2), h-1-int((max(xs)-x)*.62)
            if 0 <= X < w and 0 <= Y < h: q.p[X,Y] = tuple(int(v*.8) for v in c)
        return q
    return p
hexpal = lambda s: {a.split(':')[0]: ramp(a.split(':')[1])[0] for a in s.split()}
JPAL = hexpal('o:08070a h:55594a H:7b8067 d:363a31 p:6a5134 P:8f7046 r:b03a2c v:d8621e V:ffa637 w:fff0b0 m:3c3f45 g:2b2a2e b:3b3024 y:c9a13c k:1c1a1e x:2a2320')
WPAL = hexpal('o:08070a h:3d4552 H:667385 d:262b35 p:333947 P:525c70 c:c22f35 e:c22f35 E:ff5a4a w:ffd0c0 s:a9b2bd m:4d535d g:22242b G:3a3d47 b:4a3a26 y:d6b04a k:15151a r:e8402f x:6b3326')

# ---- the gun the two men carry: grip at 9,6 ----
def gun(kind):
    rows = ("""
......................ooooo...
ooooo...oooooo.oooooooosssso..
okkkooooommmmoosSSSSSSSSSSSSoo
okkkkkkommMMmmosssssssssssssSo
okkkooooommmmmoSSSSSSSSSSSSSoo
ooooo..ooommmooosssssssssssoo.
.......okoogggoooooooooooooo..
.......ooooyyyo...............
..........ogggo...............
..........ooooo...............""" if kind == 'war' else """
.........ooo..................
oooooo.oomMmooooooooooooo.....
okkkkooommMMmmomsssssssssoooo.
okkkkkkmmmmmmmoSSSSSSSSSSSSSSo
okkkoooommmmmmoooooooooooooooo
ooooo..okoggggo...oso.........
.......okogyygo...o.o.........
.......oooggggo...............
.........ooooo................""").strip('\n').split('\n')
    pal = hexpal('o:08070a k:2b2622 m:3a3d44 M:5c616b s:4a4e57 S:7d8490 g:4a4a34 y:c9a13c'); p = Pic(32, 12)
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            if c != '.': p.p[x+1,y+1] = pal[c]
    return p

S = math.sin; tau = 2*math.pi
def walk4(i, n=6, a=7, up=5):
    """Four legs, two and two."""
    ph = [i/n*tau, i/n*tau+math.pi, i/n*tau+math.pi, i/n*tau]
    return [math.cos(v)*a for v in ph], [max(0,-S(v))*up for v in ph]
def poses():
    r = {}
    r['behemoth_idle'] = [behemoth(bob=b,glow=i) for i,b in enumerate((0,1,1.6,1))]
    r['behemoth_move'] = []
    for i in range(6):
        l,u = walk4(i); r['behemoth_move'].append(behemoth(bob=-abs(S(i/6*tau))*2.2+1,legs=l,lift=u,glow=i,lean=1,jaw=1.5))
    r['behemoth_attack'] = [behemoth(bob=2,lean=-3,jaw=1), behemoth(rear=6,bob=0,lean=1,lift=(0,14,0,18),legs=(0,5,0,6),jaw=3.5,glow=1),
        behemoth(rear=8,bob=0,lean=3,lift=(0,18,0,24),legs=(0,8,0,10),jaw=5,glow=2), behemoth(rear=1,bob=2,lean=5,legs=(0,7,0,9),jaw=5,glow=1), behemoth(bob=3,lean=4,legs=(0,5,0,6),jaw=3)]
    r['behemoth_roar'] = [behemoth(bob=1,jaw=2+i*1.2,rear=i,glow=i) for i in range(4)]
    r['behemoth_roar2'] = [behemoth(rear=4,jaw=5.5,glow=1), behemoth(rear=5,bob=1,jaw=6.2,lean=1,glow=2)]
    r['behemoth_dead'] = [behemoth(dead=True)]
    r['brute_idle'] = [brute(bob=b,jaw=1+b*.3) for b in (0,.6,1.4,.7)]
    r['brute_move'] = [brute(bob=-abs(S(i/6*tau))*2+1,step=math.cos(i/6*tau)*6,lift=(max(0,S(i/6*tau))*4,max(0,-S(i/6*tau))*4),arm=(math.cos(i/6*tau)*5,-abs(S(i/6*tau))*3),lean=1,jaw=1.6) for i in range(6)]
    r['brute_attack'] = [brute(bob=1,lean=-2,swing=0,jaw=1), brute(lean=-3,swing=.5,jaw=2.4), brute(lean=0,swing=1.1,jaw=3.2,arm=(3,-10)), brute(lean=4,swing=1.7,jaw=3.2,arm=(4,-4),bob=1), brute(lean=4,swing=1.3,jaw=2,bob=2)]
    r['brute_roar'] = [brute(jaw=1.5+i*.8,arm=(i,-i*2)) for i in range(4)]
    r['brute_roar2'] = [brute(jaw=4.2,arm=(4,-7),lean=1), brute(jaw=4.8,arm=(5,-8),lean=1,bob=1)]
    r['brute_dead'] = [brute(dead=True)]
    r['brood_idle'] = [brood(0), brood(.5,bob=1.4)]
    r['brood_move'] = [brood(i/6,True,-abs(S(i/6*tau))*1.4) for i in range(6)]
    r['brood_dead'] = [brood(dead=True)]
    mv = ((0,(0,0)),(-1,(2,0)),(-1,(0,2)))
    for n,rows,pal,w,h in (('jugg',JUG,JPAL,28,28),('warden',WAR,WPAL,28,28)):
        r[n+'_idle'] = [man(rows,pal,w,h), man(rows,pal,w,h,up=1)]
        r[n+'_move'] = [man(rows,pal,w,h,u,f) for u,f in mv]
        r[n+'_dead'] = [man(rows,pal,w,h,dead=True)]
    r['wardenb_idle'] = [man(WAR,WPAL,28,28,broken=True), man(WAR,WPAL,28,28,up=1,broken=True)]
    r['wardenb_move'] = [man(WAR,WPAL,28,28,u,f,True) for u,f in mv]
    r['jugg_gun'] = [gun('jug')]; r['warden_gun'] = [gun('war')]
    return r

if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); P = poses()
    for n,fs in P.items(): png(os.path.join(sys.argv[1], n+'.png'), fs)
    if len(sys.argv) > 2:
        from PIL import Image
        Z = 4; rows = []
        for n in P:
            im = Image.open(os.path.join(sys.argv[1], n+'.png')); rows.append(im.resize((im.width*Z, im.height*Z), 0))
        # two columns
        big = Image.new('RGB', (max(i.width for i in rows)+8, sum(i.height+6 for i in rows)), (92,106,78)); y = 0
        for i in rows: big.paste(i, (4,y), i); y += i.height+6
        big.save(sys.argv[2])
