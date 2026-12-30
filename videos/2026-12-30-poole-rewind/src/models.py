"""Every prop in the Poole film, modelled in Blender (bpy) with baked ambient occlusion.
python3 models.py <data_dir> [only,names]  ->  models.bin + models.json (+ poole_models.blend when all are built)"""
import bpy, bmesh, sys, json, math, random, os
import numpy as np
from mathutils import Vector, noise
from math import sin, cos, pi
OUT=sys.argv[1]; ONLY=sys.argv[2].split(',') if len(sys.argv)>2 else None
MODELS={}
def model(f): MODELS[f.__name__]=f; return f
def hx(c,k=1.): c=c.lstrip('#'); return tuple(min(1,int(c[i:i+2],16)/255*k) for i in(0,2,4))
class M:
    """verts/faces/colours; kind: 1 solid, .8 cloth (moves in wind), .5 glowing at night, .25 glass"""
    def __init__(s): s.v=[];s.f=[];s.c=[];s.k=[];s.bev=0;s.smooth=False;s.sm=[];s.g=[];s.gn=0;s.nr=[]
    def add(s,v,f,c,k=1.,smooth=False,one=False):
        n=len(s.v); s.v+= [tuple(p) for p in v]; s.f+=[tuple(i+n for i in q) for q in f]; c=hx(c) if isinstance(c,str) else c
        s.c+=[c]*len(f) if not isinstance(c,list) else [hx(q) if isinstance(q,str) else q for q in c]; s.k+=[k]*len(f); s.sm+=[smooth]*len(f); s.nr+=[None]*len(f)
        if isinstance(c,list) and not one: ids={}; s.g+=[s.gn+ids.setdefault(q,len(ids)) for q in c]; s.gn+=len(ids)
        else: s.g+=[s.gn]*len(f); s.gn+=1
        return s
    def box(s,x,y,z,lx,ly,lz,c,rz=0,k=1.,taper=1.,ty=None):
        ty=taper if ty is None else ty; a=[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]; v=[]
        for p in a:
            q=(taper if p[2] else 1); w=(ty if p[2] else 1); X=p[0]*lx/2*q; Y=p[1]*ly/2*w; v.append((x+X*cos(rz)-Y*sin(rz),y+X*sin(rz)+Y*cos(rz),z+p[2]*lz))
        return s.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c,k)
    def cyl(s,a,b,r0,r1,c,n=8,k=1.,smooth=True,cap=True):
        a=Vector(a);b=Vector(b);d=(b-a).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); v=[]
        for p,r in((a,r0),(b,r1)): v+=[p+(u*cos(2*pi*i/n)+w*sin(2*pi*i/n))*r for i in range(n)]
        s.add(v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],c,k,smooth)
        if cap: s.add(v[:n],[tuple(range(n))[::-1]],c,k); s.add(v[n:],[tuple(range(n))],c,k)
        return s
    def loft(s,rings,c,k=1.,smooth=True,close=True,caps=True):
        n=len(rings[0]); v=[p for r in rings for p in r]; f=[]
        for j in range(len(rings)-1):
            for i in range(n if close else n-1): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        s.add(v,f,c if not callable(c) else [c(j,i) for j in range(len(rings)-1) for i in range(n if close else n-1)],k,smooth)
        if caps: s.add(rings[0],[tuple(range(n))[::-1]],c if not callable(c) else c(0,0),k); s.add(rings[-1],[tuple(range(n))],c if not callable(c) else c(0,0),k)
        return s
    def blob(s,x,y,z,rx,ry,rz,c,sub=2,rough=.18,seed=0,k=1.,flat=0.,shade=.35):
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); v=[]
        for q in bm.verts:
            p=q.co.copy(); r=1+rough*2*noise.noise(p*1.9+Vector((seed*3.1,seed*1.7,seed))); z_=p.z*r; z_=max(z_,-1+flat); v.append((x+p.x*r*rx,y+p.y*r*ry,z+z_*rz))
        fs=[[w.index for w in f.verts] for f in bm.faces]; c=hx(c) if isinstance(c,str) else c; cs=[]
        for f in fs: h=sum(v[i][2] for i in f)/3; t=(h-z)/rz*.5+.5; m=1-shade+shade*1.35*t; cs.append(tuple(min(1,a*m) for a in c))
        s.add(v,fs,cs,k,True,one=True); bm.free(); return s
    def grid(s,fn,nu,nv,c,k=1.,smooth=True):
        v=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; f=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
        return s.add(v,f,c if not callable(c) else [c((i+.5)/nu,(j+.5)/nv) for j in range(nv) for i in range(nu)],k,smooth)
    def gable(s,x,y,z,lx,ly,h,c,wall,rz=0,over=.45,hip=0.,th=.25):
        X=lx/2+over; Y=ly/2+over; R=lambda p:(x+p[0]*cos(rz)-p[1]*sin(rz),y+p[0]*sin(rz)+p[1]*cos(rz),z+p[2]); H=X-hip*Y; dz=-over*h/(ly/2)*.8
        v=[(-X,-Y,dz),(X,-Y,dz),(H,0,h),(-H,0,h),(X,Y,dz),(-X,Y,dz)]; v=v+[(a,b,q-th) for a,b,q in v]; f=[(0,1,2,3),(4,5,3,2),(1,4,2),(5,0,3),(6,9,8,7),(10,8,9,11),(0,6,7,1),(4,10,11,5),(1,7,8,2),(2,8,10,4),(5,11,9,3),(3,9,6,0)]
        if not hip: f=[q for q in f if q not in((1,4,2),(5,0,3))]
        s.add([R(p) for p in v],f,c)
        if not hip: a=lx/2-.02;b=ly/2-.02; s.add([R(p) for p in [(a,-b,0),(a,b,0),(a,0,h*.96),(-a,b,0),(-a,-b,0),(-a,0,h*.96)]],[(0,1,2),(3,4,5)],wall)
        return s
# ---------- sculpting: signed-distance shapes -> surface nets -> Blender decimate -> exact gradient normals
A3=lambda *p: np.array(p,float)
nrmz=lambda v: np.asarray(v,float)/(np.linalg.norm(v)+1e-12)
def smin(a,b,k=.03): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k=.008): return -smin(-a,-b,k)
def cone(P,a,b,ra,rb): a=np.asarray(a,float);d=np.asarray(b,float)-a; t=np.clip((P-a)@d/(d@d+1e-12),0,1); return np.linalg.norm(P-a-t[:,None]*d,axis=1)-(ra+(rb-ra)*t)
def ball(P,c,r): return np.linalg.norm(P-np.asarray(c,float),axis=1)-r
def ell(P,c,r): q=P-np.asarray(c,float); r=np.asarray(r,float); k0=np.linalg.norm(q/r,axis=1); return k0*(k0-1)/(np.linalg.norm(q/r**2,axis=1)+1e-9)
def chain(P,pts,rs,k=.03):
    d=1e3
    for i in range(len(pts)-1): e=cone(P,pts[i],pts[i+1],rs[i],rs[i+1]); d=e if i==0 else smin(d,e,k)
    return d
def wob(P,f,sd=0.): x,y,z=(P*f).T; return (np.sin(x+1.7*np.sin(y*.8+sd)+sd)*np.sin(y*1.1+1.3*np.sin(z*.9+sd*2))+np.sin(z*1.2+1.5*np.sin(x*.7+sd*3)))*.5
def nets(F,lo,h):
    n=np.array(F.shape); cs=n-1; S=F<0; N=int(cs.prod()); cnt=np.zeros(N); acc=np.zeros((N,3)); qs=[]
    for ax in range(3):
        sa=[slice(None)]*3; sb=[slice(None)]*3; sa[ax]=slice(0,-1); sb[ax]=slice(1,None); a=F[tuple(sa)]; b=F[tuple(sb)]; I=np.argwhere(S[tuple(sa)]!=S[tuple(sb)]); fa=a[tuple(I.T)]; fb=b[tuple(I.T)]; pos=I.astype(float); pos[:,ax]+=fa/(fa-fb); o=[q for q in range(3) if q!=ax]; cl=[]; al=True
        for du,dv in((1,1),(0,1),(0,0),(1,0)):
            C=I.copy(); C[:,o[0]]-=du; C[:,o[1]]-=dv; ok=((C>=0)&(C<cs)).all(1); fl=np.where(ok,C@[cs[1]*cs[2],cs[2],1],0); cnt+=np.bincount(fl[ok],minlength=N); al=al&ok; cl.append(fl)
            for q in range(3): acc[:,q]+=np.bincount(fl[ok],pos[ok,q],minlength=N)
        Q=np.stack(cl,1)[al]; fw=(fa[al]<0)^(ax==1); Q[~fw]=Q[~fw][:,::-1]; qs.append(Q)
    use=cnt>0; id_=np.cumsum(use)-1; return acc[use]/cnt[use][:,None]*h+lo, id_[np.concatenate(qs)]
def decim(V,Q,tris):
    me=bpy.data.meshes.new('t'); me.from_pydata(V.tolist(),[],Q.tolist()); ob=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(ob); md=ob.modifiers.new('d','DECIMATE'); md.ratio=min(1,tris/(2*len(Q))); e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2=e.to_mesh(); m2.calc_loop_triangles()
    v=np.empty(len(m2.vertices)*3,np.float32); m2.vertices.foreach_get('co',v); t=np.empty(len(m2.loop_triangles)*3,np.int32); m2.loop_triangles.foreach_get('vertices',t); e.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return v.reshape(-1,3).astype(float),t.reshape(-1,3)
def grad(f,P,e): return np.stack([f(P+d)-f(P-d) for d in np.eye(3)*e],1)/(2*e)
def surf(f,p,d):
    p=np.array(p,float); d=nrmz(d)
    for _ in range(60): p=p+d*f(p[None])[0]*.8
    return p
def cvar(c,amp=.06,fr=6.,st=(1,1,1)): b=np.array(hx(c) if isinstance(c,str) else c); return lambda C,N:np.clip(b*(1+amp*wob(C*st,fr)+amp*.6*wob(C*st,fr*2.7,4))[:,None],0,1)
def org(m,f,lo,hi,res,tris,c,k=1.,s=1.,at=(0,0,0),cull=None):
    """sculpt f(P)<0 inside lo..hi, reduced to about `tris`; faces buried inside `cull` are dropped"""
    lo=np.array(lo,float); n=np.ceil((np.array(hi,float)-lo)/res).astype(int)+1; G=np.stack(np.meshgrid(*[np.arange(q) for q in n],indexing='ij'),-1).reshape(-1,3)*res+lo; F=np.concatenate([f(G[i:i+200000]) for i in range(0,len(G),200000)]).reshape(n)
    for a in range(3): q=[slice(None)]*3; q[a]=[0,-1]; F[tuple(q)]=np.maximum(F[tuple(q)],1e-3)
    V,t=decim(*nets(F,lo,res),tris)
    for _ in range(2): g=grad(f,V,res*.25); V=V-np.clip(f(V)[:,None],-res*.5,res*.5)*g/((g**2).sum(1)[:,None]+.2)
    N=grad(f,V,res*.35); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    if cull: t=t[~(cull(V)<-.005)[t].all(1)]
    cs=c(V[t].mean(1),N[t].mean(1)) if callable(c) else np.tile(hx(c) if isinstance(c,str) else c,(len(t),1)); V=V*s+np.array(at,float); m.add(V.tolist(),t.tolist(),[tuple(q) for q in cs.tolist()],k,True,one=True); m.nr[-len(t):]=[[tuple(N[i]) for i in q] for q in t]; return m
def tube(m,P,rs,c,n=7,sub=3,k=1.):
    """smooth tapered tube through control points"""
    P=[Vector(p) for p in P]; P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; Q=[]; u=None; R_=[]
    for i in range(1,len(P)-2):
        for j in range(sub): t=j/sub; a,b,c_,d=P[i-1:i+3]; Q.append(((b*2)+(c_-a)*t+(a*2-b*5+c_*4-d)*t*t+(b*3-a-c_*3+d)*t**3)*.5)
    Q.append(P[-2]); L=len(Q)-1
    for i,p in enumerate(Q): d=(Q[min(i+1,L)]-Q[max(i-1,0)]).normalized(); u=(d.orthogonal() if u is None else u-d*u.dot(d)).normalized(); w=d.cross(u); r=float(np.interp(i/L*(len(rs)-1),range(len(rs)),rs)); R_.append([p+(u*cos(2*pi*a/n)+w*sin(2*pi*a/n))*r for a in range(n)])
    return m.loft(R_,c,k)
