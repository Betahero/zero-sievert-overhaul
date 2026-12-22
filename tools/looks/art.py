"""Reads the hand-drawn grids and relights the game's own part sprites in the same style."""
import os
from PIL import Image
PAL={'#':'0b0d10','K':'171a1e','a':'22272c','c':'2f373d','b':'47535c','e':'627380','h':'94a0a3',
'k':'431810','j':'5e2614','i':'7a3a1b','o':'9a4f24','O':'b8682f','p':'4a1f16','q':'7a3420','r':'a04f2c',
'P':'6d4650','M':'573540','m':'40262d','n':'2a1a20','B':'47535c','s':'4a3d30','t':'816649','u':'a38762','v':'c4a87c','1':'1f3119','2':'34502a','3':'4d6b38','4':'6c8a4c',
'5':'2b3320','6':'434f2e','7':'5a683c','8':'74834e','y':'d0a62c','w':'e8941c','R':'d23c3c','g':'3fd04a','G':'58b9c9','W':'dfe8e8'}
def rgba(h): return tuple(int(h[i:i+2],16) for i in(0,2,4))+(255,)
RGB={k:rgba(v) for k,v in PAL.items()}
SWAP={'TAN':'e:v,b:v,c:u,a:t,K:s,O:v,o:u,i:u,j:t,k:s','OD':'e:8,b:8,c:7,a:6,K:5','BLACK':'O:b,o:c,i:c,j:a,k:K,a:K','PLUM':'O:P,o:M,i:M,j:m,k:n',
'STEEL':'4:b,3:c,2:a,1:K','AUGTAN':'4:v,3:u,2:t,1:s','BAKE':'O:r,o:q,i:q,j:p,k:p,e:r,b:r,c:q,a:p'}
def grids(path):
    d={};alias={};cur=None
    for l in open(path):
        l=l.rstrip('\n')
        if l.startswith('@') and '=' in l:
            n,_,src,sw=l[1:].split();alias[n]=(src,sw);cur=None
        elif l.startswith('@'):
            n,p=(l[1:].split()+['0,0'])[:2];cur=(tuple(map(int,p.split(','))),[]);d[n]=cur
        elif cur is not None and l.strip(): cur[1].append(l)
    for n,(src,sw) in alias.items():
        p,rows=d[src];t=str.maketrans(dict(x.split(':') for x in SWAP[sw].split(',')));d[n]=(p,[r.translate(t) for r in rows])
    return d
def paint(size,g):
    (x,y),rows=g;S=Image.new('RGBA',size)
    for dy,r in enumerate(rows):
        for dx,c in enumerate(r):
            if c!='.':
                assert 0<=x+dx<size[0] and 0<=y+dy<size[1],('outside',size,x+dx,y+dy,r)
                S.putpixel((x+dx,y+dy),RGB[c])
    return S
