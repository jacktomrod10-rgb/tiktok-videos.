import sys; sys.path.insert(0,'/tmp/claude-0/s/587167104265/scratchpad'); from bake1 import *
import pickle, shapely; from shapely.geometry import Polygon,LineString,box,Point; from shapely import affinity
from PIL import ImageDraw,ImageFilter
D='../3d/data/'; r=np.random.default_rng(9)
G=lambda t:pickle.load(open(f'g_{t}.pkl','rb')); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); c=lambda *a:np.array(a,np.float32)
b,seg,land,w=G('building'),G('segment'),G('land'),G('water'); HT=np.load('HT.npy'); M=np.load('masks.npz')
# water colour without the moored boats
for n in('modern','ancient'):
    im=Image.open(D+n+'.png').convert('RGB'); a=np.asarray(im).astype(np.float32); s_=np.asarray(im.resize((1024,1024),Image.BOX)).astype(np.float32)
    W=np.asarray(Image.fromarray(M['W'].astype(np.uint8)*255).resize((1024,1024),Image.BOX))/255.
    bad=(s_.mean(-1)>125)&(W>.3); med=np.stack([nd.median_filter(np.where(bad,np.nan_to_num(np.median(s_[...,i][(W>.9)])),s_[...,i]),7) for i in range(3)],-1)
    med=nd.gaussian_filter(med,(1.2,1.2,0)); m4=np.asarray(Image.fromarray(np.clip(med,0,255).astype(np.uint8)).resize((4096,4096),Image.BICUBIC)).astype(np.float32)
    k=nd.gaussian_filter(M['W'].astype(np.float32),1)[...,None]; Image.fromarray(np.clip(a*(1-k)+m4*k,0,255).astype(np.uint8)).save(D+n+'2.png')
def crop(name,win,N):
    im=Image.open(D+name+'2.png'); x0,z0,s=win; q=((x0-X0)/4,(z0-Z0)/4,(x0-X0+s)/4,(z0-Z0+s)/4); return np.asarray(im.resize((N,N),Image.BICUBIC,box=q)).astype(np.float32)/255
def blend(o,col,m): return o*(1-m[...,None])+(c(*col) if isinstance(col,tuple) else col)*m[...,None]
N=2048
# ---------- Sandbanks inset
win=(1400.,780.,1536.); an=crop('ancient',win,N); mo=crop('modern',win,N)
Wm=ras([(g,1) for g,k in zip(w.geometry,w['class']) if k in('ocean','lagoon') and 'olygon' in g.geom_type],N,win)>0
sL=nd.distance_transform_edt(~Wm)*.75; n1,n2,n3=noise(N,8,1,7),noise(N,30,2,6),noise(N,256,3,3); L=~Wm
rip=.5+.5*np.sin(noise(N,6,5,4)*90+np.arange(N)[None,:]*.12); du=c(.9,.82,.62)*(.8+.22*n2+.12*rip+.1*n3)[...,None]
gr=ss(.47,.56,n2)*ss(20,55,sL); du=blend(du,(.5,.55,.3),gr*.75*(.6+.5*n3)); du=blend(du,(.94,.87,.7),1-ss(4,22,sL)); 
an=np.where(L[...,None],du,an)
la=c(.33,.44,.21)*(.8+.4*n2+.15*n3)[...,None]; bB=ras([(g.buffer(4),1) for g in b.geometry if g.intersects(box(1400,-2316,2936,-780))],N,win); bB=nd.gaussian_filter(bB,1.5)
la=blend(la,(.72,.68,.6),bB*.8); wood=ss(.56,.62,n1)*(1-bB); la=blend(la,(.2,.33,.13),wood*.8)
pools=[]
for g_ in b.geometry:
    if g_.intersects(box(1500,-2000,2936,-900)) and 90<g_.area<420 and r.random()<.42:
        q_=g_.centroid; a_=r.uniform(0,3.1); k_=np.sqrt(g_.area)*.5+7; pools.append((affinity.rotate(box(q_.x+k_*math.cos(a_)-4.5,q_.y+k_*math.sin(a_)-2,q_.x+k_*math.cos(a_)+4.5,q_.y+k_*math.sin(a_)+2),r.uniform(0,180)),1))