def sculpt(m,at,s,b,LL,LA,pose,top,low,legs,skin,hair,boot,shorts,coat,bib,scarf,beard,hat,side,hi):
    """hero figures: one continuous skin per garment over the joints of person()"""
    q=.82 if bib else .60 if hi==2 else .50 if shorts else .6; kw=dict(s=s,at=at); seat=pose in('sit','paddle','ride'); LA=[[(l[0][0],l[0][1]*.92,l[0][2]-.040)]+l[1:] for l in LA]; pts=[p for l in LL+LA for p in l]; lo=np.min(pts+[(0,-.2,b)],0)-.16; hi_=np.max(pts+[(0,.2,b+.62)],0)+.16; hi_[0]+=.06
    def torso(P):
        Q=P-A3(0,0,b); d=smin(ell(Q,(0,0,.04),(.120,.160,.12)),ell(Q,(.012,0,.17),(.112,.142,.14)),.05); d=smin(d,ell(Q,(.004,0,.335),(.126,.172,.165)),.06); d=smin(smin(d,cone(Q,(-.008,-.135,.445),(-.008,.135,.445),.060,.060),.05),np.minimum(cone(Q,(-.01,.03,.50),(-.006,.165,.462),.048,.055),cone(Q,(-.01,-.03,.50),(-.006,-.165,.462),.048,.055)),.03); return smin(d,cone(Q,(-.008,0,.45),(0,0,.545),.090,.055),.05)
    def limbs(P,L,rs,o=0.,fold=0.,cut=None):
        d=None
        for l in L:
            l=[A3(*p) for p in l]; e=smin(cone(P,l[0],l[1],rs[0],rs[1]),cone(P,l[1],l[2],rs[1]*.96,rs[2]),.03); a=nrmz(l[2]-l[0])
            if fold: e=e+fold*(np.exp(-((P-l[1])**2).sum(1)/.012)+.7*np.exp(-((P-l[2])**2).sum(1)/.010)+.25)*np.sin((P-l[0])@a*70+2.2*np.sin(P[:,1]*31+P[:,0]*22))
            if cut: e=smax(e,np.maximum((P-(l[0]+(l[1]-l[0])*cut))@nrmz(l[1]-l[0]),(P-l[1])@nrmz(l[2]-l[1])-.11),.006)
            d=e if d is None else smin(d,e,.012)
        return d-o
    lr,ar=(.090,.064,.044),(.056,.046,.033); short=.78 if (shorts or hi==2) else None; tz=lambda P:P[:,2]-b
    legf=lambda P:smin(limbs(P,LL,lr,.024 if bib else .002 if hi==2 else .012,.005 if bib else .0035,.88 if shorts else None),torso(P)-(.020 if bib else -.012 if hi==2 else .010),.04)
    def skirt(P): h=0. if pose=='ride' else -.44; Q=P-A3(0,0,b); z=np.clip((.16-Q[:,2])/(.16-h),0,1); d=(np.hypot(Q[:,0],Q[:,1]*.92)-(.13+.10*z)*(1+.05*z*np.sin(np.arctan2(Q[:,1],Q[:,0])*9)))*.9; return smax(smax(d,h-Q[:,2],.01),Q[:,2]-.2,.01)
    def shirt(P):
        Q=P-A3(0,0,b); d=smin(torso(P)-.007,limbs(P,LA,ar,.010,.0035,short),.03)+.003*np.sin(Q[:,2]*48+2.6*np.sin(Q[:,1]*17))*np.exp(-((Q[:,2]-.12)/.09)**2)
        if coat: d=smin(d,skirt(P),.03)
        elif hi==2:
            for l in LL: d=smin(d,limbs(P,[l],(lr[0]+.020,lr[1]+.030,.05),0,.004,.62),.05)
        else: d=smax(d,.03-Q[:,2],.01)
        return smax(d,Q[:,2]-.505-.25*np.abs(Q[:,1])+.35*Q[:,0],.008)
    org(m,shirt,lo,hi_,.0125,(2000+500*(coat or hi==2))*q,cvar(top),cull=lambda P:torso(P)+.02,**kw)
    bt=lambda P:tz(P)-.345-.35*np.clip(P[:,0],-.12,.1)
    org(m,lambda P:smax(legf(P),bt(P) if bib else tz(P)-.075-(3*np.clip(P[:,0]-.09,0,1) if seat else 0),.008),lo,hi_,.0125,(2500 if bib else 700 if shorts else 1100)*q,cvar(bib or legs,.08),cull=None if bib else (lambda P:shirt(P)+.004),**kw)
    band=lambda o,z,w:(lambda P:smax(torso(P)-o-(0 if bib else .012),np.abs(z(P))-w,.006))
    if bib:
        org(m,band(.027,bt,.012),lo,hi_,.0115,300,hx(bib,.7),**kw); org(m,lambda P:smax(smax(torso(P)-.0165,np.abs(np.abs(P[:,1])-.095)-.017,.006),-bt(P)-.004,.004),lo,hi_,.0105,420,'#c98a3a',**kw)
        for y in(-1,1): p=surf(torso,(.35,y*.095,b+.345),(-1,0,0))+A3(.03,0,0); m.blob(*(A3(*at)+p*s),.008,.014,.014,'#d9b24a',1,0,shade=.1)
    elif not coat: org(m,band(.008,lambda P:tz(P)-.085,.017),lo,hi_,.0105,240*q,'#3b2a1b',**kw)
    if shorts or hi==2: org(m,lambda P:limbs(P,LA,ar),lo,hi_,.0115,520*q,cvar(skin,.03),cull=shirt,**kw)
    if shorts: org(m,lambda P:limbs(P,LL,lr),lo,hi_,.0125,500*q,cvar(skin,.03),cull=legf,**kw); org(m,lambda P:smax(limbs(P,LL,lr,.007),np.min([np.maximum((P-A3(*l[1])*.68-A3(*l[2])*.32)@nrmz(A3(*l[1])-A3(*l[2])),-((P-l[2])@nrmz(A3(*l[1])-A3(*l[2])))-.03) for l in LL],0),.004),lo,hi_,.0125,440*q,cvar('#66724f'),**kw)
    def feet(P):
        d=None
        for l in LL: a=A3(*l[2]); z0=a[2]-.082; e=smin(cone(P,a+A3(-.04,0,-.040),a+A3(.085,0,-.044),.041,.045),cone(P,a+A3(.085,0,-.046),a+A3(.15,0,-.052),.043,.031),.02); e=smin(e,cone(P,a,a+(A3(*l[1])-a)*(.45 if bib or coat or pose=='ride' else .22),.056,.066+.02*(bib is not None)),.035); e=smax(e,z0-P[:,2],.006); d=e if d is None else np.minimum(d,e)
        return d
    org(m,feet,lo,hi_,.0115,620*q,cvar(boot,.05),**kw)
    if scarf: org(m,lambda P:smax(smin(torso(P)-.024,cone(P,(-.01,0,b+.47),(0,0,b+.56),.095,.066),.02)+.002*np.sin(P[:,2]*150+P[:,1]*20),np.maximum(tz(P)-.56,.475-tz(P)-.55*np.clip(-P[:,0],0,.2)-.0*P[:,1]),.01),lo,hi_+A3(0,0,.05),.0105,380*q,cvar(scarf,.08,14),**kw); kn=surf(torso,(.35,0,b+.46),(-1,0,0))+A3(.018,0,0); org(m,lambda P:smin(ell(P,kn,(.02,.022,.018)),np.minimum(cone(P,kn,surf(torso,(.35,.03,b+.33),(-1,0,0))+A3(.014,0,0),.012,.024),cone(P,kn,surf(torso,(.35,-.024,b+.31),(-1,0,0))+A3(.014,0,0),.012,.022)),.008),kn-.18,kn+.06,.0095,200*q,cvar(scarf,.08,14),**kw)
    else: org(m,lambda P:smax(smin(torso(P)-.016,cone(P,(-.01,0,b+.50),(0,0,b+.56),.080,.064),.02),np.abs(tz(P)-.522+.32*P[:,0]-.15*np.abs(P[:,1]))-.017,.008),lo,hi_+A3(0,0,.05),.0105,240*q,hx(top,.86),**kw)
    grip={'hold':(1,0),'paddle':(1,1),'ride':(1,1),'torch':(1,0)}.get(pose,(0,0)); ax=nrmz(A3(*LA[1][2])-A3(*LA[0][2])) if pose=='paddle' else A3(0,0,1)
    for i,l in enumerate(LA):
        H=A3(*l[2]); d=nrmz(H-A3(*l[1])); inn=A3(0,-np.sign(l[0][1]),0)
        if grip[i]:
            v=nrmz(np.cross(ax,d)); fw=np.cross(v,ax)
            g=lambda P:smin(smin(np.min([chain(P,[H+ax*o-v*.026+fw*.006,H+ax*o+fw*.030,H+ax*o+v*.026+fw*.004],[.013,.0135,.012],.008) for o in(-.031,-.0105,.0105,.031)],0),ell(P,H-fw*.012,(.034,.034,.040)),.010),cone(P,H+ax*.03-fw*.02,H+ax*.040+fw*.030,.015,.012),.008)
        else:
            n_=nrmz(inn-d*(inn@d)); a_=np.cross(d,n_); a_=a_*(1 if a_[0]>0 else -1); g=lambda P:smin(smin(chain(P,[H-d*.02,H+d*.02,H+d*.045],[.027,.031,.029],.02),np.min([chain(P,[H+d*.05+a_*o,H+d*.085+a_*o+n_*.006,H+d*(.10+l_)+a_*o*.9+n_*.022],[.0125,.0115,.0095],.006) for o,l_ in((-.027,0),(-.009,.014),(.009,.016),(.027,.006))],0),.012),chain(P,[H+d*.015+a_*.026,H+d*.045+a_*.046+n_*.01,H+d*.072+a_*.046+n_*.022],[.015,.0125,.0105],.006),.012)
        org(m,g,H-.13,H+.13,.0062,420*q,cvar(skin,.03,20),**kw)
    # head
    hc=A3(.018,0,b+.735); kh=dict(s=s,at=tuple(A3(*at)+hc*s)); w=lambda p:tuple(A3(*at)+(hc+p)*s)
    def skull(p):
        d=smin(smin(ell(p,(-.012,0,.035),(.112,.094,.108)),ell(p,(.02,0,-.052),(.078,.067,.074)),.035),ball(p,(.066,0,-.092),.032),.03); d=smin(d,cone(p,(.086,-.036,.036),(.086,.036,.036),.017,.017),.02); d=smin(d,cone(p,(-.012,0,-.05),(-.016,0,-.24),.057,.062),.03)
        for y in(-1,1): d=smin(d,ball(p,(.058,y*.042,-.030),.036),.03); d=smax(d,-ball(p,(.112,y*.036,.006),.021),.014); d=smin(d,ell(p,(-.006,y*.096,-.004),(.021,.012,.033)),.008); e=p-A3(.076,y*.0355,.006); d=smin(d,smax(np.linalg.norm(e,axis=1)-.0245,.0075-e@nrmz(A3(-.12,y*.18,1)),.002),.003)
        d=smin(d,cone(p,(.096,0,.02),(.123,0,-.020),.010,.0165),.014); return smin(d,ell(p,(.088,0,-.074),(.016,.022,.0075)),.008)
    fl=lambda C,N:np.clip(np.array(hx(skin))+np.exp(-np.minimum.reduce([ball(C,(.085,.045,-.03),0),ball(C,(.085,-.045,-.03),0),ball(C,(.13,0,-.02),0)])**2/.0007)[:,None]*np.array([.05,-.05,-.05]),0,1)
    org(m,skull,(-.15,-.13,-.24),(.16,.13,.17),.0064,1450*q,fl,**kh)
    for y in(-1,1):
        E=A3(.076,y*.0355,.006); fw=nrmz(A3(1,-y*.04,-.02))
        for o,r_,c_,sb in((0,.0215,'#f4f0e8',2),(.0125,.0120,'#4a2f1c',2),(.0187,.0070,'#120c08',1)): m.blob(*w(E+fw*o),r_*s,r_*s,r_*s,c_,sb,0,shade=0)
        m.blob(*w(E+fw*.0242+A3(0,.0045,.005)),.0028*s,.0028*s,.0028*s,'#ffffff',1,0,shade=0); tube(m,[w(surf(skull,(.2,y*a,z),(-1,0,0))+A3(.002,0,0)) for a,z in((.013,.046),(.032,.054),(.052,.047))],[.005,.0068,.003],hair,5,3)
    if not beard: tube(m,[w(surf(skull,(.2,a,z),(-1,0,0))) for a,z in((-.027,-.057),(-.012,-.0635),(.012,-.0635),(.027,-.057))],[.002,.0036,.0036,.002],'#8a4638',5,2)
    hcol=lambda C,N:np.clip(np.array(hx(hair))*(1+.2*np.sin(np.arctan2(C[:,1],C[:,0]+.02)*22+C[:,2]*30))[:,None],0,1)
    def bf(p):
        d=smin(ell(p,(.027,0,-.072),(.088,.079,.078)),ball(p,(.07,0,-.118),.044),.03); d=smax(d,p[:,2]+.030-np.clip(np.abs(p[:,1])-.040,0,.03)*2.4,.012)
        for y in(-1,1): d=smin(d,cone(p,(.112,y*.006,-.042),(.093,y*.042,-.062),.0125,.008),.008)
        return d+.003*wob(p,95.)
    if beard: org(m,bf,(-.1,-.12,-.2),(.16,.12,.06),.0068,540*q,hcol,**kh); tube(m,[w(surf(bf,(.25,a,z),(-1,0,0))+A3(.001,0,0)) for a,z in((-.024,-.063),(-.010,-.071),(.010,-.071),(.024,-.063))],[.002,.005,.005,.002],'#a4574c',5,2)
    long=hi==2
    def hr(p):
        d=smin(ell(p,(-.022,0,.052),(.115,.103,.109)),ell(p,(-.052,0,-.012),(.076,.093,.098)),.03); d=smin(d,ell(p,(-.064,0,-.085),(.055,.092,.115)),.04) if long else d; d=smax(smax(d,(p[:,0]-.75*p[:,2]-.018+.22*np.abs(p[:,1]))/1.25,.012),-p[:,2]-(.18 if long else .088),.02)
        if not hat: d=smin(smin(d,cone(p,(.055,-.05,.128),(.088,.045,.108),.024,.017),.02),cone(p,(.03,-.06,.13),(-.05,.03,.155),.026,.026),.025)
        if hat: d=smax(d,p[:,2]-.066,.006)
        return d+.0035*np.sin(np.arctan2(p[:,1],p[:,0]+.03)*17+p[:,2]*35)
    org(m,hr,(-.17,-.14,-.22),(.16,.14,.20),.0075,(460 if hat else 900)*q,hcol,cull=skull,**kh)
    if hat=='cap': m.blob(*w((-.03,0,.19)),.036,.036,.034,'#f3ead8',2,.13,2,shade=.2)