# material ramps, dark to light. Every colour of the original art belongs to one of them.
RAMP={'steel':['0b0d10','171a1e','22272c','2f373d','47535c','627380','94a0a3'],
'wood':['431810','5e2614','7a3a1b','9a4f24','b8682f'],
'bake':['4a1f16','6b2c1c','8a3f22','a85a30'],
'plum':['2a1a20','40262d','573540','6d4650'],
'tan':['2e2720','4a3d30','665039','816649','a38762','c4a87c'],
'od':['1c2214','2b3320','434f2e','5a683c','74834e'],
'aug':['1f3119','34502a','4d6b38','6c8a4c'],
'ghil':['1b160d','33291a','574324','7d6236','a3854b']}
MAP={'000000':('steel',0),'171a1e':('steel',1),'22272c':('steel',2),'2f373d':('steel',3),'47535c':('steel',4),'627380':('steel',5),'94a0a3':('steel',6),'b0c0c2':('steel',6),
'511b12':('wood',1),'5e2614':('wood',2),'6d361a':('wood',3),'834d1f':('wood',4),
'5f2924':('wood',0),'8b340f':('wood',2),'a44712':('wood',3),'ba5b14':('wood',4),
'1d151a':('plum',0),'412432':('plum',0),'582c2f':('plum',1),'673433':('plum',2),'79413c':('plum',3),
'1c1717':('tan',0),'322b28':('tan',1),'63513d':('tan',2),'896f54':('tan',3),'a08662':('tan',4),'b2976d':('tan',5),
'152520':('od',0),'264236':('od',1),'335949':('od',2),'437457':('od',3),
'132312':('aug',0),'1e341b':('aug',0),'2a4222':('aug',1),'39542b':('aug',2),'54703a':('aug',3),
'191308':('ghil',0),'2d220e':('ghil',1),'563e1b':('ghil',2),'957030':('ghil',3),'ab9037':('ghil',4)}
def restyle(im,remap=None):
    """Same outline and details, new materials, light from above."""
    w,h=im.size;px=im.load();out=Image.new('RGBA',im.size);o=out.load()
    solid=lambda x,y:0<=x<w and 0<=y<h and px[x,y][3]>0
    for x in range(w):
        y=0
        while y<h:
            if not solid(x,y): y+=1;continue
            y0=y
            while solid(x,y): y+=1
            n=y-y0
            for i in range(n):
                p=px[x,y0+i];m=MAP.get('%02x%02x%02x'%p[:3])
                if not m: o[x,y0+i]=p;continue
                f,l=m;f=(remap or {}).get(f,f);r=RAMP[f];l=min(l,len(r)-1)
                hole=f=='steel' and l==0 or (n>3 and 0<i<n-1 and l<=1 and f!='ghil')
                if not hole and f!='ghil':
                    top=len(r)-(3 if f=='steel' else 1)
                    if i==0: l=max(l,min(l+1,top)) if n>1 else l
                    elif i==1 and n>=5: l=min(l+1,len(r)-2)
                    elif i==n-1 and n>2: l=max(l-1,1 if f!='steel' else 2) if l>1 else l
                o[x,y0+i]=rgba(r[l])
    return out

def part(size,origin,g):
    """In-hand part: may reach past the original picture; returns image and new origin."""
    (x,y),rows=g;w=max(map(len,rows));h=len(rows)
    x0,y0=min(0,x),min(0,y);W,H=max(size[0],x+w)-x0,max(size[1],y+h)-y0
    return paint((W,H),((x-x0,y-y0),rows)),(origin[0]-x0,origin[1]-y0)
def icon(size,g):
    rows=g[1];w=max(map(len,rows));h=len(rows)
    return paint(size,(((size[0]-w)//2,(size[1]-h)//2),rows))

def scale2x(im):
    w,h=im.size;p=im.load();o=Image.new('RGBA',(w*2,h*2));q=o.load()
    g=lambda x,y:p[x,y] if 0<=x<w and 0<=y<h and p[x,y][3] else (0,0,0,0)
    for y in range(h):
        for x in range(w):
            e,a,b,c,d=g(x,y),g(x,y-1),g(x+1,y),g(x-1,y),g(x,y+1)
            r=[e]*4
            if c==a and c!=d and a!=b:r[0]=a
            if a==b and a!=c and b!=d:r[1]=b
            if d==c and d!=b and c!=a:r[2]=c
            if b==d and b!=a and d!=c:r[3]=d
            for i in range(4):q[x*2+i%2,y*2+i//2]=r[i]
    return o

def squash(im,w,h):
    """Drops a middle column or row that repeats its neighbour most, until the picture fits."""
    def cut(im):
        W,H=im.size;p=im.load()
        c=min(range(2,W-2),key=lambda x:(sum(p[x,y]!=p[x+1,y] for y in range(H)),abs(x-W/2)))
        o=Image.new('RGBA',(W-1,H));o.paste(im.crop((0,0,c,H)),(0,0));o.paste(im.crop((c+1,0,W,H)),(c,0));return o
    while im.width>w: im=cut(im)
    while im.height>h: im=cut(im.transpose(Image.TRANSPOSE)).transpose(Image.TRANSPOSE)
    return im