pl_=nd.gaussian_filter(ras(pools,N,win),.5)*(1-np.clip(bB*1.2,0,1)); pd_=nd.gaussian_filter(ras([(g.buffer(1.6),1) for g,_ in pools],N,win),.5); la=blend(la,(.86,.84,.78),pd_); la=blend(la,(.12,.66,.74),pl_)
sg=[(g,k) for g,k in zip(seg.geometry,seg['class']) if g.intersects(box(1400,-2316,2936,-780))]
rd=ras([(g.buffer({'residential':3.6,'secondary':4.5,'tertiary':4,'service':1.8,'unclassified':3.6}[k]),1) for g,k in sg if k in('residential','secondary','tertiary','service','unclassified') and not g.crosses(Polygon([(1700,-1900),(2100,-1900),(2100,-2400),(1700,-2400)]))],N,win); rd=nd.gaussian_filter(rd,.8)
pv=nd.gaussian_filter(ras([(g.buffer(6.4),1) for g,k in sg if k in('residential','secondary','tertiary')],N,win),.8)
la=blend(la,(.7,.69,.67),pv); la=blend(la,(.36,.36,.38),rd); sand=1-ss(8,26,sL); la=blend(la,(.93,.86,.68),sand)
mo=np.where(L[...,None],la,mo)
sv=lambda a,n:Image.fromarray((a.clip(0,1)*255).astype(np.uint8)).save(D+n)
sv(an,'i_sb_a.png'); sv(mo,'i_sb_m.png')
# ---------- old town inset
win=(-1700.,-2100.,1536.); o=crop('ancient',win,N)
Wm=ras([(g,1) for g,k in zip(w.geometry,w['class']) if k in('ocean','lagoon') and 'olygon' in g.geom_type],N,win)>0; sL=nd.distance_transform_edt(~Wm)*.75
pas=c(.42,.5,.24)*(.78+.35*n2+.2*n3)[...,None]; pas=blend(pas,(.52,.47,.28),ss(.5,.6,n1)*.6); pas=blend(pas,(.3,.4,.18),ss(.55,.6,n2)*.5)
ham=Polygon([(-1700,1150),(-1700,1330),(-1420,1300),(-1250,1330),(-1000,1290),(-800,1260),(-780,900),(-1700,900)]); hm=nd.gaussian_filter(ras([(ham,1)],N,win),10); pas=blend(pas,(.47,.47,.27),hm)
names=['High Street','Market Street','Church Street','Thames Street','West Street','New Street','Cinnamon Lane','Old Orchard','Hill Street','Strand Street','Paradise Street','Levets Lane','Barbers Piles','Castle Street','Bay Hog Lane','Dear Hay Lane',"Carter's Lane",'Lagland Street','Thames Mews','Skinner Street','The Quay','Westons Lane','St James Close','Prosperous Street']
sg=seg[seg.n.isin(names)&seg.intersects(box(-1250,1290,-480,1950))]; print(sg.n.value_counts().to_dict())
st=[(g,n) for g,n in zip(sg.geometry,sg.n) if g.geom_type=='LineString']
town=Polygon([(-1215,1430),(-1060,1345),(-750,1322),(-640,1330),(-590,1560),(-500,1800),(-620,1960),(-860,1830),(-1020,1660),(-1150,1540)])
tm=nd.gaussian_filter(ras([(town,1)],N,win),6); earth=c(.55,.46,.32)*(.8+.35*n2+.12*n3)[...,None]; pas=blend(pas,earth*.55+pas*.45,tm)
srd=ras([(g.buffer(4.5),1) for g,_ in st],N,win); srd=np.maximum(srd,ras([(LineString([(-500,1800),(-300,2020),(-160,2110)]).buffer(5),1),(LineString([(-1215,1425),(-1060,1350),(-750,1325),(-600,1318)]).buffer(13),1)],N,win))
# plots: strips off each street
pl=Image.new('RGBA',(N,N)); dr=ImageDraw.Draw(pl); P=lambda x,y:((x+1700)/.75,(-y+2100)/.75)
houses=[]; occ=np.zeros((1536,1536),bool)
def rect(x,y,a,L_,W_): return affinity.translate(affinity.rotate(box(-L_/2,-W_/2,L_/2,W_/2),a,origin=(0,0),use_radians=True),x,y)
def cells(p):
    x0,y0,x1,y1=p.bounds; X,Y=np.meshgrid(np.arange(x0,x1+.5,.8),np.arange(y0,y1+.5,.8)); X,Y=X.ravel(),Y.ravel(); k=shapely.contains_xy(p,X,Y); i=(-Y[k]+2100).astype(int); j=(X[k]+1700).astype(int); return np.clip(i,0,1535),np.clip(j,0,1535)
for g,_ in st: occ[cells(g.buffer(3.2))]=True
Wo=Wm[::1,::1]; 
def free(p):
    i,j=cells(p); 
    if not len(i) or occ[i,j].any(): return False
    return not Wm[(i/.75).astype(int).clip(0,2047),(j/.75).astype(int).clip(0,2047)].any()