R=random.Random(4)
# ---------- trees
def tree(m,pine,sub,seed):
    r=random.Random(seed)
    if pine:
        m.cyl((0,0,0),(.3,.1,8.6),.34,.16,'#7a4f35',6 if sub>1 else 4)
        for i,(z,s) in enumerate(((6.6,2.7),(8.2,2.9),(9.8,2.3),(11.0,1.4))): a=r.random()*6.28; d=.9 if i<3 else .1; m.blob(.2+cos(a)*d,sin(a)*d,z,s,s*.95,s*.55,'#3f5e33',sub,.2,seed+i,k=.9)
    else:
        m.cyl((0,0,0),(0,0,4.2),.42,.28,'#6b5138',6 if sub>1 else 4)
        for i in range(5 if sub>1 else 3): a=i*2.2+r.random(); d=1.7 if i else 0; m.blob(cos(a)*d,sin(a)*d,6.2+(1.8 if i==0 else r.random()*1.2),2.9,2.9,2.5,'#557a35',sub,.2,seed+i,k=.9)
    return m
@model
def pine(): return tree(M(),1,2,1)
@model
def pine_lo(): m=M(); m.cyl((0,0,0),(0,0,7),.35,.2,'#7a4f35',4); m.blob(0,0,7.4,2.7,2.7,1.6,'#3f5e33',1,.25,1,k=.9); m.blob(.2,0,9.9,2.2,2.2,1.6,'#456839',1,.25,2,k=.9); return m
@model
def oak(): return tree(M(),0,2,2)
@model
def oak_lo(): m=M(); m.cyl((0,0,0),(0,0,4),.42,.3,'#6b5138',4); m.blob(0,0,6.6,3.7,3.6,3.4,'#557a35',1,.25,5,k=.9); return m
@model
def bush(): m=M(); m.blob(0,0,.45,1.0,.95,.75,'#4f6a34',2,.32,3,k=.9); m.blob(.8,.35,.34,.68,.66,.55,'#5f7a3a',2,.34,4,k=.9); m.blob(-.6,-.5,.3,.6,.6,.48,'#587236',1,.3,6,k=.9); return m
@model
def grass():
    m=M(); r=random.Random(3)
    for i in range(16): a=r.random()*6.28; d=r.random()*.5; h=.5+r.random()*.6; x,y=cos(a)*d,sin(a)*d; m.add([(x-.04,y,0),(x+.04,y,0),(x+cos(a)*h*.4,y+sin(a)*h*.4,h)],[(0,1,2)],hx('#a8a455',.8+r.random()*.4),.9)
    return m
# ---------- houses (nominal footprint 10 x 7.5, long side along x)
def window(m,x,y,z,w,h,side,frame='#efe9da',k=.5,bars=1):
    s=1 if side in('+y','+x') else -1; g='#5a6a78'
    if side[1]=='y': m.box(x,y+s*.03,z-.08,w+.24,.12,h+.2,frame); m.box(x,y+s*.08,z,w,.08,h,g,k=k); bars and m.box(x,y+s*.12,z,.08,.06,h,frame)
    else: m.box(x+s*.03,y,z-.08,.12,w+.24,h+.2,frame); m.box(x+s*.08,y,z,.08,w,h,g,k=k); bars and m.box(x+s*.12,y,z,.06,.08,h,frame)
def beams(m,lx,ly,z0,h,c='#4a3524',n=4,x=0,y=0):
    for s in(-1,1):
        for i in range(n+1): m.box(x-lx/2+lx*i/n,y+s*ly/2,z0,.24,.16,h,c)
        for z in(z0,z0+h*.5,z0+h-.22): m.box(x,y+s*ly/2,z,lx+.2,.15,.2,c)
        for i in range(3): m.box(x+s*lx/2,y-ly/2+ly*i/2,z0,.16,.24,h,c)
        for z in(z0,z0+h*.5,z0+h-.22): m.box(x+s*lx/2,y,z,.15,ly+.2,.2,c)
        for i in(0,n-1):
            a=x-lx/2+lx*(i+.08)/n; b=x-lx/2+lx*(i+.92)/n; yy=y+s*(ly/2+.03); m.add([(a,yy,z0+.2),(a+.25,yy,z0+.2),(b,yy,z0+h*.48),(b-.25,yy,z0+h*.48)],[(0,1,2,3)],c)
@model
def h_cottage():
    m=M(); m.box(0,0,-1.5,10.2,7.7,1.8,'#8d8674'); m.box(0,0,.3,10,7.5,2.7,'#dccdaa'); beams(m,10,7.5,.3,2.7,n=4); m.gable(0,0,3,10,7.5,4.6,'#a58d56','#dccdaa',over=.8,th=.6)
    m.gable(0,0,5.9,9.6,2.2,1.55,'#8f7845','#a58d56',over=.5,th=.3); m.box(0,-3.8,.3,1.1,.2,2.1,'#5a3f28')
    for x in(-3,3): window(m,x,-3.78,1.4,.9,.9,'-y','#6b5138'); window(m,x,3.78,1.4,.9,.9,'+y','#6b5138')
    return m
@model
def h_timber():
    m=M(); m.box(0,0,-1.5,10.1,6.9,1.8,'#8d8674'); m.box(0,0,.3,10,6.7,2.8,'#d6c6a0'); beams(m,10,6.7,.3,2.8); m.box(0,0,3.1,10.5,7.9,2.8,'#e6d8b4'); beams(m,10.5,7.9,3.1,2.8,n=5); m.gable(0,0,5.9,10.5,7.9,4.4,'#a3553a','#e6d8b4')
    m.box(2.8,.6,8,1.1,1.1,3.6,'#97604a'); m.box(0,-3.42,.3,1.2,.2,2.2,'#4e3521')
    for x in(-3.2,3.2): window(m,x,-3.4,1.3,1.1,1.1,'-y','#4a3524')
    for x in(-3.2,0,3.2): window(m,x,-4.0,3.9,1.1,1.1,'-y','#4a3524'); window(m,x,4.0,3.9,1.1,1.1,'+y','#4a3524')
    return m
