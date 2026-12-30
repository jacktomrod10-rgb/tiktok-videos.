import sys; sys.path.insert(0,'/tmp/claude-0/s/587167104265/scratchpad'); from bake1 import *
import pickle; from shapely.geometry import LineString
from scipy.interpolate import splprep,splev
D='../3d/data/'; N=4096; px=SZ/N
G=lambda t:pickle.load(open(f'g_{t}.pkl','rb'))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
up=lambda a,o=1:nd.zoom(a,N/a.shape[0],order=o)
w,land,lu,lc=G('water'),G('land'),G('land_use'),G('land_cover')
poly=lambda g,m:[(x,1) for x,k in zip(g.geometry,m) if k and 'olygon' in x.geom_type]
W=ras(poly(w,w['class'].isin(['ocean','lagoon'])),N)>0
pond=ras(poly(w,w['class'].isin(['lake','water','pond','river'])),N)>0
sdL=nd.distance_transform_edt(~W).astype(np.float32)*px; sdW=nd.distance_transform_edt(W).astype(np.float32)*px
zz,xx=np.meshgrid((np.arange(N)+.5)*px+Z0,(np.arange(N)+.5)*px+X0,indexing='ij'); xx=xx.astype(np.float32); zz=zz.astype(np.float32)
harb=W&(xx<1900)&(zz<2400)&~((xx>1750)&(zz>1850))&~((zz>2050)&(xx>1500))
S=np.load('sat.npy').astype(np.float32)
lum=up(np.minimum(S[0],S[1]).mean(-1)); lum=nd.gaussian_filter(lum,2)
lo,hi=np.percentile(lum[harb&(sdW>60)],[8,75]); ch=1-ss(lo,hi,lum); ch*=ss(20,120,sdW)
# rivers of the drowned valley, traced along today's channels
R={ 'frome':([(-2.112,50.683),(-2.085,50.688),(-2.066,50.697),(-2.045,50.708),(-2.020,50.709),(-2.000,50.7062),(-1.985,50.704),(-1.970,50.7035),(-1.957,50.699),(-1.9510,50.692),(-1.9528,50.686),(-1.9497,50.680),(-1.940,50.675),(-1.930,50.665),(-1.915,50.655),(-1.880,50.645)],75),
 'south':([(-2.045,50.679),(-2.030,50.688),(-2.015,50.688),(-2.005,50.683),(-1.997,50.6768),(-1.986,50.6795),(-1.972,50.6795),(-1.960,50.682),(-1.9515,50.6835)],42),
 'holes':([(-1.997,50.742),(-2.000,50.733),(-1.995,50.723),(-1.9925,50.7155),(-1.985,50.711),(-1.975,50.707),(-1.968,50.7030)],42),
 'lytch':([(-2.060,50.737),(-2.045,50.727),(-2.035,50.718),(-2.028,50.7095)],34)}
riv=np.zeros((N,N),np.float32); lines={}
rng=np.random.default_rng(3)
for k,(p,wd) in R.items():
    p=np.array([((a-LON0)*KX,(b-LAT0)*KZ) for a,b in p]); tck,u=splprep(p.T,s=0,k=3); t=np.linspace(0,1,600); q=np.array(splev(t,tck)).T
    d=np.gradient(q,axis=0); n=np.c_[-d[:,1],d[:,0]]/np.linalg.norm(d,axis=1)[:,None]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    q+=n*((np.sin(L/210)*38+np.sin(L/93+1)*14)*ss(0,.05,t)*ss(0,.05,1-t))[:,None]; lines[k]=[[round(float(a),1),round(float(-b),1)] for a,b in q[::4]]
    m=ras([(LineString(q).buffer(px),1)],N)>0; dist=nd.distance_transform_edt(~m)*px; riv=np.maximum(riv,np.exp(-(dist/wd)**2).astype(np.float32))
json.dump(lines,open(D+'rivers.json','w'))
# height
H=dem(N,14).astype(np.float32); n1=noise(N,64,1,6)
VE=1.7
hl=np.maximum(H,0.35+np.minimum(sdL*.03,1.2))*VE; hl=nd.gaussian_filter(hl,1.2)
depth_h=0.35+ss(0,90,sdW)*.45+ch*4.5+riv*5.5
depth_o=0.4+np.minimum(sdW*.011,16)+riv*4
mix=nd.gaussian_filter(harb.astype(np.float32),25); dw=depth_h*mix+depth_o*(1-mix)
HT=np.where(W,-dw,hl).astype(np.float32); HT=nd.gaussian_filter(HT,.8)
HT.astype(np.float16).tofile(D+'height.f16'); np.save('HT.npy',HT)
json.dump(dict(X0=X0,Z0=Z0,SZ=SZ,N=N),open(D+'meta.json','w'))
# --- modern colour from Sentinel-2
s=(S[0]*.5+S[1]*.5)/255.; s=np.clip(s*1.75,0,1)**.86; g=s.mean(-1,keepdims=True); s=np.clip(g+(s-g)*1.25,0,1)
mod=np.stack([up(s[...,i],3) for i in range(3)],-1).clip(0,1)
seg=G('segment'); RW={'trunk':11,'primary':9,'secondary':8,'tertiary':7,'residential':6,'unclassified':6,'service':3.5,'living_street':5,'track':3}
rd=np.zeros((N,N),np.float32)
rr=ras([(x.buffer(RW[c]*.75),1) for x,c in zip(seg.geometry,seg['class']) if c in RW],N,all_touched=False)
rr=nd.gaussian_filter(rr,.6)[...,None]; mod=mod*(1-rr*.75)+np.array([.42,.42,.43])*rr*.75
cls=lambda c:ras(poly(land,land['class'].isin(c)),N)
sand=np.maximum(cls(['beach','sand']),ras([],N)); forest=np.maximum(cls(['wood','forest']),ras(poly(lc,lc['subtype']=='forest'),N)); heath=cls(['heath','scrub']); marsh=np.maximum(cls(['wetland']),ras(poly(lc,lc['subtype']=='wetland'),N))
Image.fromarray((mod*255).astype(np.uint8)).save(D+'modern.png')
np.savez_compressed('masks.npz',W=W,sand=sand>0,forest=forest>0,heath=heath>0,marsh=marsh>0,pond=pond,harb=harb)
np.save('sdL.npy',sdL.astype(np.float16)); np.save('sdW.npy',sdW.astype(np.float16)); np.save('riv.npy',riv); np.save('ch.npy',ch.astype(np.float32))
def pv(a): return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((1000,1000))
o=Image.new('RGB',(2000,2000)); o.paste(pv(mod),(0,0)); o.paste(pv(np.stack([(HT+12)/40]*3,-1)),(1000,0)); o.paste(pv(np.stack([riv,ch,harb*.5],-1)),(0,1000)); o.paste(pv(np.stack([sand,forest,heath+marsh*.5],-1)),(1000,1000)); o.save('b2.png')