def H(x,y): return float(HT[int((-y-Z0)/4),int((x-X0)/4)])
def put(t,x,y,a,L_,h,W_,bi,de): houses.append([x,H(x,y),-y,a,L_,h,W_,t,bi,de,r.random()])
# landmarks (kept clear): church, town cellars, custom house, big houses
LM=[(6,-1040,1492,-.75,30,1,13,1180,9999),(7,-985,1392,-.35,36,7.5,9.5,1300,9999),(8,-962,1366,-.12,15,9.5,11,1690,9999),(3,-1128,1500,-.7,19,11,13,1716,9999),(3,-880,1760,.6,20,11.5,14,1746,9999)]
for t,x,y,a,L_,h,W_,bi,de in LM: occ[cells(rect(x,y,a,L_+5,W_+5))]=True; put(t,x,y,a,L_,h,W_,bi,de)
occ[cells(LineString([(-1215,1425),(-1060,1350),(-750,1325),(-600,1318)]).buffer(11))]=True
core=Point(-1000,1470)
for row in(0,1):
  for g,n in st:
    Lg=g.length; s=6.
    while s<Lg-4:
        p0=np.array(g.interpolate(s).coords[0]); p1=np.array(g.interpolate(min(s+1,Lg)).coords[0]); d=(p1-p0); d/=np.linalg.norm(d)+1e-9; nr=np.array([-d[1],d[0]]); step=0
        for sg_ in(1,-1):
            gab=r.random()<.45; Lh=r.uniform(8,13); Wh=r.uniform(6.5,8.5); 
            if row==0: q=p0+nr*sg_*(4.4+(Lh if gab else Wh)/2); a=math.atan2(d[1],d[0])+(math.pi/2 if gab else 0)
            else: q=p0+nr*sg_*(r.uniform(22,36)); a=math.atan2(d[1],d[0])+r.normal()*.2+(math.pi/2 if r.random()<.6 else 0); Lh*=.8;Wh*=.85
            f=rect(*q,a,Lh+.6,Wh+.6); far=Point(*q).distance(core)
            if not town.buffer(15).contains(Point(*q)) or not free(f): continue
            occ[cells(f)]=True; med=far<230+r.normal()*40 and r.random()<(.9 if row==0 else .5); rb=r.uniform(1590,1738)
            if med: put(int(r.random()<.55) if row==0 else 0,*q,a,Lh,0,Wh,1200,rb if r.random()<.86 else 9999)
            if med and houses[-1][9]>9000: continue
            x_=r.random(); put(2 if x_<(.8 if row==0 else .35) else 4 if row==1 and x_<.6 else 1,*q,a,Lh,0,Wh,rb if med else r.uniform(1560,1742)+ (far-200)*.05,9999)
            if row==0 and r.random()<.8:
                for k in range(3):
                    m=q+nr*sg_*(14+k*9); pc=[tuple(P(*pt)) for pt in np.array(rect(*m,math.atan2(d[1],d[0]),9.5,8).exterior.coords)[:-1]]; col=[(120,140,62),(150,128,78),(98,122,52),(134,112,70)][r.integers(4)]; dr.polygon(pc,fill=(*col,150))
                    for q_ in range(4):
                        aa=m+nr*sg_*(-3+q_*2); u=aa-d*4.2; v=aa+d*4.2; dr.line([P(*u),P(*v)],fill=(70,98,40,190),width=1)
        s+=r.uniform(10.5,14)
pa=np.asarray(pl.filter(ImageFilter.GaussianBlur(.5))).astype(np.float32)/255; pas=pas*(1-pa[...,3:])+pa[...,:3]*pa[...,3:]
sr=nd.gaussian_filter(srd,1.6); pas=blend(pas,c(.6,.52,.38)*(.82+.3*n3+.15*n2)[...,None],sr)
pas=blend(pas,(.62,.57,.42),(1-ss(2,10,sL))*(1-tm)*.8); o=np.where(~Wm[...,None],pas,o); sv(o,'i_town.png')
print('houses',len(houses)); json.dump([[round(float(v),3) for v in h] for h in houses],open(D+'houses.json','w'))
# ---------- islands inset (Furzey, Green, scout camp, S Brownsea)
win=(-1700.,1100.,2048.); o=crop('modern',win,N); n4=noise(N,340,8,2); o=o*(.8+.4*n4)[...,None]*(.9+.2*n2)[...,None]; sv(o,'i_isl.png')
# ---------- trees
wd=[g for g,k in zip(land.geometry,land['class']) if k in('wood','forest') and 'olygon' in g.geom_type and g.area<4e6]; F=ras([(g,1) for g in wd],4096)>0
mod=np.asarray(Image.open(D+'modern2.png').resize((2048,2048),Image.BOX)).astype(np.float32); urb=np.load('urb.npy').astype(np.float32)
bl=ras([(g.buffer(2),1) for g in b.geometry],4096)>0; rdm=ras([(g.buffer(5),1) for g,k in zip(seg.geometry,seg['class']) if k in('residential','secondary','primary','tertiary','trunk','unclassified')],4096)>0
T=[]
def scatter(x0,x1,z0,z1,sp,fn):
    X,Z=np.meshgrid(np.arange(x0,x1,sp),np.arange(z0,z1,sp)); X=X.ravel()+r.uniform(-.5,.5,X.size)*sp*.95; Z=Z.ravel()+r.uniform(-.5,.5,Z.size)*sp*.95
    i=((Z-Z0)/4).astype(int).clip(0,4095); j=((X-X0)/4).astype(int).clip(0,4095); return X,Z,i,j