def georgian(m,lx,ly,fl,n,brick='#a8553d',roof='#7d4a38',door=1,quoin='#e9e2cf',hip=.9):
    fh=3.1; H=fl*fh+.5; m.box(0,0,-1.5,lx+.1,ly+.1,1.9,'#a9a08c'); m.box(0,0,.4,lx,ly,H,brick)
    for s in(-1,1):
        for i in range(n):
            x=-lx/2+lx*(i+.5)/n
            for f in range(fl):
                if f==0 and i==n//2 and s<0 and door: continue
                window(m,x,s*ly/2,1.4+f*fh,1.05,1.75 if f<2 else 1.3,'+y' if s>0 else '-y')
        for i in range(2):
            for f in range(fl): window(m,s*lx/2,-ly/4+ly/2*i,1.4+f*fh,1.05,1.7 if f<2 else 1.3,'+x' if s>0 else '-x')
    for x in(-1,1):
        for y in(-1,1): m.box(x*lx/2,y*ly/2,.4,.5,.5,H,quoin)
    m.box(0,0,.4+H-.35,lx+.7,ly+.7,.45,quoin)
    if door: x=-lx/2+lx*(n//2+.5)/n; m.box(x,-ly/2-.05,.4,1.3,.2,2.4,'#2f4a3e'); m.box(x,-ly/2-.25,2.9,2.1,.6,.3,quoin); [m.box(x+q,-ly/2-.3,.4,.25,.25,2.5,quoin) for q in(-.9,.9)]; m.box(x,-ly/2-.7,-1,2.2,1.4,1.4,'#b8b09c')
    m.gable(0,0,.5+H,lx,ly,ly*.34,roof,brick,hip=hip,over=.4)
    for s in(-1,1): m.box(s*(lx/2-1.2),0,.4+H,1.0,1.9,3.6+ly*.12,brick); m.box(s*(lx/2-1.2),0,4+H+ly*.12,1.3,2.2,.25,quoin); [m.cyl((s*(lx/2-1.2),q,4.2+H+ly*.12),(s*(lx/2-1.2),q,5+H+ly*.12),.2,.16,'#b9694a',6) for q in(-.5,.5)]
    return m
@model
def h_georgian(): return georgian(M(),10,7.5,2,3)
@model
def h_mansion(): m=georgian(M(),19,13,3,7,'#ad573d','#5f5a5c'); m.box(0,-6.6,10.0,6,.3,.4,'#e9e2cf'); m.add([(-3,-6.75,10.4),(3,-6.75,10.4),(0,-6.75,12.3),(-3,-6.2,10.4),(3,-6.2,10.4),(0,-6.2,12.3)],[(0,1,2),(1,4,5,2),(3,0,2,5)],'#e9e2cf'); return m
@model
def h_ware():
    m=M(); m.box(0,0,-1.5,10,7.5,1.8,'#8f8878'); m.box(0,0,.3,10,7.5,5.6,'#99604a'); m.gable(0,0,5.9,10,7.5,3.6,'#87503b','#99604a')
    for z in(.4,3.4): m.box(0,-3.8,z,1.9,.2,2.2,'#4d3a28')
    m.box(0,-4.6,6.3,.25,2,.25,'#4d3a28')
    for x in(-3.3,3.3): window(m,x,-3.75,3.7,.9,1.2,'-y'); window(m,x,3.75,3.7,.9,1.2,'+y')
    return m
@model
def h_church():
    m=M(); st='#aaa493'; m.box(0,0,-1.5,30,11,8.5,st); m.gable(0,0,7,30,11,5.2,'#6d6a68',st); m.box(2,0,-1.5,22,18,5.5,st); m.gable(2,0,4,22,18,2.6,'#6d6a68',st); m.box(-17.5,0,-1.5,7.5,7.5,21.5,st)
    for x in(-1,1):
        for y in(-1,1): m.box(-17.5+x*3.4,y*3.4,20,1,1,2.2,st); m.box(-17.5+x*3.7,y*3.7,-1.5,1.2,1.2,16,'#9c9686')
    for i in range(5): m.box(-17.5-3+i*1.5,3.6,20,.8,.4,.9,st); m.box(-17.5-3+i*1.5,-3.6,20,.8,.4,.9,st); m.box(-17.5+3.6,-3+i*1.5,20,.4,.8,.9,st); m.box(-17.5-3.6,-3+i*1.5,20,.4,.8,.9,st)
    for s in(-1,1):
        for i in range(5): x=-6+i*4; m.box(x,s*9.02,.6,1.3,.1,2.4,'#4a5560',k=.5); m.box(x+2,s*9.2,-1.5,.7,.8,4.8,'#9c9686')
        m.box(-17.5,s*3.77,14,1.6,.1,3.2,'#38404a')
    m.box(-21.28,0,14,.1,1.6,3.2,'#38404a'); m.box(15.05,0,1.5,.1,3.4,5,'#4a5560',k=.5); return m
@model
def h_cellars():
    m=M(); st='#b1a88f'; m.box(0,0,-1.5,36,9.5,7.5,st); m.gable(0,0,6,36,9.5,4.4,'#99563d',st)
    for i in range(7): m.box(-15+i*5,-4.8,-1.5,.9,.9,6,'#a0977f'); m.box(-15+i*5,4.8,-1.5,.9,.9,6,'#a0977f')
    for i in(1,3,5): m.box(-12.5+i*5-5,-4.8,.2,1.8,.2,2.8,'#4d3a28')
    return m
@model
def h_custom():
    m=georgian(M(),15,11,2,5,'#b0573c','#6e4a3c'); 
    for s in(-1,1): m.cyl((s*1.6,-6.6,.4),(s*1.6,-6.6,3.2),.2,.18,'#e9e2cf',8)
    m.box(0,-6.4,3.3,4,1.8,.35,'#e9e2cf'); m.box(0,-7.6,-1,4.5,3.4,1.5,'#b8b09c'); m.box(0,-9.5,-1,4.5,1,1.0,'#b8b09c')
    for s in(-1,1): m.box(s*2.6,-5.75,3.0,.35,.35,.55,'#ffd27a',k=.5)
    return m
@model
def cottages():
    m=M(); m.box(0,0,-1,16,6,4.6,'#ebe5d8'); m.gable(0,0,3.6,16,6,2.9,'#6c6562','#ebe5d8')
    for x in(-6,-2,2,6): window(m,x,-3,1,1,1.3,'-y'); window(m,x,3,1,1,1.3,'+y')
    for x in(-4,4): m.box(x,-3.03,0,1,.15,2.1,'#3d5a6b')
    for x in(-7,0,7): m.box(x,0,5,.9,.9,2.6,'#a5684f')
    return m
@model
def inn():
    m=M(); m.box(0,0,-1,24,10,9,'#f0eadc'); m.gable(0,0,8,24,10,4,'#8a5240','#f0eadc',hip=.8); m.box(-8,-6,-1,6,4,8,'#f0eadc'); m.gable(-8,-6,7,4,6,2.6,'#8a5240','#f0eadc',rz=pi/2)
    for x in(-2,2,6,10): 
        for z in(1,4.6): window(m,x,-5,z,1.2,1.7,'-y'); window(m,x,5,z,1.2,1.7,'+y')
    m.box(4,-6.3,3.6,14,2.6,.2,'#d9d2c2'); [m.cyl((x,-7.4,0),(x,-7.4,3.6),.1,.1,'#e9e2cf',6) for x in(-2,2,6,10)]; m.box(9,0,9,1,2,5,'#a5684f'); return m
@model
def bungalow():
    m=M(); w='#efe8da'; m.box(0,0,-1,21,9,4.4,w); m.gable(0,0,3.4,21,9,3.6,'#9c5a43',w,hip=.75,over=.8); m.box(-6,-6,-1,7,5,4.4,w); m.gable(-6,-6,3.4,5.4,7,2.9,'#9c5a43',w,rz=pi/2,over=.6)
    for x in(-1,3,7): window(m,x,-4.5,.9,2.2,1.8,'-y'); window(m,x,4.5,.9,2.2,1.8,'+y')
    window(m,-6,-8.5,.9,2.4,1.8,'-y'); m.box(6,0,5,1.1,1.8,3,'#a5684f'); m.box(2,-8,-1,12,6,1.12,'#cfc6b2'); return m
@model
def roundhouse():
    m=M(); n=18; m.cyl((0,0,-1),(0,0,1.7),4.6,4.6,'#a88c62',n); m.cyl((0,0,1.35),(0,0,6.4),5.9,.25,'#b39a62',n); m.cyl((0,0,4.9),(0,0,6.7),1.6,.12,'#927c4a',12); m.box(4.6,0,0,.4,1.5,1.9,'#3a2a1c')
    for i in range(n): a=2*pi*i/n; m.cyl((cos(a)*4.65,sin(a)*4.65,-.5),(cos(a)*4.65,sin(a)*4.65,1.75),.1,.1,'#6a5036',5)
    return m
@model
def jetty():
    m=M(); L=60
    for i in range(61): m.box(0,i,.9,4.2,.86,.18,hx('#8f7a58',.8+R.random()*.35))
    for i in range(0,61,4):
        for s in(-1,1): m.cyl((s*2.1,i,-5),(s*2.1,i,1.5+R.random()*.5),.2,.17,'#5e4a33',6)
    for i in range(0,60,4): m.box(0,i,.7,4.4,.25,.25,'#5e4a33')
    return m
# ---------- people & animals
def person(m,x=0,y=0,z=0,rz=0,top='#c4b28a',legs='#7a6a4c',skin='#dba985',hat=None,hc='#6b5535',pose='stand',hair='#4a3423',s=1.,hi=0,shorts=0,coat=0,bib=None,scarf=None,side=1,boot='#2b2019',beard=0):
    n=10 if hi else 6; sb=2 if hi else 1
    T=lambda p:(x+(p[0]*cos(rz)-p[1]*sin(rz))*s,y+(p[0]*sin(rz)+p[1]*cos(rz))*s,z+p[2]*s)
    off=[hi]; LM=[]
    def C(a,b,r0,r1,c,n_=None,k=1.): off[0] or m.cyl(T(a),T(b),r0*s,r1*s,c,n_ or n,k)
    def B(a,rx,ry,rz_,c,k=1.,sub=None,rough=0): q=T(a); (rx,ry)=(rx,ry) if abs(cos(rz))>.7 else (ry,rx); off[0] or m.blob(*q,rx*s,ry*s,rz_*s,c,sub or sb,rough,1,k,shade=.22)
    def limb(q,rs,cs):
        if hi: LM.append([tuple(map(float,p)) for p in q]); return
        for i in range(len(q)-1): C(q[i],q[i+1],rs[i],rs[i+1],cs[i]); 
    low=skin if shorts else legs
    seat=pose in('sit','paddle','ride')
    b={'sit':.12,'paddle':.12,'ride':.06}.get(pose,.86)
    if pose=='sit':
        for q in(-1,1): limb([(0,q*.1,b),(.36,q*.15,b+.24),(.55,q*.14,.06)],[.105,.075,.05],[legs,low]); B((.62,q*.14,.05),.13,.055,.055,boot)
    elif pose=='paddle':
        for q in(-1,1): limb([(0,q*.1,b),(.38,q*.14,b+.08),(.46,q*.13,-.2)],[.105,.075,.05],[legs,low])
    elif pose=='ride':
        for q in(-1,1): limb([(-.05,q*.12,b),(.28,q*.38,-.12),(.12,q*.42,-.62)],[.12,.09,.07],[legs,'#1d1712']); B((.2,q*.42,-.64),.14,.055,.055,'#1d1712')
    else:
        w=.24 if pose=='walk' else .03
        for q in(-1,1): limb([(0,q*.095,b+.02),(q*w*.62+.05,q*.105,.47),(q*w,q*.11,.08)],[.108,.075,.052],[legs,low]); B((q*w+.055,q*.115,.05),.145,.056,.058,boot)
    if shorts and hi and not seat: [C((q*.03*.85+.012,q*.108,.36),(q*.03,q*.11,.09),.074,.06,'#6d7a5a') for q in(-1,1)] if pose!='walk' else 0
    # torso
    N=14 if hi else 8; R_=[(-.05,.115,.165),(.02,.13,.178),(.16,.115,.158),(.34,.135,.192),(.47,.128,.212),(.555,.09,.17),(.60,.05,.07)]
    if coat: R_=[(-.42 if not seat else -.06,.19,.235),(-.2 if not seat else 0,.165,.21)]+R_[1:]
    ring=[[T((ax*cos(a)*(1.08 if cos(a)>0 else .95),ay*sin(a),b+h)) for a in np.linspace(0,2*pi,N,endpoint=False)] for h,ax,ay in R_]
    hi or m.loft(ring,top if not bib else (lambda j,i:bib if j<4 and (cos(2*pi*(i+.5)/N)>-.2 or j<2) else top))
    if bib: [C((.10,q*.09,b+.44),(-.03,q*.12,b+.585),.017,.017,'#3a2a1c',5) for q in(-1,1)]
    if scarf and not hi: m.loft([[T((r*cos(a)+.01,r*1.15*sin(a),b+h)) for a in np.linspace(0,2*pi,N,endpoint=False)] for h,r in((.52,.115),(.575,.10),(.63,.062))],scarf); C((.125,0,b+.56),(.145,0,b+.33),.03,.018,scarf,6)
    # head
    C((0,0,b+.57),(.012,0,b+.70),.060,.054,skin); b-=.045; B((.018,0,b+.825),.106,.086,.128,skin); 
    if hi:
        B((.045,0,b+.755),.07,.062,.055,skin); B((.127,0,b+.812),.022,.017,.028,skin); [B((-.004,q*.088,b+.815),.022,.013,.032,skin,sub=1) for q in(-1,1)]
        for q in(-1,1): B((.112,q*.036,b+.842),.009,.013,.014,'#20160f',sub=1); C((.108,q*.018,b+.872),(.1,q*.056,b+.87),.007,.006,hair,4)
        C((.112,-.022,b+.765),(.112,.022,b+.765),.007,.007,'#8f4d3c',4)
    if beard: B((.055,0,b+.75),.075,.075,.075,hair,rough=.06)
    B((-.022,0,b+.862),.112,.098,.105,hair,rough=.05 if hi else 0)
    if hi: B((-.05,0,b+.80),.085,.092,.10,hair,rough=.05)
    b+=.045
    # arms
    def arm(q,e,h,sl=top): limb([(0,q*.205,b+.50),e,h],[.066,.05,.036],[sl,skin if shorts or hi==2 else sl]); B((h[0],h[1],h[2]),.045,.038,.045,skin)
    if hi: [B((0,q*.2,b+.495),.075,.065,.07,top) for q in(-1,1)]
    if pose=='paddle':
        A=(.30,side*.02,b+.70); G=(.40,side*.42,b+.18); E=(.47,side*.70,b-.18); F=(.55,side*.96,b-.52)
        arm(-side,(.17,-side*.27,b+.44),A); arm(side,(.18,side*.36,b+.30),G); off[0]=0; C(A,E,.02,.022,'#8a6238',6); d=(Vector(F)-Vector(E)); u=Vector((1,0,.16)).normalized(); a=Vector(E)
        P=[a+d*t+u*q*w_ for t,w_ in((0,.022),(.22,.075),(.8,.085),(1,.05)) for q in(-1,1)]; m.add([T(q+Vector((0,.012,.012))) for q in P]+[T(q-Vector((0,.012,.012))) for q in P],[(i,i+1,i+3,i+2) for i in(0,2,4)]+[(i+8,i+10,i+11,i+9) for i in(0,2,4)]+[(0,2,10,8),(2,4,12,10),(4,6,14,12),(1,9,11,3),(3,11,13,5),(5,13,15,7),(6,7,15,14)],'#9a6f42')
    elif pose=='hold': arm(-1,(.2,-.33,b+.30),(.43,-.3,b+.46)); arm(1,(-.10,.40,b+.30),(.045,.225,b+.12))
    elif pose in('torch','ride'): arm(-1,(.17,-.33,b+.38),(.36,-.35,b+.78)); arm(1,(.02,.30,b+.27),(.22,.18,b+.16) if pose=='ride' else (.05,.3,b+.02)); off[0]=0; C((.345,-.35,b+.66),(.40,-.36,b+1.42),.024,.034,'#5a3f28'); B((.41,-.36,b+1.56),.07,.07,.17,'#ffb347',k=.45,rough=.1)
    elif pose=='sit': [arm(q,(.17,q*.29,b+.28),(.36,q*.18,b+.26)) for q in(-1,1)]
    elif pose=='walk': [arm(q,(-q*.10,q*.29,b+.27),(-q*.10+.10,q*.27,b+.05)) for q in(-1,1)]
    else: [arm(q,(.0,q*.28,b+.27),(.07,q*.27,b+.02)) for q in(-1,1)]
    off[0]=0
    if hi: sculpt(m,(x,y,z),s,b,LM[:2],LM[2:],'carry' if coat else pose,top,low,legs,skin,hair,boot,shorts,coat,bib,scarf,beard,hat,side,hi)
    b-=.10 if hi else .05
    if hat=='brim': C((-.01,0,b+.905),(-.01,0,b+.922),.205,.20,hc,14 if hi else 8); C((-.01,0,b+.915),(-.01,0,b+1.0),.112,.10,hc,12 if hi else 7); C((-.01,0,b+1.0),(-.01,0,b+1.055),.10,.045,hc,12 if hi else 7); hi and C((-.01,0,b+.918),(-.01,0,b+.945),.116,.114,'#2a1d12',12)
    elif hat=='cap': B((-.015,0,b+.90),.125,.11,.10,hc); hi and C((-.015,0,b+.885),(-.015,0,b+.925),.128,.126,hc,14)
    elif hat=='flat': C((-.01,0,b+.92),(-.01,0,b+.99),.14,.125,hc,12); m.box(*T((.13,0,b+.915)),.12*s,.16*s,.018*s,hc)
    return m
def fig(m,**k): return person(m,hi=1,**k)
@model
def wader():
    m=M(); fig(m,top='#e9dfc8',legs='#4f6b45',bib='#4f6b45',pose='hold',hat='cap',hc='#d9452f',boot='#33432c',beard=1,hair='#6b4a2c'); 
    m.cyl((.46,-.3,0),(.46,-.3,2.0),.027,.027,'#f7f4ec',10); m.cyl((.46,-.3,.468),(.46,-.3,.492),.052,.052,'#ffd23f',16)
    for i in range(10): m.cyl((.46,-.3,i*.2),(.46,-.3,.1+i*.2),.0285,.0285,'#d8362f',10)
    return m
K=dict(top='#b59c62',legs='#39466b',hat='brim',hc='#8a6b42',shorts=1,scarf='#2f6b4a',boot='#3a281b')
@model
def scout(): return fig(M(),**K)
@model
def scoutw(): m=fig(M(),pose='walk',**{**K,'scarf':'#b5392e'}); m.cyl((.12,-.33,.0),(.12,-.33,1.75),.018,.016,'#8d6a40',6); return m
@model
def scouts_sit(): return fig(M(),pose='sit',**{**K,'scarf':'#c9952b','hair':'#7a5230'})
@model
def scouts_sit2(): return fig(M(),pose='sit',**{**K,'hat':None,'scarf':'#2d5f9a','hair':'#a8743c','top':'#cdbb8a'})
@model
def towns(): return person(M(),top='#8a5a3c',legs='#5a4a38',pose='walk',hat='cap',hc='#5b4a3a')
@model
def townsf(): return person(M(),top='#5d6f86',legs='#5d6f86',coat=1,hat='cap',hc='#efe8d8')
@model
def soldier(): m=person(M(),top='#8a7f5a',legs='#5f4a38',pose='walk',hat='cap',hc='#a9adb0'); m.cyl((.3,-.3,.2),(.3,-.3,2.6),.03,.02,'#6a4c2e',5); return m
@model
def paddler_a(): return person(M(),top='#a8734a',legs='#6a5842',pose='paddle',hair='#5a3a20',hi=2,side=1,beard=1)
@model
def paddler_b(): return person(M(),top='#6f7f4a',legs='#5c4a36',pose='paddle',hair='#8a5a2c',hi=2,side=-1)
@model
def paddler_c(): return person(M(),top='#b99a5a',legs='#6a5842',pose='paddle',hair='#3a2a1c',hi=2,side=-1,beard=1)
def quad(m,L,H,W,col,leg,neck=None,legr=.09,seed=1,z0=None):
    m.blob(0,0,H,L*.5,W*.5,W*.55,col,2,.06,seed)
    for sx in(-1,1):
        for sy in(-1,1): m.cyl((sx*L*.34,sy*W*.28,H*.95),(sx*L*.36+.05*sx,sy*W*.28,0),legr*1.6,legr,leg,6)
@model
def reindeer():
    m=M(); quad(m,1.75,1.0,.62,'#8f7355','#5f4a36',legr=.05); m.cyl((.75,0,1.15),(1.15,0,1.55),.2,.13,'#cfc0a6',7); m.blob(1.32,0,1.62,.27,.12,.13,'#8f7355',1,.05,2)
    for s in(-1,1): q=[(1.15,s*.08,1.7),(.95,s*.3,2.1),(1.1,s*.42,2.5),(1.35,s*.35,2.75)]; [m.cyl(a,b,.03,.022,'#d9c8a4',5) for a,b in zip(q,q[1:])]; m.cyl(q[1],(1.25,s*.3,2.2),.022,.015,'#d9c8a4',4); m.cyl(q[2],(.9,s*.5,2.75),.02,.012,'#d9c8a4',4)
    return m
def horse(m,c='#4d3524'):
    m.blob(0,0,1.28,.98,.36,.40,c,2,.04,1); m.blob(-.62,0,1.36,.46,.35,.37,c,2,.03,5); m.blob(.62,0,1.30,.42,.33,.40,c,2,.03,6)
    for sx,bk in((.66,.03),(-.74,-.06)):
        for sy in(-1,1): j=.05*sy*sx; m.cyl((sx,sy*.2,1.15),(sx+bk*1.5+j,sy*.2,.58),.15,.075,c,7); m.cyl((sx+bk*1.5+j,sy*.2,.58),(sx+bk+j*1.4,sy*.2,.1),.065,.05,'#2f2016',6); m.cyl((sx+bk+j*1.4,sy*.2,.12),(sx+bk+.03+j*1.4,sy*.2,0),.065,.085,'#17110c',6)
    m.cyl((.78,0,1.42),(1.22,0,2.02),.25,.14,c,8); m.blob(1.42,0,2.0,.33,.115,.15,c,1,.03,2); m.blob(1.66,0,1.88,.14,.09,.1,'#2f2016',1,.02,3); [m.cyl((1.2,s*.07,2.1),(1.2,s*.09,2.28),.04,.01,c,4) for s in(-1,1)]; m.cyl((-.98,0,1.45),(-1.2,0,.6),.09,.03,'#221710',6)
    m.add([(.75,0,1.75),(1.2,0,2.35),(1.05,0,1.85)],[(0,1,2)],'#221710'); return m
@model
def rider(): m=horse(M()); fig(m,x=-.05,z=1.52,top='#3c4158',legs='#4b4034',pose='ride',hat='brim',hc='#191714',scarf='#8d2f28'); m.blob(-.55,.42,1.25,.35,.2,.36,'#b59a68',1,.1,3); m.blob(-.55,-.42,1.25,.35,.2,.36,'#b59a68',1,.1,4); return m
@model
def packhorse(): m=horse(M(),'#6b4a30'); [m.blob(x,s*.46,1.3,.36,.24,.42,'#c0a674',1,.1,3+x) for x in(-.35,.35) for s in(-1,1)]; return m
@model
def smuggler(): m=fig(M(),top='#4a3f39',legs='#2c2622',pose='walk',hat='brim',hc='#191714',coat=1); m.blob(-.24,.05,1.40,.24,.36,.25,'#c0a674',2,.06,3); m.cyl((-.24,-.33,1.40),(-.24,.43,1.40),.012,.012,'#5a4328',5); return m
@model
def mammoth():
    m=M(); L=[(x,y*.52) for x in(1.12,-1.32) for y in(-1,1)]
    def f(P):
        d=smin(ell(P,(-.35,0,2.0),(1.75,.92,.98)),ell(P,(.72,0,2.72),(.85,.66,.78)),.35); d=smin(d,ell(P,(-.2,0,1.5),(1.6,.84,.72)),.2); d=smin(d,smin(ell(P,(1.72,0,2.82),(.60,.52,.78)),ell(P,(1.6,0,3.42),(.38,.38,.42)),.18),.25)
        for x,y in L: d=smin(d,smax(cone(P,(x,y,1.5),(x+.05,y,.12),.46,.30),-P[:,2],.04),.22)
        d=smin(d,chain(P,[(2.12,0,2.65),(2.56,0,1.95),(2.66,0,1.15),(2.58,0,.60),(2.84,0,.30)],[.34,.24,.17,.125,.105],.06),.16); return d+.045*wob(P*A3(1,1,.22),8.)*np.clip((2.5-P[:,0])*2,.15,1)
    base=np.array(hx('#76502f')); col=lambda C,N:np.clip(base*((1+.34*wob(C*A3(1,1,.18),10.))*(.72+.12*C[:,2]))[:,None],0,1); org(m,f,(-2.4,-1.25,-.06),(3.2,1.25,4.05),.075,1350,col); r=random.Random(5)
    for z,n,h,s in((2.65,26,.60,0),(2.2,32,.62,0),(1.78,36,.66,0),(1.42,38,.66,0)):
        for i in range(n):
            a=(i+r.random()*.5)/n*2*pi; o=A3(cos(a)*3.0-.3,sin(a)*1.6,z+r.uniform(-.12,.12)); 
            if o[0]>1.75: continue
            p=surf(f,o,(-cos(a)*2.6,-sin(a)*1.6,0)); N=nrmz(A3(p[0]*.25+.1,p[1],.15)); t=nrmz(np.cross(N,A3(0,0,1))); w=r.uniform(.15,.23); p=p-N*.035; m.add([p-t*w,p+t*w,p+N*.085+A3(0,0,-h*r.uniform(.7,1.1))],[(0,1,2)],hx('#76502f',(.72+.12*(p[2]-h*.4))*r.uniform(.86,1.18)),1.,True); m.nr[-1]=[tuple(N)]*3
    for s in(-1,1): tube(m,[(2.05,s*.30,2.2),(2.55,s*.60,1.50),(3.25,s*.78,1.18),(3.85,s*.64,1.5),(4.08,s*.28,2.1)],[.13,.12,.10,.07,.025],'#efe6d0'); p=surf(f,(1.62,s*1.5,2.85),(0,-s,0)); m.blob(p[0],p[1]+s*.03,2.80,.24,.08,.34,'#5f3f26',2,.05,1); p=surf(f,(2.10,s*1.5,2.92),(0,-s,0)); m.blob(*p,.05,.04,.05,'#120c08',1,0,shade=0)
    return tube(m,[(-1.98,0,2.2),(-2.18,0,1.7),(-2.2,0,1.1)],[.08,.05,.07],'#54371f',5)
@model
def avocet():
    m=M(); f=lambda P:smin(smin(smin(ell(P,(0,0,.42),(.185,.086,.092)),cone(P,(-.12,0,.435),(-.25,0,.455),.055,.018),.04),chain(P,[(.10,0,.45),(.185,0,.52),(.198,0,.61),(.240,0,.680)],[.058,.034,.026,.029],.03),.03),ell(P,(.262,0,.688),(.048,.033,.035)),.02)
    org(m,f,(-.3,-.12,.29),(.34,.12,.75),.0115,350,'#f8f6f1'); K_='#1b1c21'; org(m,lambda P:np.maximum(f(P)-.0035,np.minimum(.692-P[:,2],np.maximum(P[:,0]-.197,.555-P[:,2]))),(.12,-.06,.52),(.34,.06,.75),.0085,130,K_)
    org(m,lambda P:np.minimum(np.minimum(cone(P*A3(1,1,1),(-.10,.052,.462),(-.275,.016,.462),.030,.009),cone(P,(.075,.048,.487),(-.11,.040,.500),.012,.020)),cone(P,(.05,.078,.445),(-.09,.074,.447),.010,.015)),(-.3,-.0,.38),(.12,.12,.56),.0085,130,K_)
    n0=len(m.v); org(m,lambda P:np.minimum(np.minimum(cone(P,(-.10,-.052,.462),(-.275,-.016,.462),.030,.009),cone(P,(.075,-.048,.487),(-.11,-.040,.500),.012,.020)),cone(P,(.05,-.078,.445),(-.09,-.074,.447),.010,.015)),(-.3,-.12,.38),(.12,.0,.56),.0085,130,K_)
    tube(m,[(.30,0,.688),(.375,0,.672),(.445,0,.678),(.505,0,.712)],[.0105,.007,.005,.0025],'#15161a',4)
    for s in(-1,1): m.cyl((0,s*.035,.36),(-.022,s*.035,.10),.011,.008,'#8aa3b5',4,cap=False); m.cyl((-.022,s*.035,.10),(.006,s*.035,-.2),.009,.008,'#8aa3b5',4); m.add([(-.01,s*.035,-.195),(.07,s*.035-.035,-.2),(.07,s*.035+.035,-.2)],[(0,1,2)],'#7f97a8'); m.blob(.283,s*.030,.694,.006,.005,.006,'#5a1f14',1,0,shade=0)
    return m
@model
def logboat():
    """hollowed from one oak: long grain, adze facets, solid rounded ends, growth rings on the butt"""
    m=M(); L=10; J=62; no,ni=17,13; rings=[]; us=[0,.004,.012,.025]+list(np.linspace(.04,.955,J-9))+[.967,.978,.987,.994,1.]; r=random.Random(7); ad=[[r.uniform(-1,1) for _ in range(no)] for _ in range(J)]
    for j,u in enumerate(us):
        x=(u-.5)*L; w=.75*(1-max(0,(u-.80)/.20)**2*.62)*(1-max(0,(.12-u)/.12)**2*.14)*(1+.012*sin(x*1.7)); z0=-.35+max(0,(u-.83)/.17)**2*.40; zt=.62+.05*max(0,(u-.8)/.2)**2+.012*sin(x*2.3); e=max(1-min(1,max(0,(u-.045)/.035)),min(1,max(0,(u-.90)/.055))); e=e*e*(3-2*e); q=1.
        if u<.03: q=1-.16*(1-u/.03)**2
        if u>.955: q=math.sqrt(max(.10,1-((u-.955)/.047)**2))
        zc=z0+.60*(zt-z0); P=lambda y,z:(x,y*q,zc+(z-zc)*q); g=[]; th=.105
        for i in range(no): a=(i/(no-1)-.5)*pi; k_=1+.016*ad[j][i]*(1 if 0<i<no-1 else .3); g.append(P(sin(a)*w*k_,z0+(1-cos(a))*(zt-z0)*(1 if 0<i<no-1 else 1)+(1-k_)*.4))
        iz=(z0+.19)*(1-e)+(zt+.004)*e
        for i in range(ni): a=(.5-i/(ni-1))*pi; g.append(P(sin(a)*(w-th)*(1+.010*ad[j][i]),(zt+.022*(1-abs(sin(a))**8)*0+.012) if i in(0,ni-1) else iz+(1-cos(a))*(zt-iz)))
        rings.append(g)
    n=no+ni; V=[p for g in rings for p in g]; F=[];C=[]
    for j in range(J-1):
        x=(us[j]-.5)*L
        for i in range(n):
            F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)); s=noise.noise(Vector((x*.42,i*1.37,2)))+.6*noise.noise(Vector((x*1.3,i*2.9,7))); 
            C.append(hx('#7f5c3a',1+.55*s+.05*ad[j][i]) if i<no-1 else hx('#a98252',1+.3*s) if i in(no-1,n-1) else hx('#624429',1+.5*s))
    m.add(V,F,C,1.,True,one=True)
    for E,cx,cs in((rings[0],-.02,('#b98f58','#8f673b','#c09862','#99703f','#b98f58','#7d5630')),(rings[-1],.03,('#8a6540','#8f6a43'))):
        c0=Vector((E[0][0],0,sum(p[2] for p in E[:no])/no+.12)); K=len(cs); prev=E
        for a in range(1,K+1): t=1-a/K; cur=[tuple(c0.lerp(Vector(p),t)+Vector((cx*(1-t*t),0,0))) for p in E]; m.add(list(prev)+cur,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],cs[a-1]); prev=cur
    for x in(-3.6,-2.2,-.8,.6,2.0,3.3): m.box(x-.05,0,.345,.30,1.24 if x<3 else 1.12,.085,'#6d4c2e'); m.box(x-.05,0,.425,.27,1.18 if x<3 else 1.06,.006,'#8f6a42')
    return m
