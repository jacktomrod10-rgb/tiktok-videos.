import sys; sys.path.insert(0,'/tmp/claude-0/s/587167104265/scratchpad'); from bake1 import *
import pickle; from shapely import box
D='../3d/data/'; N=4096
G=lambda t:pickle.load(open(f'g_{t}.pkl','rb')); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mod=np.asarray(Image.open(D+'modern.png')).astype(np.float32)/255; M=np.load('masks.npz'); sdL=np.load('sdL.npy').astype(np.float32); sdW=np.load('sdW.npy').astype(np.float32); HT=np.load('HT.npy')
b,seg,land,lu=G('building'),G('segment'),G('land'),G('land_use')
bl=ras([(g,1) for g in b.geometry],N); mj=ras([(g.buffer(5),1) for g,c in zip(seg.geometry,seg['class']) if c in('residential','tertiary','secondary','primary','trunk','unclassified','service')],N)
ind=ras([(g,1) for g,c in zip(lu.geometry,lu['class']) if c in('industrial','commercial','retail','construction','brownfield','school','pitch','quarry','railway')],N)
urb=ss(.05,.16,nd.gaussian_filter(np.clip(bl+mj*.5+ind,0,1),14)); urb=np.maximum(urb,nd.gaussian_filter(ind,3)); urb=np.where(M['W'],0,urb)
c=lambda *a:np.array(a,np.float32)
def proc(xx,zz,n1,n2,n3): # heath / pasture / wood mosaic
    o=c(.43,.37,.22)*np.ones(n1.shape+(3,),np.float32)
    f=lambda o,col,m:o*(1-m[...,None])+c(*col)*m[...,None]
    o=f(o,(.47,.35,.38),ss(.5,.62,n1)); o=f(o,(.37,.43,.2),ss(.5,.6,n2)); o=f(o,(.2,.29,.13),ss(.58,.64,n3)); return o
n=[noise(N,k,s,6) for k,s in((48,11),(40,12),(26,13))]
P=proc(None,None,*n); nf=noise(N,512,5,3); P*=(.82+.36*nf)[...,None]
anc=mod*(1-urb[...,None])+P*urb[...,None]
# coast fringe: reeds and marsh inside, sand outside
harbL=nd.gaussian_filter(M['harb'].astype(np.float32),20)
fr=(1-ss(4,45,sdL))*(~M['W'])*ss(.05,.2,harbL)*urb; anc=anc*(1-fr[...,None])+c(.5,.52,.25)*fr[...,None]
zz,xx=np.meshgrid((np.arange(N)+.5)*4+Z0,(np.arange(N)+.5)*4+X0,indexing='ij')
def dunes(xx,zz,sL,na,nb):
    m=ss(1150,1000,xx*0+0)*0
    return m
# Sandbanks spit back to dunes
sb=((zz>900)&(zz<2000)&(xx>1580)&(xx<3300)&(~M['W'])).astype(np.float32); sb=np.maximum(sb,((xx>=3000)&(sdL<120)&(~M['W'])&(zz<1100)))
sbf=nd.gaussian_filter(sb.astype(np.float32),2)
dn=c(.87,.79,.58)*(.86+.28*nf)[...,None]; gr=ss(.5,.6,n[0]*.5+noise(N,300,21,4)*.5)*ss(18,60,sdL)
dn=dn*(1-gr[...,None]*.6)+c(.52,.55,.3)*gr[...,None]*.6
anc=np.where(sb[...,None]>0,dn,anc)
anc[M['W']]=mod[M['W']]
Image.fromarray((anc.clip(0,1)*255).astype(np.uint8)).save(D+'ancient.png')
# mask: R forest G urban B river A flow noise
riv=np.load('riv.npy'); mk=np.stack([nd.gaussian_filter(M['forest'].astype(np.float32),1.5),urb,riv],-1)
Image.fromarray((mk.clip(0,1)*255).astype(np.uint8)).resize((2048,2048),Image.BOX).save(D+'mask.png')
np.save('urb.npy',urb.astype(np.float16))
# tileable detail noise RGBA
def tile(N,cells,seed,oc):
    r=np.random.default_rng(seed); o=np.zeros((N,N),np.float32); a=1;t=0
    for k in range(oc):
        cc=cells*2**k; g=r.random((cc,cc)).astype(np.float32); g=np.pad(g,2,mode='wrap'); u=(np.arange(N)+.5)/N*cc+1.5; o+=a*nd.map_coordinates(g,np.meshgrid(u,u,indexing='ij'),order=3); t+=a; a*=.55
    o/=t; return (o-o.min())/(o.max()-o.min())
Image.fromarray((np.stack([tile(1024,8,1,6),tile(1024,32,2,5),tile(1024,128,3,3)],-1)*255).astype(np.uint8)).save(D+'noise.png')
Image.fromarray((np.hstack([anc[::4,::4],np.stack([urb[::4,::4]]*3,-1)]).clip(0,1)*255).astype(np.uint8)).save('b3.png')
