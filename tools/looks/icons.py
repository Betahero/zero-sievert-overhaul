"""Inventory pictures of the attachments, about twice the in-hand size. Each entry returns text rows."""
R={'st':'ebcaK','lt':'heebc','tan':'vvuts','od':'88765','aug':'44321','wood':'OOoij','bake':'rrqqp','plum':'PPMmn'}
def blank(w,h): return [['.']*w for _ in range(h)]
def rows(g): return [''.join(r) for r in g]
def hgv(w,h,m='st',top=1,bot=0,slots=(3,1),lines=1,taper=0,lip=0):
    """Handguard: rail teeth, vent slots (length, gap), rows of slots, tapered nose, rear collar."""
    H,L,M,D,K=R[m];T=h+(1 if top else 0)+(1 if bot else 0);g=blank(w,T);y0=1 if top else 0
    for x in range(w):
        cut=max(0,x-(w-1-taper)) if taper else 0
        if top and x%2==0 and x<w-taper: g[0][x]=L
        for y in range(h):
            if y>=h-cut: continue
            g[y0+y][x]=H if y==1 and h>4 else L if y==0 else D if y>=h-1-cut else M
        if bot and x%2==0 and 0<x<w-taper: g[T-1][x]=D
    s,p=slots
    if s:
        ys=[y0+h//2] if lines==1 else [y0+2,y0+h-3]
        for yy in ys:
            x=lip+2
            while x+s<=w-2-taper:
                for i in range(s): g[yy][x+i]=K
                if h>5 and lines==1:
                    for i in range(s): g[yy+1][x+i]=D
                x+=s+p
    for y in range(h):
        for x in range(lip): g[y0+y][x]=D if x==lip-1 else M if y else L
        if g[y0+y][w-1]!='.': g[y0+y][w-1]=D
    return rows(g)
def cyl(w,h,m='st',neck=0,bands=(),cuts=(),cap=None,knurl=0,flats=0):
    """Suppressor or barrel piece lit from above."""
    H,L,M,D,K=R[m];g=blank(w,h)
    for x in range(w):
        for y in range(h):
            if x<neck and (y==0 or y==h-1): continue
            c=L if y==0 or (x<neck and y==1) else H if y==1 and not flats else D if y>=h-2 else M
            if knurl and 0<y<h-1 and (x+y)%2 and x<neck+knurl: c=D
            if flats and y==h//2: c=L
            g[y][x]=c
    for b in bands:
        for y in range(h): g[y][b]=K if y else D
    for a,b in cuts:
        for x in range(a,b):
            for y in range(2,h-2): g[y][x]=K
    for y in range(h):
        if g[y][w-1]!='.': g[y][w-1]=cap or D
    return rows(g)
def mag(w,h,curve=0,style='v',m='st',win=None,round_='y',base=1,lean=0):
    """Box magazine. v = pressed grooves, h = steel ribs, p = polymer ribs, w = waffle, n = plain."""
    H,L,M,D,K=R[m];sh=lambda y:round(curve*(y/(h-1))**1.7+lean*y/(h-1));W=w+abs(sh(h-1))+1;g=blank(W+1,h+2)
    for x in range(1,w-1): g[0][x]='y' if x<w-3 else 'r'
    g[1][0]=g[1][w-1]=M
    for x in range(1,w-1): g[1][x]='y' if x<w-2 else 'r'
    for y in range(h):
        o=sh(y)
        for x in range(w):
            c=H if x==1 else L if x in(0,2) else D if x>=w-1 else M
            if style=='v' and x in(w//2,w//2+2) and 1<y<h-2: c=D
            if style=='h' and 2<y<h-2 and y%4==3 and x>1: c=L if x<w-1 else M
            if style=='h' and 2<y<h-2 and y%4==0 and x>1: c=D
            if style=='p' and y>h//3 and y%3==0 and 0<x<w-1: c=D
            if style=='p' and y>h//3 and y%3==1 and 1<x<w-2: c=L
            if style=='w' and 1<y<h-2 and 0<x<w-1: c=M if (x+y)%2 else L
            if style=='x' and 1<y<h-2 and 0<x<w-1: c=D if (y%4==0 or x%4==3) else M if x>2 else L
            if win and x==w//2 and 2<y<h-3 and y%2: c='y'
            if base and y>=h-2: c=D if y==h-1 else L if x<2 else M
            g[y+2][x+o]=c
    if base:
        o=sh(h-1);g[h+1][min(W,w+o)]=D
    n=max(len(''.join(r).rstrip('.')) for r in g)
    return [''.join(r)[:n] for r in g]
def drum(r,m='st',neck=6,nh=5,kind='ring'):
    import math
    H,L,M,D,K=R[m];d=2*r+1;g=blank(d,d+nh);cy=nh+r
    for y in range(nh+2):
        for i in range(neck):
            x=r-neck//2+i;g[y][x]=('y' if i<neck-2 else 'r') if y==0 and 0<i<neck-1 else H if i==1 else L if i==0 else D if i==neck-1 else M
    for y in range(d):
        for x in range(d):
            q=math.hypot(x-r,y-r)
            if q>r+.35: continue
            c=M
            if q>r-.7: c=L if y<r else D
            elif q>r-1.7: c=H if y<r*.7 else M
            elif kind=='ring': c=D if int(q)%3==1 else M
            elif kind=='spoke': c=D if x==r or y==r or abs(abs(x-r)-abs(y-r))<1 else M
            elif kind=='grid': c=K if (x%4 in(1,2) and y%4 in(1,2)) else M
            if q<1.5: c=L if kind!='holes' else K
            g[nh+y][x]=c
    if isinstance(kind,int):
        for i in range(kind):
            a=2*math.pi*i/kind;x=round(r+(r-3)*math.sin(a));y=round(r-(r-3)*math.cos(a));g[nh+y][x]=K
            if nh+y+1<d+nh: g[nh+y+1][x]=K
    return rows(g)
def grip(w,h,lean,style='n',m='st',tang=0):
    """Pistol grip leaning back, with tang, grooves or checkering."""
    H,L,M,D,K=R[m];g=blank(w+lean+1,h)
    for y in range(h):
        o=lean-round(lean*y/(h-1))
        for x in range(w):
            c=L if x==0 else H if x==1 else D if x>=w-1 else M
            if style=='c' and 2<y<h-2 and 1<x<w-1 and (x+y)%2: c=D
            if style=='l' and y>2 and y%3==0 and 1<x<w-1: c=D
            if style=='f' and x==w-1 and y%3==2: c='.'
            if y==h-1: c=D
            if y==0: c=L
            g[y][x+o]=c
    if tang:
        for i in range(tang):
            x=lean-1-i
            if x>=0: g[0][x]=L;g[1][x]=M if i<tang-1 else '.'
    return rows(g)
def scope(w,h,turret,obj=5,eye=4,lens='G',m='st',feet=(6,17),tube=2,back=None):
    """Rifle scope: eyepiece, tube, turret, objective, two rings."""
    H,L,M,D,K=R[m];g=blank(w,h+4);y0=2
    for x in range(w):
        t=0 if x<eye or x>=w-obj else tube//2
        for y in range(t,h-t):
            i=y-t;n=h-2*t;g[y0+y][x]=L if i==0 else H if i==1 and n>4 else D if i>=n-1 else M
    for x in range(turret,turret+4):
        g[0][x]=L;g[1][x]=M if x<turret+3 else D
        g[y0+tube//2][x]=M
    for f in feet:
        for x in range(f,f+3):
            for y in range(h-tube//2-1,h+1): g[y0+y][x]=L if x==f else D
        for x in range(f-1,f+4): g[y0+h+1][x]=D
    for y in range(1,h-1): g[y0+y][w-1]=lens;g[y0+y][0]=back or D
    return rows(g)
I={}
def I_(n,r): I['mod_'+n+'_i']=(None,r)
def var(n,src,f):  I_(n,f)
# magazines -------------------------------------------------------------
for n,a in {
'9a91_magazine_20':dict(w=6,h=18,style='v'),'aa12_magazine_1':dict(w=9,h=13,style='v'),'aa12_magazine_2':dict(w=9,h=21,style='v'),
'ak101_magazine_standard':dict(w=8,h=19,curve=2,style='n'),'ak101_magazine_tactical':dict(w=8,h=19,curve=2,style='p'),
'ak74_magazine_pmag':dict(w=7,h=17,curve=5,style='p'),'ak74_magazine_s_2':dict(w=7,h=17,curve=5,style='h'),
'ak74_magazine_s_3':dict(w=7,h=17,curve=5,style='n'),'ak74_magazine_y':dict(w=7,h=17,curve=5,style='p',m='tan'),
'ak74_magazine_60':dict(w=8,h=18,curve=5,style='v'),
'ar15_magazine_30':dict(w=8,h=20,curve=2,style='v'),'ar15_magazine_30_2':dict(w=8,h=20,curve=2,style='p',m='tan'),
'ar15_magazine_40_tan':dict(w=8,h=25,curve=3,style='p',m='tan'),'ar15_magazine_60':dict(w=11,h=20,curve=1,style='v'),
'ar15_magazine_cell':dict(w=8,h=22,curve=2,style='p',win=1),'ar15_magazine_pmag':dict(w=8,h=20,curve=2,style='p'),
'ar15_magazine_pmag_green':dict(w=8,h=20,curve=2,style='p',m='od'),'ar15_magazine_smoke':dict(w=8,h=20,curve=2,style='n',m='lt',win=1),
'ash12_magazine_10':dict(w=9,h=9,curve=1,style='h'),'ash12_magazine_20':dict(w=9,h=16,curve=2,style='h'),
'aug_magazine_30':dict(w=7,h=18,curve=4,style='v'),'aug_magazine_30_desert':dict(w=7,h=18,curve=4,style='v',m='tan'),
'aug_magazine_60':dict(w=7,h=22,curve=5,style='v'),'dvl_magazine_1':dict(w=11,h=6,style='n'),'dvl_magazine_2':dict(w=11,h=10,style='h'),
'famas_mag_20':dict(w=8,h=13,style='v'),'famas_mag_30':dict(w=8,h=19,style='v'),'famas_mag_60':dict(w=12,h=20,style='v'),
'groza_magazine_20':dict(w=8,h=14,curve=3,style='h'),'groza_magazine_30':dict(w=7,h=18,curve=5,style='h'),
'm1a_magazine_1':dict(w=9,h=16,style='v'),'m1a_magazine_30':dict(w=9,h=23,style='v'),
'm82_magazine_10':dict(w=18,h=16,style='x'),'m82_magazine_5':dict(w=18,h=10,style='x'),
'mp5_magazine_1':dict(w=6,h=12,curve=1,style='v'),'mp5_magazine_2':dict(w=6,h=21,curve=4,style='v'),
'mp9_magazine_20':dict(w=5,h=9,style='n'),'mp9_magazine_30':dict(w=5,h=15,style='h'),'mp9_magazine_40':dict(w=5,h=22,style='h'),
'pp91_magazine_1':dict(w=5,h=9,style='n'),'pp91_magazine_2':dict(w=5,h=17,style='h'),'ppsh_magazine_1':dict(w=8,h=23,curve=5,style='h'),
'r700_magazine_1':dict(w=12,h=6,style='n'),'r700_magazine_2':dict(w=12,h=11,style='h'),
'saiga_12_magazine10':dict(w=9,h=32,curve=6,style='p'),'saiga_12_magazine5':dict(w=9,h=18,curve=4,style='p'),
'sks_magazine_10':dict(w=9,h=6,style='n'),'sks_magazine_20':dict(w=8,h=15,curve=3,style='h'),'sks_magazine_35':dict(w=7,h=25,curve=7,style='h'),
'sv98_magazine10':dict(w=10,h=10,style='v'),'sv98_magazine5':dict(w=10,h=5,style='n'),
'svd_magazine_1':dict(w=10,h=11,curve=1,style='x'),'svd_magazine_2':dict(w=10,h=17,curve=3,style='x'),
'svt_magazine_10':dict(w=10,h=10,curve=1,style='h'),'svt_magazine_15':dict(w=10,h=16,curve=2,style='h'),
'val_magazine_1':dict(w=8,h=16,curve=3,style='w',m='bake'),'val_magazine_2':dict(w=7,h=22,curve=5,style='h'),
'val_magazine_3':dict(w=8,h=9,curve=1,style='w',m='bake'),'val_magazine_30_poly':dict(w=7,h=22,curve=5,style='p'),
'vector_magazine_1':dict(w=6,h=18,style='h',lean=2)}.items(): I_(n,mag(**a))
I_('aa12_magazine_3',drum(9,neck=8,nh=6,kind='ring'));I_('m1a_magazine_50',drum(8,neck=7,nh=5,kind='grid'))
I_('ppsh_magazine_2',drum(11,neck=7,nh=3,kind='ring'));I_('protecta_magazine12',drum(10,neck=0,nh=0,kind=12));I_('protecta_magazine6',drum(10,neck=0,nh=0,kind=6))
I_('rpk_magazine',drum(10,neck=7,nh=5,kind='spoke'));I_('saiga_12_magazine20',drum(9,neck=8,nh=5,kind='spoke'));I_('vector_magazine_2',drum(8,neck=5,nh=8,kind='spoke'))
b=mag(8,10,2,'h');I_('groza_magazine_50',[r.ljust(16,'.') for r in b[:-4]]+['.'+r for r in drum(7,neck=0,nh=0,kind='ring')])
# handguards ------------------------------------------------------------
for n,a in {
'9a91_handguard_rail':dict(w=14,h=8,bot=1,slots=(2,1)),'adar_handguard_wooden':dict(w=21,h=6,m='wood',top=0,slots=(4,2)),
'ak74_handguard_2_b':dict(w=24,h=8,top=0,slots=(4,2),taper=4,lip=2),'ak74_handguard_2_y':dict(w=24,h=8,m='tan',top=0,slots=(4,2),taper=4,lip=2),
'ak74_handguard_moe_grey':dict(w=24,h=8,m='lt',top=0,slots=(4,2),taper=4,lip=2),
'ak74_handguard_3':dict(w=41,h=8,top=0,slots=(4,2),taper=4,lip=2),'ak74_handguard_zhukov_desert':dict(w=41,h=8,m='tan',top=0,slots=(4,2),taper=4,lip=2),
'ak74_handguard_aggressor':dict(w=38,h=7,slots=(1,1),lines=2,lip=4),'ak74_handguard_hexagon':dict(w=40,h=8,slots=(2,2),lines=2,lip=2),
'ak74u_handguard_2':dict(w=22,h=6,top=0,slots=(3,2),lip=1),
'ar15_handguard_2':dict(w=39,h=7,bot=1,slots=(1,1)),'ar15_handguard_3':dict(w=22,h=7,bot=1,slots=(2,2),m='tan'),
'ar15_handguard_black':dict(w=22,h=7,bot=1,slots=(2,2)),'ar15_handguard_green':dict(w=22,h=7,bot=1,slots=(2,2),m='od'),
'ar15_handguard_4':dict(w=34,h=8,top=0,slots=(4,2),lip=2),'ar15_handguard_kac':dict(w=38,h=6,bot=1,slots=(1,2)),
'ar15_handguard_mlok':dict(w=40,h=7,slots=(5,2),lip=3),'ar15_handguard_qd_rail':dict(w=34,h=6,bot=1,m='lt',slots=(3,2)),
'ar15_handguard_smr':dict(w=34,h=8,m='tan',slots=(3,2),lines=1,taper=3),
'aug_handguard':dict(w=12,h=6,bot=1,slots=(1,1)),'fn2000_handguard_tactical':dict(w=10,h=8,bot=1,slots=(2,1)),
'g36_handguard_1':dict(w=24,h=9,top=0,slots=(3,2),taper=4,lip=3),'g36_handguard_1_desert':dict(w=24,h=9,m='tan',top=0,slots=(3,2),taper=4,lip=3),
'g36_handguard_2':dict(w=40,h=9,top=0,slots=(3,2),taper=4,lip=3),'g36_handguard_2_desert':dict(w=40,h=9,m='tan',top=0,slots=(3,2),taper=4,lip=3),
'hunt12_handguard_rail':dict(w=27,h=6,bot=1,top=0,slots=(4,2)),'mp5_handguard_1':dict(w=20,h=8,top=0,slots=(1,1),taper=3,lip=1),
'mp5_handguard_2':dict(w=18,h=7,bot=1,slots=(2,1)),'rpk_handguard_1':dict(w=22,h=8,bot=1,slots=(3,1)),
'saiga_12_handguard_1':dict(w=18,h=7,top=0,slots=(3,1),taper=2),'saiga_12_handguard_2':dict(w=21,h=7,bot=1,slots=(2,1)),
'saiga_12_handguard_3':dict(w=36,h=8,m='lt',top=0,slots=(5,2),lines=2),'saiga_12_handguard_4':dict(w=36,h=7,bot=1,slots=(4,2)),
'scar_handguard_1':dict(w=21,h=7,m='tan',slots=(2,1)),'scar_handguard_2':dict(w=41,h=7,m='tan',slots=(4,2)),
'sks_handguard_1':dict(w=21,h=6,slots=(2,1)),'svd_handguard_1':dict(w=24,h=7,m='wood',top=0,slots=(4,2),taper=1,lip=1),
'svd_handguard_2':dict(w=24,h=7,top=0,slots=(4,2),taper=1,lip=1),'svd_handguard_3':dict(w=42,h=6,slots=(4,2),lip=3),
'tapco_handguard_1':dict(w=19,h=8,top=0,slots=(3,2),taper=2),'tapco_handguard_2':dict(w=38,h=8,top=0,slots=(4,2),taper=2),
'val_handguard_1':dict(w=20,h=6,slots=(1,1)),'val_heavy_handguard_rail':dict(w=41,h=7,bot=1,slots=(5,2)),'val_heavy_handguard_tactical':dict(w=41,h=9,top=0,slots=(2,2),lines=2)}.items(): I_(n,hgv(**a))
for s,m in(('1','plum'),('2','wood'),('3','st')):
    u=hgv(12,4,m,top=0,slots=(0,1));l=hgv(18,5,m,top=0,slots=(0,1))
    I_('ak74_handguard_s_'+s,['cc'+r+'cb' for r in u[:3]]+['a'*18]+l)
I_('ak74u_handguard_1',['c'+r+'c' for r in hgv(14,3,'wood',top=0,slots=(0,1))]+['a'*16]+hgv(16,4,'wood',top=0,slots=(0,1)))
gr=['.....jjjjjjj','.....OoiiJ'.replace('J','j'),'....Oooij','....Ooij','...Oooij','...Ooij','..ooij']
for n,t in(('ak_wooden_grip',['cc'+'O'*11+'cb','cc'+'o'*11+'ca']),('ak_wooden_grip_rail',['b.'*7+'b','b'*15])):
    I_(n,t+['a'*15]+hgv(15,3,'wood',top=0,slots=(0,1))+gr)
I_('ar15_handguard_1',['..'+'b'*16+'..','b'+'e'*17+'bc','c'+'cK'*8+'ccc','c'*20,'c'+'cK'*8+'ccc','ca'+'a'*16+'aa','..'+'a'*15])
for n,w in(('famas_handguard_1',25),('protecta_handguard',28),('spas_handguard',19),('svt_handguard',22),('pistol_50bmg_handguard',13),('groza_handguard_1',14),('mp153_handguard_1',22),('pp91_handguard',5),('p90_handguard',7)):
    I_(n,[('b.'*30)[:w],'b'*w,('cK'*30)[:w],'a'*w])
x=I['mod_groza_handguard_1_i'][1];I_('groza_handguard_2',x+['....cccc......','....acca......']+x[::-1])
I_('famas_handguard_2',['.'*26+'bbbbbbbbbbbb..','.'*25+'beeeeeeeeeeeec.','.'*25+'cKcKcKcKcKcKcc.','.'*25+'cccccccccccccc.','.'*25+'cKcKcKcKcKcKca.','b.'*12+'.ccccccccccccaa.','b'*25+'aaaaaaaaaaaaa..','cK'*12+'c','a'*25])
I_('aug_def_handguard',['bbbbbb','ccccca','aaaa..','.aa...'])
I_('fn2000_handguard',['b.......','cb......','ccb.....','cccb....','ccccb...','cccccb..','ccccccb.','cccccccb','ccccccca','aaaaaaa.'])
I_('fn2000_handguard_emitter',['bb............','ccbb..........','ccccbb........','cccccebb......','ccccccceebb...','cccccccccceeb.','cccKKcKKccccch','ccccccccccccc.','cccccccccccca.','aaaaaaaaaaa...'])
I_('fn2000_handguard_heatsink',['b.........','cb........','Kcb.......','KcKb......','KcKcb.....','KcKcKb....','KcKcKcb...','KcKcKcKb..','KcKcKcKcb.','ccccccccca','aaaaaaaaa.'])
# grips -----------------------------------------------------------------
for n,a in {'ak74_grip_2_b':dict(w=7,h=13,lean=3,style='l',tang=2),'ak74_grip_2_y':dict(w=7,h=13,lean=3,style='l',tang=2,m='tan'),
'ak74_grip_s_2':dict(w=7,h=13,lean=2,style='c',m='wood'),'ak74_grip_s_3':dict(w=7,h=13,lean=2,style='c'),'ar15_grip_1':dict(w=7,h=12,lean=3,style='l'),
'ar15_grip_2':dict(w=7,h=11,lean=2,style='c',m='tan',tang=1),'ar15_grip_3':dict(w=7,h=13,lean=3,style='c',tang=2),'ar15_grip_ergo_tan':dict(w=7,h=12,lean=3,style='f',m='tan'),
'ar15_grip_green':dict(w=7,h=11,lean=2,style='c',m='od',tang=1),'dvl_grip':dict(w=7,h=11,lean=2,m='aug'),'famas_grip_1':dict(w=6,h=11,lean=1,style='f'),
'mp5_grip':dict(w=7,h=13,lean=4,style='l',tang=1),'protecta_grip':dict(w=7,h=11,lean=2,style='f'),'rpk_grip':dict(w=7,h=12,lean=2,style='l'),
'scar_grip_1':dict(w=8,h=14,lean=4,style='c',m='tan'),'val_grip_1':dict(w=7,h=13,lean=2,style='c',m='bake')}.items(): I_(n,grip(**a))
f=grip(6,11,1,'f');f=[r.ljust(8,'.') for r in f];f[9]=f[9].replace('.','b');f[10]=f[10].replace('.','a')
I_('famas_grip_2',[r+q for r,q in zip(f,['........bc']*3+['........bc','.......bca','.......bca','......bca.','......bca.','....bbca..','bbbbcca...','aaaaaa....'])])
# foregrips
def fore(h,w,lean,m='st',style='n',rail=12):
    b=grip(w,h,lean,style,m);W=max(rail,len(b[0]));return [('b.'*W)[:W],'c'*W,'a'*W]+[('.'*max(0,(W-len(r))//2)+r).ljust(W,'.') for r in b]
for s,m in(('','st'),('_desert','tan'),('_green','od')):
    I_('foregrip_1'+s,[('b.'*14)[:14],'c'*14]+[r for r in grip(6,8,7,'l',m)]);
    H,L,M,D,K=R[m];I_('foregrip_7'+s,['b.b.b.b.b.b.b.','cccccccccccccc',L+M*11+D+'.',L+H+M*6+D+'.....',L+H+M*3+D+'........',L+M*2+D+'..........',D*3+'...........'])
I_('aug_foregrip',['cccccccc']+grip(4,10,2,'l','aug'))
I_('foregrip_2',fore(9,6,0,style='c',rail=10));I_('foregrip_3',fore(8,6,0,style='l',rail=10));I_('foregrip_4',fore(7,5,1,style='f',rail=9))
I_('foregrip_5',fore(9,5,4,style='c',rail=12));I_('foregrip_6',fore(6,6,3,style='l',rail=10));I_('foregrip_vertical_tan',fore(8,6,0,'tan','l',10))
# muzzle devices --------------------------------------------------------
for n,a in {'ar15_brake_1':dict(w=11,h=5,neck=3,cuts=[(4,6),(7,9)]),'ash12_brake_standard':dict(w=12,h=6,cuts=[(2,4),(6,8)]),'brake_12x70_choke':dict(w=13,h=6,cuts=[(7,8),(9,10),(11,12)],knurl=5),
'brake_12x70_saiga':dict(w=15,h=7,bands=[3,6,9,12]),'brake_45_comp':dict(w=11,h=6,neck=2,cuts=[(4,5),(7,8)]),
'brake_545x39_pws':dict(w=9,h=7,neck=2,cuts=[(4,7)]),'brake_556x45_pws':dict(w=9,h=7,neck=2,cuts=[(4,7)]),'brake_9x19_2':dict(w=8,h=7,neck=2,cuts=[(4,6)]),
'brake_545x39_rrd':dict(w=12,h=6,neck=3,cuts=[(5,6),(7,8),(9,10)]),'brake_545x39_srvv':dict(w=13,h=6,neck=2,cuts=[(4,6),(8,10)]),
'brake_556x45_linear':dict(w=15,h=6,neck=4,cap='K',bands=[6]),'brake_556x45_triport':dict(w=11,h=6,neck=2,cuts=[(3,5),(6,8)],bands=[]),
'brake_762x54r':dict(w=14,h=7,neck=2,cuts=[(4,6),(7,9),(10,12)]),'brake_9x19_1':dict(w=8,h=5,neck=2,cuts=[(4,5),(6,7)]),
'brake_9x39_fh':dict(w=12,h=7,neck=2,cuts=[(4,6),(8,10)]),'brake_annihilator':dict(w=12,h=7,neck=1,bands=[5],cuts=[(7,9)]),
'groza_barrel_1':dict(w=14,h=4,neck=4)}.items(): I_(n,cyl(**a))
for n in('556x45','762x51'):
    m='st' if n=='556x45' else 'lt';b=cyl(14,6,m,neck=2,cuts=[(4,6),(8,10)]);I_(f'brake_{n}_vendetta',[r[:14-i] if i<3 else r[:14-i] for i,r in enumerate(b)])
gg=[r.rjust(9,'.') for r in grip(5,8,0,'c')]
I_('groza_barrel_2',cyl(12,5,neck=2)+['....'+r[4:] for r in gg])
I_('groza_barrel_3',cyl(23,5,neck=6)+['...'+r[4:] for r in gg])
for n,a in {'ar15_silencer_1':dict(w=20,h=6,neck=3),'ar15_silencer_2':dict(w=22,h=6,neck=3,m='tan'),'ar15_silencer_3':dict(w=24,h=7,neck=4,bands=[8,18]),
'ash12_silencer_1':dict(w=17,h=7,neck=3),'ash12_silencer_2':dict(w=41,h=8,neck=4,bands=[9]),'silencer_12x70_1':dict(w=30,h=8,flats=1,bands=[7,22]),
'silencer_45':dict(w=19,h=5,neck=2,bands=[6,12]),'silencer_45_2':dict(w=26,h=8,neck=5,m='tan',flats=1,bands=[9,21]),
'silencer_545x39':dict(w=20,h=6,neck=2,knurl=17),'silencer_545x39_pbs':dict(w=20,h=6,neck=3,bands=[5,8]),'silencer_556x45_coil':dict(w=25,h=7,neck=3,bands=[8,13,18]),
'silencer_57x28':dict(w=19,h=5,neck=2),'silencer_762x25':dict(w=17,h=5,neck=1,bands=[7,9,11]),'silencer_762x39':dict(w=22,h=6,neck=2,bands=[6,17]),
'silencer_762x51':dict(w=28,h=6,neck=3,bands=[8,15,22]),'silencer_762x54':dict(w=25,h=7,neck=4),'silencer_9x18':dict(w=19,h=5,neck=1,bands=[4,14]),
'silencer_9x19':dict(w=20,h=5,neck=2,cap='K'),'silencer_9x19_2':dict(w=25,h=6,knurl=5,bands=[6,19]),'silencer_9x39':dict(w=28,h=8,neck=5,bands=[8]),
'silencer_9x39_long':dict(w=30,h=8,neck=4,bands=[8,18])}.items(): I_(n,cyl(**a))
b=cyl(27,8,'od',neck=3);I_('silencer_762x54r_2',[('b' if i<2 else 'c')*(3 if 0<i<7 else 0) + ('...' if i in(0,7) else '')+r[3:-2]+'ca' for i,r in enumerate(b)])
# barrels ---------------------------------------------------------------
def bar(w,rear,gas=None,sight=None,tip=4,step=None):
    g=blank(w,9);
    def box(x,n,h):
        for i in range(x,min(w,x+n)):
            y=5-h//2
            for j in range(h): g[y+j][i]='b' if j==0 else 'a' if j==h-1 else 'e' if j==1 and h>3 else 'c'
    box(0,w,3);box(0,rear,5);box(2,3,6)
    if step: box(step,w-step,2)
    if gas: box(gas,4,6)
    if sight:
        for y,r in enumerate(('..b..','..c..','.bca.','.bca.')):
            for i,c in enumerate(r):
                if c!='.': g[y][sight+i]=c
    if tip: box(w-tip,tip,4)
    return rows(g)
I_('ak74_barrel_1',bar(44,9,18,36));I_('ak74_barrel_2',bar(60,9,26,50));I_('ar15_barrel_1',bar(44,10,24));I_('ar15_barrel_2',bar(59,10,32))
I_('g36_barrel_1',bar(34,10,22));I_('g36_barrel_2',bar(58,10,36));I_('mk47_barrel_1',bar(36,9,22));I_('mk47_barrel_2',bar(58,9,36));I_('scar_barrel_1',bar(44,8,14,33));I_('scar_barrel_2',bar(62,8,16,50))
# lights, lasers --------------------------------------------------------
I_('laser_box_tan',['....vvvv....','...vuuuut...','vvvvvvvvvvvg','vuuuuuuuuuug','vuttttuuuuuW','vuuuuuuuuuut','ssssssssssss'])
for n,c in(('rosso','R'),('verde','g')):I_('laser_'+n,['...bbbb......','...ccca......','bbbbbbbbbbbb.','beeeeeeeeec'+c+c,'ccccccccccc'+c+c,'aaaaaaaaaaaa.'])
I_('torch_1',['..bbbbb.......','..cccca....bb.','bbbbbbbbbbbccW','beeeeeeeeebccW','ccccccccccccaW','aaaaaaaaaaaaaW','...........aa.'])
I_('torch_2',['..bbbbb.......','..cccca.......','bKbbbbbbKbKbcW','eKeeeeeeKeKecW','cKccccccKcKccW','aKaaaaaaKaKaa.'])
# sights and scopes -----------------------------------------------------
I_('ak74_sight_1',['..bb..','..ca..','.bcca.','bcccca','aaaaaa'])
I_('ar15_iron_sight',['..bb..','.bKKb.','.cbbc.','..ca..','.bcca.','bcccca','aaaaaa'])
I_('ash12_sight',['bb...................bb','bcbbbbbbbbbbbbbbbbbbbca','cccccccccccccccccccccca','aca.................aca','aaa.................aaa'])
I_('aug_scope',scope(27,6,12,6,4,feet=(8,17)));I_('fn2000_scope',['....bbbbbbbbbbbbbbbb.....','..bbeeeeeeeeeeeeeeeebb...','.bcccccccccccccccccccccG.','bccccccccccccccccccccccG.','aacccccccccccccccccccaa..','..bccca.........bccca....','..aaaaa.........aaaaa....'])
I_('scope_bravo',['.........bbbb..........','.........caac..........','....bbbbbbbbbbbbb......','bbbbeeeeeeeeeeeeebbb...','GccccccccccccccccccccbG','GccccccccccccccccccccGG','GcccccccccccccccccccccG','aacccccccccccccccccca..','...abcbcbcbcbcbcbca....','...aaaaaaaaaaaaaaaa....'])
I_('scope_elcan',['........bbbb...........','........caac...........','bbbbbbbbbbbbbbbbbbbbbbb','GeeeeeeecccccceeeeeeeeG','GcccccccccccccccccccccG','GcccccccccccccccccccccG','GcccccccccccccccccccccG','aaaaccccccccccccccaaaaa','....bccca....bccca.....','....aaaaaaaaaaaaaa.....'])
I_('scope_eotech_1',['....bbbbbbbbb......','...bcccccccccb.....','...bc.......Rb.....','...bc.......Rb.....','...bc.......Rb.....','...bc.......cb.....','bbbbccccccccccbbbb.','beeeeeeeccccccccccb','cchhchcccccKKcKKcca','ccccccccccccccccccc','aaaaaaaaaaaaaaaaaaa','..bca........bca...','..aaa........aaa...'])
I_('scope_holosun',['..bbbbbbbb..','.bccccccccb.','.b.......Rb.','.b.......Rb.','.b.......Rb.','bbccccccccbb','bccKccccKcca','cccccccccccc','aaaaaaaaaaaa'])
I_('scope_kobra',['...........bbbb...','..........bc..Rb..','..........bc..Rb..','..........bc..Rb..','bbbbbbbbbbbcccccb.','beeeeeeecccccccccb','ccKKccccccccccccca','cccccccccccccccaa.','..bcca....bcca....','..aaaa....aaaa....'])
I_('scope_microdot',['...bbbbb...','..bcccccb..','.Gc...cRb..','.Gc...cRb..','bbcccccccb.','cccccccccca','aaaaaaaaaaa'])
I_('scope_mrs',['...........bbbbb..','..........bc...Rb.','..........bc...Rb.','..........bc...Rb.','..........bc...cb.','bbbbbbbbbbbccccccb','beeeeecccccccccccc','ccccccccccccccccca','..bcccccccccccca..','..aaaaaaaaaaaaaa..'])
I_('scope_leupold',scope(39,6,17,10,7,feet=(11,24)));I_('scope_lpvo',scope(28,6,13,7,6,feet=(7,18)));I_('scope_spec',scope(26,6,11,6,5,'y',feet=(6,17),back='y'));I_('scope_vuduu',scope(30,6,13,7,6,'G',feet=(8,19),back='W'))
I_('scope_pu',['.........bbbb...........','.........caac...........','bbbbb....bbbb......bbbbb','GeeeebbbbbbbbbbbbbbbeeeG','GccccccccccccccccccccccG','aaaaacccccccccccccccaaaa','.....aaabccaaaabccaa....','........bcca...bcca.....','.....bbbbccbbbbbccbbb...','.....cccccccccccccccc...','.....aaaaaaaaaaaaaaaa...'])
I_('scope_pso',['..........bbbb.............','..........caac.............','KKKKbbbbbbbbbbbbb....bbbbbb','KKKKeeeeeeeeeeeeebbbbeeeeeG','KKKKcccccccccccccccccccccccG'[:27],'KKKKccccccccccccccccccccccG'[:27],'KKKKaaaaaccccccaaaaaaaaaaaa','.........bccccca...........','.........bc..cca...........','........bcc..ccca..........','........bcccccccca.........','........aaaaaaaaaa.........'])