def split(polys,a,b,c):
    """cut convex polygons along the line a*x+b*y=c"""
    o=[]
    for p in polys:
        d=[a*x+b*y-c for x,y in p]
        if min(d)>-1e-6 or max(d)<1e-6: o.append(p); continue
        for s in(1,-1):
            q=[]
            for i in range(len(p)):
                j=(i+1)%len(p); 
                if d[i]*s>=0: q.append(p[i])
                if d[i]*d[j]<0: t=d[i]/(d[i]-d[j]); q.append((p[i][0]+(p[j][0]-p[i][0])*t,p[i][1]+(p[j][1]-p[i][1])*t))
            len(q)>2 and o.append(q)
    return o
def unionflag(m,fn,cols=16):
    """Union Flag in 60x30 units from clean polygons: counterchanged saltire, hoist at x=-30"""
    B_,W_,R_='#1f2f6b','#f4f4f0','#c8202f'; P=[[(-30+60*i/cols,-15+j*15),(-30+60*(i+1)/cols,-15+j*15),(-30+60*(i+1)/cols,j*15),(-30+60*i/cols,j*15)] for i in range(cols) for j in(0,1)]; h=math.sqrt(1.25)
    for c in(-5,-3,3,5): P=split(split(P,1,0,c),0,1,c)
    o=[]
    for p in P:
        x=sum(q[0] for q in p)/len(p); y=sum(q[1] for q in p)/len(p)
        if abs(x)<3 or abs(y)<3: o.append((p,R_)); continue
        if abs(x)<5 or abs(y)<5: o.append((p,W_)); continue
        s=.5 if x*y>0 else -.5; lo_,hi_=((-2,0) if x<0 else (0,2)); Q=[p]
        for c in(-3,lo_,hi_,3): Q=split(Q,-s,1,c*h)
        for q in Q: d=(sum(a[1] for a in q)-s*sum(a[0] for a in q))/len(q)/h; o.append((q,R_ if lo_<d<hi_ else W_ if abs(d)<3 else B_))
    v=[];f=[];c=[]
    for q,k in o: f.append(tuple(range(len(v),len(v)+len(q)))); v+=[fn(a/60+.5,b/30+.5) for a,b in q]; c.append(k)
    return m.add(v,f,c,.8,True)
