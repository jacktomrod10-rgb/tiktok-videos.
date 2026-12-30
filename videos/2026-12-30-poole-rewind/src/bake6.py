import sys; sys.path.insert(0,'/tmp/claude-0/s/587167104265/scratchpad'); from bake1 import *
from shapely.geometry import Polygon
D='../3d/data/'; HT=np.load('HT.npy'); M=np.load('masks.npz'); W=M['W']; N=4096
near=np.zeros_like(W); near[600:2300,400:3300]=True
disk=lambda r:(np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r)
op=nd.binary_opening(~W,disk(7)); thin=(~W)&~op&near; lab,k=nd.label(thin); 
isl=nd.binary_dilation(np.zeros_like(W)); 
# keep small real islands: only drop thin bits attached to larger land
big,_=nd.label(~W); sizes=np.bincount(big.ravel()); thin&=(sizes[big]>4000); zz_,xx_=np.mgrid[0:N,0:N]*4.; zz_+=Z0; xx_+=X0; thin&=~M['marsh']&(xx_>-1900)&(((zz_<-400)&(zz_>-2400))|((zz_>800)&(xx_>1400)))
port=ras([(Polygon([(-1720,1235),(-1480,1262),(-1330,1262),(-1235,1290),(-1175,1335),(-1060,1330),(-740,1322),(-700,780),(-1720,780)]),1)],N)>0
fish=ras([(Polygon([(-640,1312),(-480,1330),(-440,1290),(-440,1240),(-640,1240)]),1)],N)>0
drop=((thin|port|fish)&~W); WO=W|drop
ho=np.where(drop,-.7,HT); sd=nd.distance_transform_edt(~WO)*4; ho=np.where(~WO,np.minimum(ho,.6+sd*.12+0*ho) if False else ho,ho)
ho=np.where(nd.binary_dilation(drop,disk(2)),nd.gaussian_filter(ho,1.2),ho)
np.stack([HT,ho],-1).astype(np.float16).tofile(D+'height2.f16'); np.save('HTold.npy',ho.astype(np.float32)); np.save('WO.npy',WO)
wat=np.where(W[...,None],np.asarray(Image.open(D+'ancient2.png').convert('RGB')).astype(np.float32),0); wt=nd.gaussian_filter(W.astype(np.float32),25)+1e-3; fill=np.stack([nd.gaussian_filter(wat[...,i],25)/wt for i in range(3)],-1)
def fix(fn,out,win,n):
    a=np.asarray(Image.open(D+fn).convert('RGB')).astype(np.float32); x0,z0,s=win; q=((x0-X0)/4,(z0-Z0)/4,(x0-X0+s)/4,(z0-Z0+s)/4)
    m=np.asarray(Image.fromarray((drop*255).astype(np.uint8)).resize((n,n),Image.BICUBIC,box=q)).astype(np.float32)/255; m=nd.gaussian_filter(np.clip(nd.maximum_filter(m,int(9 if n==2048 else 5))*1.6,0,1),1)[...,None]
    f=np.asarray(Image.fromarray(fill.clip(0,255).astype(np.uint8)).resize((n,n),Image.BICUBIC,box=q)).astype(np.float32); Image.fromarray((a*(1-m)+f*m).clip(0,255).astype(np.uint8)).save(D+out)
fix('ancient2.png','ancient3.png',(X0,Z0,SZ),4096); fix('i_sb_a.png','i_sb_a3.png',(1400.,780.,1536.),2048); fix('i_town.png','i_town3.png',(-1700.,-2100.,1536.),2048)
o=Image.new('RGB',(3000,1000)); [o.paste(Image.open(D+f).resize((1000,1000)),(q*1000,0)) for q,f in enumerate(('ancient3.png','i_town3.png','i_sb_a3.png'))]; o.resize((1950,650)).save('b6.png')
