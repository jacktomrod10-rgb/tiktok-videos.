import sys; sys.path.insert(0,'/tmp/claude-0/s/587167104265/scratchpad'); from bake1 import *
import pickle, mapbox_earcut as ec, shapely
D='../3d/data/'; b=pickle.load(open('g_building.pkl','rb')); HT=np.load('HT.npy'); r=np.random.default_rng(5)
c=shapely.centroid(b.geometry.values); cx=shapely.get_x(c); cy=shapely.get_y(c); ar=shapely.area(b.geometry.values)
k=(cx>-6800)&(cx<6400)&(-cy>-5400)&(-cy<6000)&(ar>14); b=b[k]; cx,cz,ar=cx[k],-cy[k],ar[k]; g=shapely.simplify(b.geometry.values,.9)
hh=b.height.values.astype(float); fl=b.num_floors.values.astype(float); cl=b['class'].fillna('').values; st=b.subtype.fillna('').values
def HTs(x,z): 
    i=np.clip(((np.asarray(z)-Z0)/4).astype(int),0,4095); j=np.clip(((np.asarray(x)-X0)/4).astype(int),0,4095); return HT[i,j]
tile=((cx+6800)//800).astype(int)*100+((cz+5400)//800).astype(int); order=np.argsort(tile,kind='stable')
P,Nn,C,UV,L,I=[],[],[],[],[],[]; nv=0; ranges={}
WALL=np.array([[222,212,194],[205,186,160],[170,108,84],[186,124,96],[232,228,220],[196,190,180]]); ROOF=np.array([[150,82,58],[128,74,56],[98,92,92],[112,96,84],[140,96,72],[84,84,90]])
SBW=np.array([[245,245,242],[236,234,228],[226,222,212],[214,206,190]]); SBR=np.array([[208,210,212],[188,190,194],[150,92,66],[120,120,126],[228,228,226]])
def add(p,n,c,uv,l,i):
    global nv; P.append(p);Nn.append(n);C.append(c);UV.append(uv);L.append(l);I.append(np.asarray(i,np.uint32)+nv); nv+=len(p)
ti=0
for o in order:
    t=tile[o]; 
    if t not in ranges: ranges[t]=[ti,ti]
    G=g[o]; pol=max(G.geoms,key=lambda q:q.area) if G.geom_type!='Polygon' else G
    x,z=cx[o],cz[o]; sb=(1580<x<3000)&(950<z<2000)
    h=hh[o] if hh[o]==hh[o] else (fl[o]*3 if fl[o]==fl[o] else (3.2 if ar[o]<45 else 6.2 if ar[o]<400 else 8.5)); 
    if hh[o]==hh[o] and ar[o]>60: h*=1.15
    big=ar[o]>650 or cl[o] in('industrial','retail','warehouse','commercial'); h=max(2.6,h)*1.3
    if cl[o] in('garage','garages','shed','hut','beach_hut'): h=3
    e=np.array(pol.exterior.coords)[:-1]; e=e*[1,-1]
    if shapely.LinearRing(np.c_[e[:,0],-e[:,1]]).is_ccw: e=e[::-1]
    if len(e)<3: continue
    y0=float(HTs(e[:,0],e[:,1]).min())-.4; y0=max(y0,.3); y1=y0+.4+h
    town=np.hypot(x+900,z+1450)
    birth=(1902+r.random()**.8*112) if sb else 1850+min(1,town/6500)**.8*105+r.normal()*14
    if sb and np.hypot(x-1690,z-1600)<62: continue
    if -800<x<1450 and 450<z<1650: birth=1921+r.random()*4
    furz=(-1000<x<-350)&(1650<z<2100)
    if furz: y1=y0+.4+3.6
    seed=r.integers(0,255); mrr=pol.minimum_rotated_rectangle; rect=pol.area/max(mrr.area,1e-6)
    flat=big or furz or rect<.72 or (sb and r.random()<.62)
    if sb: w=SBW[r.integers(4)]; rf=SBR[[0,1,3,4][r.integers(4)] if flat else 2]
    elif big or furz: w=np.array([200,202,204]); rf=np.array([[196,198,200],[170,174,180],[214,214,212]])[r.integers(3)]
    else: w=WALL[r.integers(6)]; rf=ROOF[r.integers(6)] if not flat else np.array([150,146,140])
    w=np.clip(w*(.92+r.random()*.14),0,255); rf=np.clip(rf*(.88+r.random()*.22),0,255)
    if not flat: 
        m=np.array(mrr.exterior.coords)[:-1]*[1,-1]
        if np.linalg.norm(m[1]-m[0])<np.linalg.norm(m[2]-m[1]): m=np.roll(m,-1,0)
        e=m if rect>.85 else e
        if shapely.LinearRing(np.c_[e[:,0],-e[:,1]]).is_ccw: e=e[::-1]
    n=len(e); q=np.roll(e,-1,0); d=q-e; ln=np.linalg.norm(d,axis=1)+1e-6; nr=np.c_[d[:,1],-d[:,0]]/ln[:,None]
    # outward normal test
    mid=(e+q)/2; inside=shapely.contains_xy(shapely.Polygon(e),*(mid+nr*.05).T); nr[inside]*=-1
    p=np.stack([np.c_[e[:,0],np.full(n,y0),e[:,1]],np.c_[q[:,0],np.full(n,y0),q[:,1]],np.c_[q[:,0],np.full(n,y1),q[:,1]],np.c_[e[:,0],np.full(n,y1),e[:,1]]],1).reshape(-1,3)
    nn=np.repeat(np.c_[nr[:,0],np.zeros(n),nr[:,1]],4,0); z_=np.zeros(n); uv=np.stack([np.c_[z_,z_],np.c_[ln,z_],np.c_[ln,z_+h],np.c_[z_,z_+h]],1).reshape(-1,2)
    k4=np.arange(n)[:,None]*4; tr=np.concatenate([k4+[0,1,2],k4+[0,2,3]]); 
    life=np.tile([y0,birth],(len(p),1)); add(p,nn,np.tile([*w,seed//2],(len(p),1)),uv,life,tr); c0=len(tr)
    if flat:
        try: ii=ec.triangulate_float64(e,np.array([n],np.uint32))
        except Exception: ii=np.array([0,1,2],np.uint32)
        p=np.c_[e[:,0],np.full(n,y1),e[:,1]]; add(p,np.tile([0,1,0],(n,1)),np.tile([*rf,255],(n,1)),e*.1,np.tile([y0,birth],(n,1)),ii.reshape(-1,3)); c0+=len(ii)//3
    else:
        m=np.array(mrr.exterior.coords)[:-1]*[1,-1]
        if np.linalg.norm(m[1]-m[0])<np.linalg.norm(m[2]-m[1]): m=np.roll(m,-1,0)
        cc=m.mean(0); m=cc+(m-cc)*1.05; a,b_,c_,d_=m; wd=np.linalg.norm(c_-b_); rh=wd*.42; dirx=(b_-a)/np.linalg.norm(b_-a)
        hip=0 if r.random()<.55 else wd*.45; r0=(a+d_)/2+dirx*hip; r1=(b_+c_)/2-dirx*hip; Y=y1; V=lambda q,y:np.array([q[0],y,q[1]])
        F=[[V(a,Y),V(b_,Y),V(r1,Y+rh),V(r0,Y+rh)],[V(c_,Y),V(d_,Y),V(r0,Y+rh),V(r1,Y+rh)],[V(b_,Y),V(c_,Y),V(r1,Y+rh)],[V(d_,Y),V(a,Y),V(r0,Y+rh)]]
        for fi,f in enumerate(F):
            f=np.array(f); nv_=np.cross(f[1]-f[0],f[2]-f[0]); nv_/=np.linalg.norm(nv_)+1e-9
            out=f.mean(0)-np.array([cc[0],Y,cc[1]])
            if nv_@out<0: nv_=-nv_
            wal=fi>1 and hip==0; col=[*w,seed//2] if wal else [*rf,255]
            tri=[[0,1,2],[0,2,3]] if len(f)==4 else [[0,1,2]]
            add(f,np.tile(nv_,(len(f),1)),np.tile(col,(len(f),1)),np.c_[np.zeros(len(f)),np.full(len(f),-1.)] if wal else f[:,[0,2]]*.1,np.tile([y0,birth],(len(f),1)),tri); c0+=len(tri)
    ti+=c0; ranges[t][1]=ti
P=np.concatenate(P).astype(np.float32); Nn=(np.concatenate(Nn)*127).round().astype(np.int8); Nn=np.c_[Nn,np.zeros(len(Nn),np.int8)]; C=np.concatenate(C).astype(np.uint8); UV=np.concatenate(UV).astype(np.float32); L=np.concatenate(L).astype(np.float32); I=np.concatenate(I)
print(len(P),len(I),len(ranges))
with open(D+'bld.bin','wb') as f:
    for a in(P,Nn,C,UV,L,I.astype(np.uint32)): f.write(a.tobytes())
json.dump(dict(nv=len(P),nt=len(I),ranges=[[int(a),int(z)] for a,z in ranges.values()]),open(D+'bld.json','w'))