@model
def gull(): m=M(); m.blob(0,0,0,.32,.09,.09,'#f7f7f4',1,0,1); m.add([(.14,0,.03),(-.14,0,.03),(-.12,.4,.1),(.1,.45,.1),(-.18,.95,.02),(.14,-0,.03)],[(0,1,2,3),(3,2,4)],'#c9cfd6'); m.add([(.14,0,.03),(-.14,0,.03),(-.12,-.4,.1),(.1,-.45,.1),(-.18,-.95,.02)],[(1,0,3,2),(2,3,4)],'#c9cfd6'); return m
# ---------- ships (bow +x, waterline z=0)
def hull(m,L,B,D,F,c,deck='#a98a5c',sheer=.12,full=.55,stern=.7,n=22,wale='#4a3222',trans=1.,bowrake=.12,k=1.):
    """D draught, F freeboard. planks shade, deck inset with bulwark"""
    rings=[]; nr=13
    for j in range(n+1):
        u=j/n; x=(u-.5)*L; w=(sin(pi*min(1,u/full*.5)) if u<full else 1)
        bw=(1-((u-full)/(1-full))**2.4) if u>full else (stern+(1-stern)*sin(pi/2*u/full)); bw=max(bw,.02)
        sh=F*(1+sheer*6*(2*u-1)**2*(1.1 if u>.5 else .9)); kl=-D*(1 if u<.86 else 1-((u-.86)/.14)**2*.9); r=[]
        for i in range(nr):
            a=(i/(nr-1)-.5)*pi; y=sin(a); z=-cos(a); yy=np.sign(y)*abs(y)**.62*B/2*bw; t=(z+1); zz=kl+(sh-kl)*t**1.25 if abs(y)<1 else sh; r.append((x+(bowrake*L*((zz-kl)/(sh-kl+1e-6))*max(0,(u-.8)/.2)**2),yy,zz))
        rings.append(r)
    c0=hx(c) if isinstance(c,str) else c; f=lambda j,i:tuple(q*(1.08 if (min(i,nr-2-i))%2 else .92) for q in c0) if min(i,nr-2-i)!=1 else hx(wale)
    m.loft(rings,f,close=False,caps=False,k=k)
    m.add(rings[0],[tuple(range(nr))],c0); dk=[]
    for r in rings: z=r[0][2]-F*.42; dk.append([(r[0][0],r[0][1]*.93,z),(r[-1][0],r[-1][1]*.93,z)])
    m.loft(dk,deck,close=False,caps=False,smooth=False)
    for s in(0,-1): m.loft([[(r[s][0],r[s][1]*q,r[s][2]+dz) for q,dz in((1.02,0),(1.02,.14*F**.3),(.95,.14*F**.3),(.95,-F*.3))] for r in rings],wale,close=False,caps=False,smooth=False)
    return rings
def sqsail(m,x,z0,z1,w0,w1,c='#ece1c4',belly=.16,stripe=None,ang=0):
    def fn(u,v): z=z0+(z1-z0)*v; w=w0+(w1-w0)*v; y=(u-.5)*w; b=belly*(w0+w1)/2*sin(pi*u)**.7*(sin(pi*min(1,v*1.02))**.6)*(1-.25*v); z-=.05*(z1-z0)*sin(pi*u)*(1-v)*-1; return (x+b*cos(ang)-y*sin(ang)*.0+ -y*sin(ang),y*cos(ang)+b*sin(ang),z)
    m.grid(fn,10,7,(lambda u,v:hx(stripe) if int(u*10)%2 else hx(c)) if stripe else (lambda u,v:tuple(q*(.95+.07*((int(u*10))%2)) for q in hx(c))),k=.8)
    m.cyl((x+(w1/2)*sin(ang),-w1/2*cos(ang),z1),(x-(w1/2)*sin(ang),w1/2*cos(ang),z1),.03*w1**.5+.05,.03*w1**.5+.05,'#5a4128',6)
def mast(m,x,h,r=.25,y=0,z=0,c='#6e5133',rake=0): m.cyl((x,y,z),(x-rake*h,y,h),r,r*.5,c,8)
def rig(m,a,b,r=.035,c='#3a2c20'): m.cyl(a,b,r,r,c,3,smooth=False,cap=False)
def flag(m,x,y,z,w,h,cols,mode='h'):
    n=8; m.grid(lambda u,v:(x-u*w,y+.12*h*sin(u*7)*u,z+(v-1)*h-.1*h*sin(u*6)*u),n,6,lambda u,v:hx(cols(u,v)) ,k=.8)
@model
def galley():
    m=M(); hull(m,34,5.2,1.0,1.5,'#8a4a2c',stern=.5,sheer=.07,wale='#d9b24a'); m.box(0,0,1.0,24,6.6,.25,'#9b7a4c'); m.box(18.6,0,1.5,6,.35,.35,'#5a4128')
    for i in range(15):
        x=-10+i*1.45
        for s in(-1,1): m.cyl((x,s*2.6,1.5),(x-1.1,s*8.6,-.35),.055,.05,'#c9a870',4,smooth=False); m.box(x-1.12,s*8.9,-.45,.12,1.5,.32,'#c9a870'); m.blob(x,s*1.7,1.75,.22,.22,.36,('#9c3b2e','#caa24b','#3f5a86')[i%3],1,0,1); m.blob(x,s*1.7,2.22,.13,.13,.15,'#d9ab86',1,0,1)
        for s in(-1,1): m.cyl((x+.7,s*3.35,1.5),(x+.7,s*3.45,1.5),.42,.42,('#c8372d','#e8d9a8')[i%2],10)
    mast(m,2.5,15,.3); a=(10,0,6.5);b=(-9,0,19); m.cyl(a,b,.16,.08,'#6e5133',6); 
    def f(u,v): p=Vector(a).lerp(Vector(b),u); q=Vector((-7.5,0,3.2)); r=p.lerp(q,v*(.2+.8*u)); w=1.9*sin(pi*u)*sin(pi*min(1,v*.98)); return (r.x,r.y-w,r.z)
    m.grid(f,12,8,lambda u,v:hx('#c8372d') if int(u*12)%3==0 else hx('#efe4c8'),k=.8); m.box(-14,0,2.0,5.5,4.2,.25,'#d9b24a'); m.grid(lambda u,v:(-16.8+u*5.6,(v-.5)*4.6,2.3+2.4*sin(pi*v)),5,8,lambda u,v:hx('#b8322a') if int(u*5)%2 else hx('#e2b84c'),k=.95)
    flag(m,2.3,0,17.6,4.5,2.2,lambda u,v:'#c8372d' if (u<.5)==(v<.5) else '#f2ead4'); return m
@model
def cog():
    m=M(); hull(m,22,7.4,1.9,2.6,'#7b5533',stern=.75,sheer=.16,full=.5); 
    for x,l,z in((-8.8,5,4.2),(9.6,3.6,5.0)): m.box(x,0,z,l,5.4 if x<0 else 3.6,.25,'#8d6a42'); [m.box(x-l/2+l*i/4,s*(2.7 if x<0 else 1.8),z-.9,.3,.25,2.1,'#6b4a2b') for i in range(5) for s in(-1,1)]; [m.box(x,s*(2.7 if x<0 else 1.8),z+.95,l,.2,.25,'#6b4a2b') for s in(-1,1)]
    mast(m,.5,19,.34); sqsail(m,1.1,6.2,16.2,11.5,10.5,'#efe3c4',.17); m.cyl((.5,0,17.6),(.5,0,18.9),.7,.85,'#6b4a2b',8); m.cyl((9.5,0,4.5),(15.5,0,8),.14,.08,'#6e5133',6)
    for s in(-1,1): [rig(m,(x,s*3.3,3),(.5,0,17.2),.05) for x in(-1.8,-.6)]
    rig(m,(14.5,0,7.4),(.5,0,18)); rig(m,(-10.5,0,4.6),(.5,0,18)); flag(m,.5,0,20.6,3,1.5,lambda u,v:'#f2ead4' if .36<u<.6 or .36<v<.64 else '#c8372d'); m.box(-3,0,2.0,3,2.6,1.2,'#9a7748'); [m.cyl((3+i*.9,.8*(-1)**i,1.7),(3+i*.9,.8*(-1)**i,2.7),.4,.4,'#8a6238',8) for i in range(4)]; return m
@model
def brig():
    m=M(); hull(m,30,8.2,2.4,2.9,'#54382a',stern=.72,sheer=.1,full=.52,wale='#d0a850',deck='#b8986a')
    for i in range(6): m.box(-9+i*3.3,3.95,1.5,1,.35,.8,'#2a1d16'); m.box(-9+i*3.3,-3.95,1.5,1,.35,.8,'#2a1d16')
    for x,h in((5.5,27),(-5.5,28)):
        mast(m,x,h,.32); 
        for z0,z1,w0,w1 in((6,12.4,12.5,11.5),(12.9,18.6,11.2,8.8),(19,23.2,8.6,6.2)): sqsail(m,x+.5,z0,z1,w0,w1,'#efe6cf',.13,ang=.12)
        for s in(-1,1): [rig(m,(x-q,s*4,3),(x,0,16),.05) for q in(.3,1.2,2.1)]
        rig(m,(x,0,h),(x+10,0,h-15)); m.cyl((x,0,12.4),(x,0,12.7),.9,1.1,'#4a3524',8)
    m.cyl((14,0,3.6),(24,0,7),.2,.1,'#6e5133',6); m.grid(lambda u,v:tuple((Vector((22,0,6.6)).lerp(Vector((6,0,19)),u)).lerp(Vector((12,0,5)),v)+Vector((0,-1.1*sin(pi*u)*sin(pi*v),0))),8,6,'#efe6cf',k=.8)
    m.grid(lambda u,v:(-6-u*8.5,-.8*sin(pi*u)*sin(pi*v),4.5+v*8+u*v*2.2),8,6,'#e9dfc6',k=.8); flag(m,-14.5,0,9,3.2,1.8,lambda u,v:'#23386b' if (u<.42 and v>.5 and not(.17<u<.27 or .68<v<.82)) else '#f2ead4' if (u<.42 and v>.5) else '#b8302a'); m.cyl((-14.5,0,3),(-14.5,0,9.2),.1,.06,'#6e5133',5); m.box(0,0,1.6,3.5,2.6,.9,'#8d6a42'); m.box(-11,0,1.8,4,4.2,1.7,'#8d6a42'); return m
@model
def sloop():
    m=M(); hull(m,11,3.5,.9,1.1,'#3c4a52',stern=.75,wale='#e4d8b8'); mast(m,1,10.5,.14); m.grid(lambda u,v:(.8-u*5.8,-.5*sin(pi*u)*sin(pi*v),1.7+v*(6.3+u*1.7)-u*.1),8,6,'#a8492f',k=.8); m.grid(lambda u,v:tuple(Vector((7.6,0,1.6)).lerp(Vector((1.2,0,9)),u).lerp(Vector((1.8,0,1.6)),v)+Vector((0,-.35*sin(pi*u)*sin(pi*v),0))),6,5,'#b9563a',k=.8); m.cyl((5,0,1.4),(8,0,1.7),.07,.05,'#6e5133',5); return m