isl=lambda X,Z:((X>-1700)&(X<1330)&(Z>300)&(Z<2560))
HTO=np.load('HTold.npy'); WO=np.load('WO.npy'); inSB=lambda X,Z:(X>1560)&(X<3300)&(Z>850)&(Z<2050); camp=lambda X,Z:np.hypot(X+235,Z-1432)<58
def push(X,Z,i,j,s0,s1,pine,bi,de): 
    n_=len(X); T.append(np.c_[X,HTO[i,j],Z,r.uniform(s0,s1,n_),(np.full(n_,2.) if pine==2 else (r.random(n_)<pine)),r.random(n_),np.full(n_,bi),np.full(n_,de)])
X,Z,i,j=scatter(-1700,1330,300,2560,8.2,None); k=F[i,j]&~M['W'][i,j]&~camp(X,Z); push(X[k],Z[k],i[k],j[k],.75,1.25,.8,-99999,9999)
X,Z,i,j=scatter(-1700,1330,300,2560,17,None); k=~F[i,j]&~WO[i,j]&~camp(X,Z)&(HT[i,j]>1.5)&(r.random(len(X))<.3); push(X[k],Z[k],i[k],j[k],.6,1.15,.75,-99999,9999)
X,Z,i,j=scatter(-2700,1330,300,3750,13,None); k=~F[i,j]&~WO[i,j]&~camp(X,Z)&(HT[i,j]>1.2)&(r.random(len(X))<.42); push(X[k],Z[k],i[k],j[k],.9,2.3,2,-99999,9999)
X,Z,i,j=scatter(1580,3000,950,2000,11,None); k=~bl[i,j]&~rdm[i,j]&~WO[i,j]&(np.load('sdL.npy')[i,j]>22)&(r.random(len(X))<.5); push(X[k],Z[k],i[k],j[k],.9,1.9,2,1938,9999)
X,Z,i,j=scatter(-6000,6000,-5000,6500,17,None); k=F[i,j]&~M['W'][i,j]&~isl(X,Z)&~inSB(X,Z); push(X[k],Z[k],i[k],j[k],1.0,1.6,.45,-99999,9999)
g_=mod[...,1]-(mod[...,0]+mod[...,2])/2; lumi=mod.mean(-1); X,Z,i,j=scatter(-5000,5500,-4800,2400,24,None); k=(urb[i,j]>.5)&~bl[i,j]&~rdm[i,j]&~M['W'][i,j]&~F[i,j]&(lumi[i//2,j//2]<118)&(r.random(len(X))<.75); push(X[k],Z[k],i[k],j[k],.5,.95,.3,1890,9999)
X,Z,i,j=scatter(1580,3000,950,2000,13,None); k=~bl[i,j]&~rdm[i,j]&~M['W'][i,j]&(np.load('sdL.npy')[i,j]>24)&(r.random(len(X))<.62); push(X[k],Z[k],i[k],j[k],.35,.75,.45,1938,9999)
X,Z,i,j=scatter(-1700,-164,-2100,-564,16,None); ii=((Z+2100)).astype(int).clip(0,1535); jj=((X+1700)).astype(int).clip(0,1535); near=nd.distance_transform_edt(~occ)[ii,jj]>4.5; inn=shapely.contains_xy(town.buffer(20),X,-Z); k=near&~WO[i,j]&(HTO[i,j]>.5)&(r.random(len(X))<np.where(inn,.2,.07))&(srd[(ii/.75).astype(int),(jj/.75).astype(int)]<.1); push(X[k],Z[k],i[k],j[k],.4,.8,.05,1100,1850)
nold=sum(map(len,T)); X,Z,i,j=scatter(-3300,3000,-1400,3700,19,None); rv=np.load('riv.npy')[i,j]; k=(rv<.25)&(HT[i,j]<22)&~F[i,j]&(r.random(len(X))<.9); push(X[k],Z[k],i[k],j[k],1.25,2.3,.3,-9600,-3000)
T=np.concatenate(T).astype(np.float32); print('trees',len(T),nold); T.tofile(D+'trees.f32')
o=Image.new('RGB',(2048,1024)); [o.paste(Image.open(D+f).resize((1024,1024)),(q*1024,0)) for q,f in enumerate(('i_town.png','i_sb_m.png'))]; o.save('b5.png')