@model
def yacht():
    m=M(); hull(m,11.5,3.5,.7,1.15,'#f4f5f4',stern=.8,wale='#2b5d8c',deck='#d8c7a2',sheer=.05); m.box(.3,0,.9,4.4,2.0,.7,'#f0f1f0',taper=.85); m.box(.5,0,1.15,3.6,2.05,.25,'#3a4650',k=.25); mast(m,.9,15.5,.09,c='#d8dcdf'); m.grid(lambda u,v:(.75-u*4.6*(1-v)**.75,-.35*sin(pi*u)*sin(pi*v),2.0+v*13),6,10,'#fbfbf8',k=.8); m.grid(lambda u,v:tuple(Vector((5.6,0,1.3)).lerp(Vector((1.0,0,14)),u).lerp(Vector((.6,0,1.8)),v)+Vector((0,-.45*sin(pi*u)*sin(pi*v),0))),6,6,'#f4f4ef',k=.8); return m
@model
def motoryacht():
    m=M(); hull(m,24,5.8,1.0,2.1,'#f7f8f8',stern=.92,sheer=.05,wale='#cfd4d8',deck='#d8c7a2',full=.45); m.box(-1.5,0,1.6,13,4.4,1.8,'#fbfbfb',taper=.86); m.box(-1.2,0,2.1,12.3,4.5,.8,'#222c36',k=.25,taper=.94); m.box(-2.2,0,3.4,8,3.7,1.5,'#fbfbfb',taper=.82); m.box(-1.8,0,3.75,7.2,3.72,.7,'#222c36',k=.25,taper=.9); m.box(-3.5,0,4.9,4,3.2,.18,'#fbfbfb'); m.cyl((-4.5,0,5),(-5,0,7),.12,.06,'#e8eaec',6); return m
@model
def ferry():
    m=M(); hull(m,150,23,5,10,'#f6f7f7',stern=.95,sheer=.03,full=.6,wale='#20487c',deck='#5b7f6a'); m.box(-8,0,9,118,21,8,'#fafafa',ty=.96,taper=.97); 
    for z in(10.5,13.6): m.box(-8,0,z,114,21.2,1.1,'#34475a',k=.5)
    m.box(38,0,17,18,20,5,'#fafafa',taper=.85); m.box(39,0,19,17.5,20.2,1.4,'#2a3947',k=.25); m.box(-32,0,17,12,8,9,'#20487c',taper=.8); m.box(-5,0,17,40,14,2.8,'#f0f2f2'); return m
@model
def chainferry():
    m=M(); m.box(0,0,-.6,44,15,2,'#2f6b4f'); m.box(0,0,1.4,44,14.4,.15,'#6a6d70'); [m.box(0,s*7,1.4,30,.8,4.6,'#f2efe2') for s in(-1,1)]; [m.box(0,s*7,3.2,29,.9,1.1,'#33424e',k=.5) for s in(-1,1)]; [m.box(s*24,0,.8,6,12,.4,'#57595c') for s in(-1,1)]
    for i in range(5):
        for s in(-1,1): m.box(-13+i*6.2,s*2.3,1.55,4.3,1.8,1.0,('#c23b32','#e6e8ea','#2f5f94','#5b6167','#d6a93c')[(i+s)%5],taper=.95); m.box(-13.2+i*6.2,s*2.3,2.55,2.4,1.6,.65,'#2c3742',k=.25,taper=.8)
    return m
@model
def flyboat():
    """1930s Short C-class style flying boat, wartime finish, no registration."""
    m=M(); top='#84947c'; sea='#a3b0b6'; bot='#e6ecee'; L=26.8; rings=[]
    for j in range(25):
        u=j/24; x=(.5-u)*L*-1; x=-L/2+u*L; hw=1.55*min(1,(u/.45)**.8)*(1 if u<.8 else math.sqrt(max(0.0009,1-((u-.8)/.2)**2.2))); 
        zt=2.9+ (0 if u>.4 else (.4-u)*2.4) ; zt=zt-(1.6*((u-.8)/.2)**2.4 if u>.8 else 0); zb=-.9 if u>.42 else -.9+(.42-u)*7.4+.42; zb=zb+(1.2*max(0,(u-.86)/.14)**2); zb=min(zb,zt-.5); r=[]
        for i in range(16):
            a=2*pi*i/16; y=sin(a); z=cos(a); yy=np.sign(y)*abs(y)**.8*hw; zz=(zt+zb)/2+(zt-zb)/2*(np.sign(z)*abs(z)**.75); 
            if z<-.6: yy*=.75
            r.append((x,yy,zz))
        rings.append(r)
    m.loft(rings,lambda j,i:hx((top,sea)[int(j*.42+(i if i<8 else 16-i)*.25)%2] if (i<4 or i>11) else bot),smooth=True)
    for i in range(9): [m.box(-6.2+i*1.55,s*1.53,1.15,.78,.10,.70,'#f4f6f6').box(-6.2+i*1.55,s*1.57,1.25,.56,.1,.5,'#34505f',k=.25) for s in(-1,1)]
    m.box(9.6,0,2.35,2.0,2.2,.75,'#2c3842',k=.25,taper=.75)
    def wing(x,z,span,c0,c1,th,dih=.02,cs=(top,bot)):
        for s in(-1,1):
            rr=[]
            for j in range(9):
                v=j/8; c=c0+(c1-c0)*v; c*=math.sqrt(max(.02,1-max(0,(v-.86)/.14)**2)); t=th*(1-.55*v); y=s*(span/2)*v; xx=x-(c0-c)*.3; zz=z+abs(y)*dih; rr.append([(xx+c*.35,y,zz),(xx+c*.15,y,zz+t*.55),(xx-c*.2,y,zz+t*.5),(xx-c*.65,y,zz+.02),(xx-c*.2,y,zz-t*.3),(xx+c*.15,y,zz-t*.35)])
            m.loft(rr if s>0 else rr[::-1],lambda j,i:hx((cs[0],sea)[(j+1)//3%2]) if i in(0,1,2) else hx(cs[1]))
    wing(3.2,3.1,34.7,6.2,2.6,1.05); wing(-11.2,4.3,11.5,3.0,1.6,.35)
    m.loft([[(-9.4,-.12,3.6),(-13.0,0,3.6),(-9.4,.12,3.6)],[(-11.4,-.06,8.0),(-13.3,0,7.8),(-11.4,.06,8.0)]],sea)
    for y in(-8.2,-4.1,4.1,8.2): z=3.35+abs(y)*.02; m.cyl((3.6,y,z),(6.4,y,z),.62,.66,'#b4bfc3',12); m.cyl((6.4,y,z),(6.9,y,z),.5,.25,'#3a3d3f',10); m.cyl((7.0,y,z),(7.02,y,z),1.75,1.75,'#3a3d40',18,k=.31)
    for s in(-1,1): 
        m.blob(3.4,s*12.4,.15,2.1,.42,.5,bot,2,0,1); [m.cyl((3.4+q,s*12.4,.5),(3.2+q,s*12.4,3.3),.07,.07,bot,5) for q in(-.7,.7)]
        for q,c in((0,'#b8302a'),(.8,'#f2ead4'),(1.6,'#23386b')): m.box(-7.0-q,s*1.02,2.35,.75,.12,1.1,c)
    return m
@model
def lct():
    m=M(); g='#6f7d86'; m.box(0,0,-1.0,56,11.6,3.4,g); m.box(28.5,0,.2,3,10.4,3.6,'#7c8a92',taper=.8); m.box(5,0,2.45,42,9.6,.1,'#59646b'); [m.box(4,s*5.4,2.4,44,.7,1.5,'#7c8a92') for s in(-1,1)]; m.box(-21,0,2.4,8,8,4,'#7c8a92'); m.box(-21,0,6.4,4.4,5,2,'#87959c'); m.cyl((-22,0,8),(-22,0,14),.14,.08,'#59646b',5); flag(m,-22,0,14,2.6,1.4,lambda u,v:'#b8302a' if (.4<u<.6 or .4<v<.6) else '#f2ead4')
    for i in range(5):
        for s in(-1,1): x=-10+i*7.2; m.box(x,s*2.3,2.6,5.6,2.7,1.2,'#5d6440'); m.box(x-.4,s*2.3,3.8,2.6,2.0,.8,'#666e48'); i%2==0 and m.cyl((x+.8,s*2.3,4.2),(x+4,s*2.3,4.3),.12,.1,'#4c5234',6); i%2 and m.blob(x-.4,s*2.3,3.9,2.2,1.2,1.1,'#7a7f58',1,.05,2)
    return m
@model
def lcvp():
    m=M(); g='#77868e'; m.box(0,0,-.5,11,3.3,2.1,g,ty=1.05); m.box(5.7,0,0,.5,2.9,2.2,'#87959c'); m.box(.6,0,1.3,8.6,2.7,.32,'#4a545a')
    for i in range(9):
        for s in(-.8,0,.8): m.blob(-3+i*.85,s,1.75,.24,.24,.3,'#646b47',1,0,1); m.blob(-3+i*.85,s,2.12,.19,.19,.16,'#575e3a',1,0,1)
    return m
@model
def cutter83():
    m=M(); hull(m,25,5,1.0,1.9,'#c6ccd0',stern=.85,sheer=.07,wale='#8a959b',deck='#7a858b'); m.box(2,0,1.4,7,3.2,2.0,'#d3d8db',taper=.9); m.box(2.8,0,3.3,3.4,2.6,1.6,'#d3d8db',taper=.88); m.box(3.2,0,3.9,3.1,2.62,.6,'#2c3842',k=.25,taper=.93); mast(m,1,10.5,.1,c='#8a959b'); flag(m,1,0,10.4,2.2,1.3,lambda u,v:('#2b3c73' if (u<.45 and v>.46) else ('#b8302a' if int(v*6)%2 else '#f2ead4'))); return m
@model
def balloon(): 
    m=M(); m.blob(0,0,0,9.5,3.9,3.9,'#b7bec2',3,.02,1); [m.blob(-8.4,3.1*cos(a),3.1*sin(a),2.6,1.2+.5*abs(cos(a)),1.2+.4*abs(sin(a)),'#a7afb4',2,.03,2) for a in(pi/2+2.1,pi/2-2.1,pi/2)]; return m
# ---------- camp, oil, quay clutter
@model
def belltent():
    m=M(); n=16; m.cyl((0,0,0),(0,0,.7),2.35,2.2,'#e6dec6',n,smooth=False,cap=False); m.cyl((0,0,.7),(0,0,3.4),2.2,.12,'#f0e9d4',n,smooth=False); m.add([(2.36,-.7,0),(2.36,.7,0),(1.3,0,1.9)],[(0,1,2)],'#54462f'); m.cyl((0,0,3.3),(0,0,3.8),.05,.04,'#6e5133',5)
    for i in range(n): a=2*pi*i/n; rig(m,(cos(a)*2.2,sin(a)*2.2,.7),(cos(a)*3.5,sin(a)*3.5,0),.018,'#a8976b')
    return m
@model
def flagpole():
    m=M(); m.cyl((0,0,0),(0,0,13),.09,.05,'#e8e2d2',8); m.blob(0,0,13.1,.13,.13,.13,'#d9b24a',1,0,1); unionflag(m,lambda u,v:(u*4.6,.2*sin(u*7)*u,10.2+v*2.5-.1*sin(u*6)*u)); return m
@model
def campfire(): m=M(); [m.cyl((cos(a)*.9,sin(a)*.9,.05),(-cos(a)*.1,-sin(a)*.1,.75),.09,.07,'#5a3f28',6) for a in np.linspace(0,5.2,6)]; [m.blob(cos(a)*1.25,sin(a)*1.25,.1,.22,.2,.16,'#8d8a82',1,.1,int(a*3)) for a in np.linspace(0,5.9,11)]; m.blob(0,0,.3,.4,.4,.25,'#ff9a3c',1,.1,3,k=.45); return m
@model
def wellhead():
    m=M(); g='#3d6b4a'; m.box(0,0,0,3,3,.35,'#b9b6ac'); m.cyl((0,0,.3),(0,0,3.6),.28,.24,g,8); [m.cyl((0,0,z-.12),(0,0,z+.12),.5,.5,'#c9b23c',10) for z in(1.0,2.0,3.0)]; [m.cyl((-.95*cos(a),-.95*sin(a),z),(.95*cos(a),.95*sin(a),z),.15,.15,g,8) for z,a in((1.5,0),(2.5,pi/2))]; m.cyl((.9,0,1.5),(2.6,0,.6),.12,.12,'#9aa0a2',6); m.cyl((0,-1.1,2.5),(0,-1.25,2.5),.35,.35,'#c23b32',10); return m
@model
def derrick():
    m=M(); c='#e9ebec'; H=38; m.box(0,0,0,11,9,1.0,'#8b8f90'); [m.box(x,y,1,.7,.7,6,'#c7b13c') for x in(-4,4) for y in(-3.4,3.4)]; m.box(0,0,7,10,8.4,.5,'#8b8f90'); m.box(-3,0,7.5,3.4,5,2.8,'#d9dcdd'); n=9
    P=lambda i,sx,sy:Vector((sx*(2.2-1.4*i/n)+.8,sy*(2.2-1.4*i/n),7.5+(H-7.5)*i/n))
    for i in range(n):
        for sx,sy,tx,ty in((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)): m.cyl(P(i,sx,sy),P(i+1,sx,sy),.16,.15,'#c23b32' if i%3==0 else c,5); m.cyl(P(i,sx,sy),P(i+1,tx,ty),.08,.08,c,4); m.cyl(P(i,sx,sy),P(i,tx,ty),.08,.08,c,4)
    m.box(.8,0,H,2.2,2.2,1.2,'#c7b13c'); m.cyl((.8,0,8),(.8,0,H),.1,.1,'#5a5f62',6); m.blob(.8,0,H+1.7,.3,.3,.3,'#ff4433',1,0,1,k=.45); return m
@model
def tank(): m=M(); m.cyl((0,0,0),(0,0,6.2),4.2,4.2,'#dfe3e0',20); m.cyl((0,0,6.2),(0,0,7.0),4.2,.6,'#cfd4d1',20); [m.cyl((0,0,z),(0,0,z+.15),4.26,4.26,'#b9bfbc',20) for z in(1.5,3,4.6)]; return m
@model
def cabin(): m=M(); m.box(0,0,0,9,3,2.9,'#dfe4df'); m.box(0,0,2.9,9.2,3.2,.15,'#b9bfbc'); [window(m,x,-1.5,1.1,1.1,.9,'-y') for x in(-3,0,3)]; return m
@model
def clutter():
    m=M(); r=random.Random(2)
    for i in range(9): x,y=r.uniform(-2.6,2.6),r.uniform(-1.4,1.4); h=.95; [m.cyl((x,y,z),(x,y,z+d),a,b,c,9) for z,d,a,b,c in((0,.3,.3,.37,'#8a6238'),(.3,.35,.37,.37,'#94693c'),(.65,.3,.37,.3,'#8a6238'),(.28,.06,.385,.385,'#4c4a46'),(.62,.06,.385,.385,'#4c4a46'))]
    for i in range(4): x=r.uniform(-3.4,3.4); m.box(x,r.uniform(-2,2),0,.9,.8,.75,'#a98352',rz=r.random())
    return m
@model
def codrack():
    m=M(); [m.box(0,y,1.0,6,.1,.1,'#7a5c3a') for y in(-.9,-.3,.3,.9)]; [m.cyl((x,y,0),(x,y,1.05),.07,.07,'#6a4c2e',5) for x in(-2.9,0,2.9) for y in(-1,1)]; r=random.Random(1)
    for i in range(12):
        for j in range(3): x=-2.7+i*.49; y=-.65+j*.65; m.add([(x-.16,y-.28,1.13),(x+.16,y-.28,1.13),(x+.2,y,1.2),(x-.2,y,1.2),(x,y+.33,1.13)],[(0,1,2,3),(3,2,4)],hx('#eadfc0',.85+r.random()*.2))
    return m
@model
def windmill():
    m=M(); m.cyl((0,0,-1),(0,0,10),3.6,2.5,'#cfc5ac',14); m.cyl((0,0,10),(0,0,12.4),2.8,.4,'#6b5138',14); 
    for i in range(4):
        a=i*pi/2+.35; d=Vector((0,cos(a),sin(a))); u=Vector((0,-sin(a),cos(a))); o=Vector((3.3,0,10.4)); m.cyl(o,o+d*8.5,.14,.08,'#6b5138',5); q=[o+d*1.6,o+d*8.4,o+d*8.4+u*1.7,o+d*1.6+u*1.7]; m.add(q,[(0,1,2,3)],'#e4dabf')
    return m
def build(name):
    m=MODELS[name](); me=bpy.data.meshes.new(name); me.from_pydata(m.v,[],m.f); me.update(); ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    ca=me.color_attributes.new('col','FLOAT_COLOR','CORNER'); 
    li=np.empty(len(me.loops)*4,np.float32); pl=[(p.loop_start,p.loop_total) for p in me.polygons]
    for (a,n),c,k in zip(pl,m.c,m.k): li[a*4:(a+n)*4]=[*c,k]*n
    ca.data.foreach_set('color',li); me.polygons.foreach_set('use_smooth',m.sm); ga=me.attributes.new('grp','INT','FACE'); ga.data.foreach_set('value',[g if q else -1 for g,q in zip(m.g,m.sm)])
    nr=np.zeros((len(me.loops),3),np.float32)
    for (a,n),q in zip(pl,m.nr):
        if q is not None: nr[a:a+n]=q
    me.attributes.new('nrm','FLOAT_VECTOR','CORNER').data.foreach_set('vector',nr.ravel())
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4) if any(m.sm) else None; name=='flyboat' and bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.update(); return ob
def unbury(a,vi,fi,nf,th=.10):
    """corners hidden inside a neighbouring part bake to black; give them the light of the visible corners around them"""
    a=a.copy(); bad=a<th; nv=vi.max()+1
    for _ in range(3):
        if not bad.any(): return a
        n=np.bincount(fi,~bad,nf); fm=np.bincount(fi,np.where(bad,0,a),nf)/np.maximum(n,1); ok=bad&(n[fi]>0); w=np.bincount(vi[ok],minlength=nv); vm=np.bincount(vi[ok],fm[fi][ok],nv)/np.maximum(w,1); a[ok]=vm[vi[ok]]*.88; bad&=~ok
    a[bad]=np.maximum(a[bad],.5); return a
ERAS={'Ice age':'mammoth reindeer','300 BC':'logboat paddler_a paddler_b paddler_c roundhouse jetty','1405':'galley cog soldier h_cottage h_timber h_church h_cellars windmill','1747':'brig sloop h_custom h_georgian h_mansion h_ware rider packhorse smuggler towns townsf clutter codrack','1890s':'inn cottages','1907':'scout scoutw scouts_sit scouts_sit2 belltent flagpole campfire','Wartime':'flyboat lct lcvp cutter83 balloon','Today':'wader avocet gull bungalow yacht motoryacht chainferry ferry wellhead derrick tank cabin','Landscape':'oak oak_lo pine pine_lo bush grass'}
def showfile_mesh(o,mat,full,nn):
    me=o.data
    for q in('col','ao'): me.color_attributes.remove(me.color_attributes[q])
    for q in('grp','nrm'): me.attributes.remove(me.attributes[q])
    ca=me.color_attributes.new('Colour','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.c_[np.where(full[:,:3]<=.04045,full[:,:3]/12.92,((full[:,:3]+.055)/1.055)**2.4),full[:,3]].astype(np.float32).ravel()); me.color_attributes.active_color=ca; me.color_attributes.render_color_index=0; me.normals_split_custom_set(nn.tolist())
def showfile(obs):
    """lay the set out by era for opening in Blender (exported coordinates are untouched)"""
    sc=bpy.context.scene; by={o.name:o for o in obs}; used=set(); y=0.; W_=0; sc['about']='Poole Harbour film: one row per era, real-world scale in metres'
    for n in bpy.data.materials['vcol'].node_tree.nodes:
        if n.type=='VERTEX_COLOR': n.layer_name='Colour'
    bpy.data.materials['vcol'].name='Painted colour + AO'
    for era,l in list(ERAS.items())+[('Other',' '.join(n for n in by if not any(n in v.split() for v in ERAS.values())))]:
        it=[by[n] for n in l.split() if n in by]
        if not it: continue
        col=bpy.data.collections.new(era); sc.collection.children.link(col); b={o:np.array(o.bound_box) for o in it}; it.sort(key=lambda o:np.ptp(b[o][:,0])); dep=max(np.ptp(b[o][:,1]) for o in it); x=0.; y-=dep/2
        for o in it: c=b[o]; w=np.ptp(c[:,0]); o.location=(x-c[:,0].min(),y-(c[:,1].min()+c[:,1].max())/2,0); x+=w+max(1.5,w*.18); [q.objects.unlink(o) for q in list(o.users_collection)]; col.objects.link(o); o.name=o.name.replace('h_','house_').replace('_lo',' (far)').replace('_',' ').title(); o.data.name=o.name
        t=bpy.data.curves.new(era,'FONT'); t.body=era; t.size=7; t.align_x='RIGHT'; t=bpy.data.objects.new('Label '+era,t); t.location=(-6,y-2,0); col.objects.link(t); W_=max(W_,x); y-=dep/2+6
    sc.collection.objects.link(s_:=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN'))); s_.data.energy=3.5; s_.rotation_euler=(.75,.2,.5); cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera')); sc.collection.objects.link(cam); cam.data.clip_end=5000; cam.data.lens=40; mid=Vector((W_*.45,y*.5,0)); D=max(W_,-y)*1.15; cam.location=mid+Vector((0,-D*.80,D*.72)); cam.rotation_euler=(mid-cam.location).to_track_quat('-Z','Y').to_euler(); sc.camera=cam
    wn=sc.world; wn.color=(.55,.68,.80); sc.render.resolution_x=1920; sc.render.resolution_y=1080
    for scr in bpy.data.screens:
        for a in scr.areas:
            for v in a.spaces:
                if v.type=='VIEW_3D': v.shading.type='SOLID'; v.shading.color_type='VERTEX'; v.clip_end=5000; v.region_3d and setattr(v.region_3d,'view_location',mid); v.region_3d and setattr(v.region_3d,'view_distance',D); v.region_3d and setattr(v.region_3d,'view_rotation',cam.rotation_euler.to_quaternion())
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'poole_models.blend'),compress=True)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.world=bpy.data.worlds.new('w')
    names=ONLY or list(MODELS); obs=[build(n) for n in names]; gx=0
    for i,o in enumerate(obs): o.location=((i%9)*400,(i//9)*400,0)
    mat=bpy.data.materials.new('vcol'); mat.use_nodes=True; nt=mat.node_tree; vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='col'; nt.links.new(vc.outputs[0],nt.nodes['Principled BSDF'].inputs[0])
    for o in obs:
        o.data.materials.append(mat); ao=o.data.color_attributes.new('ao','FLOAT_COLOR','CORNER'); o.data.color_attributes.active_color=ao; o.data.attributes.active_color=ao
    sc.world.light_settings.distance=6; sc.render.bake.target='VERTEX_COLORS'
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    idx=json.load(open(OUT+'/models.json')) if ONLY and os.path.exists(OUT+'/models.json') else {}; blob={}
    if idx: raw=open(OUT+'/models.bin','rb').read(); blob={k:raw[v[0]:v[0]+v[1]*28] for k,v in idx.items()}
    for o in obs:
        me=o.data; me.calc_loop_triangles(); nl=len(me.loops); lt=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',lt); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        nn=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',nn); nn=nn.reshape(-1,3); nr=np.empty(nl*3,np.float32); me.attributes['nrm'].data.foreach_get('vector',nr); nr=nr.reshape(-1,3); nq=(nr**2).sum(1)>.2; nn[nq]=nr[nq]; c=np.empty(nl*4,np.float32); me.color_attributes['col'].data.foreach_get('color',c); c=c.reshape(-1,4); a=np.empty(nl*4,np.float32); me.color_attributes['ao'].data.foreach_get('color',a); a=a.reshape(-1,4)[:,0]
        # smooth surfaces: share colour and occlusion between the corners that meet at a vertex
        gf=np.empty(len(me.polygons),np.int32); me.attributes['grp'].data.foreach_get('value',gf); lp=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_total',lp); gl=np.repeat(gf,lp); q=gl>=0
        if q.any(): _,iv=np.unique(vi[q].astype(np.int64)*100000+gl[q],return_inverse=True); ct=np.bincount(iv); a[q]=(np.bincount(iv,a[q])/ct)[iv]; [c.__setitem__((q,h),(np.bincount(iv,c[q,h])/ct)[iv]) for h in range(3)]
        a=unbury(a,vi,np.repeat(np.arange(len(lp)),lp),len(lp)); NN=nn; k=c[:,3]; full=np.c_[c[:,:3]*np.where((k<.6)&(k>.35),1,.42+.58*np.clip(a*1.05,0,1))[:,None],np.ones(nl)].astype(np.float32)
        p=co[vi][lt]; n=nn[lt]; c=c[lt]; a=np.clip(a[lt]*1.05+.0,0,1); k=c[:,3]; aa=np.where((k<.6)&(k>.35),1,.42+.58*a); rgb=c[:,:3]*aa[:,None]
        rec=np.zeros(len(p),dtype=[('p','<f4',3),('n','i1',4),('c','u1',4),('k','<f4'),('x','<f4')]); rec['p']=np.c_[p[:,0],p[:,2],-p[:,1]]; rec['n'][:,:3]=np.round(np.c_[n[:,0],n[:,2],-n[:,1]]*127); rec['c']=np.round(np.c_[rgb,np.ones(len(p))].clip(0,1)*255); rec['k']=k; blob[o.name]=rec.tobytes()
        if not ONLY: showfile_mesh(o,mat,full,NN)
    if not ONLY: showfile(obs)
    off=0; idx={}
    with open(OUT+'/models.bin','wb') as f:
        for k,b in blob.items(): idx[k]=[off,len(b)//28]; off+=len(b); f.write(b)
    json.dump(idx,open(OUT+'/models.json','w')); print(len(idx),'models',off>>20,'MB', {k:v[1]//3 for k,v in idx.items()})
