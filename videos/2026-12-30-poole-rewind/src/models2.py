"""Second-pass Poole models (horses, scouts, galley, Custom House, bell tent, cog): these replace the ones of the same name in models.py.
python3 models2.py <out_dir> [only,names]  ->  models.bin + models.json + models2.blend"""
import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import models as m0
from models import *
from models import R as _R0
from mathutils import Matrix
MINE=[]
def mine(f): MINE.append(f.__name__); return model(f)
V=Vector
def mix(a,b,t): a=hx(a) if isinstance(a,str) else a; b=hx(b) if isinstance(b,str) else b; return tuple(p+(q-p)*t for p,q in zip(a,b))
def skin_(m,rings,c,k=1.,close=True,caps=True,smooth=True,blend=False):
    """rings of points, outward when they run u->t x u. c: colour, list per ring gap, or f(j,i). blend: colours melt into each other"""
    n=len(rings[0]); N=n if close else n-1; v=[p for r in rings for p in r]; J=len(rings)-1
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(J) for i in range(N)]
    cs=[(c(j,i) if callable(c) else c[min(j,len(c)-1)] if isinstance(c,list) else c) for j in range(J) for i in range(N)]
    cs=[hx(q) if isinstance(q,str) else tuple(q) for q in cs]; m.add(v,f,cs,k,smooth,one=blend)
    if caps: m.add(rings[0],[tuple(range(n))[::-1]],cs[0],k); m.add(rings[-1],[tuple(range(n))],cs[-1],k)
def tube(m,pts,rad,c,n=8,k=1.,caps=True,blend=False,T=None,ref=None):
    pts=[V(p) for p in pts]; L=len(pts); rs=[]; u=None
    for i,p in enumerate(pts):
        t=((pts[min(i+1,L-1)]-p).normalized()+(p-pts[max(i-1,0)]).normalized()).normalized()
        if u is None: u=V(ref) if ref else V((0,0,1)) if abs(t.x)>.75 else V((1,0,0))
        u=(u-t*u.dot(t)).normalized(); w=t.cross(u); r=rad[i] if isinstance(rad,(list,tuple)) else rad; a,b=r if isinstance(r,(list,tuple)) else (r,r)
        q=[p+u*a*cos(2*pi*h/n)+w*b*sin(2*pi*h/n) for h in range(n)]; rs.append([T(x) for x in q] if T else q)
    skin_(m,rs,c,k,caps=caps,blend=blend)
def quadp(m,p,c,k=1.): m.add(p,[tuple(range(len(p)))],c,k)
# ---------- horses
BODY=[(-1.11,1.40,0,.07,.05),(-1.05,1.35,0,.23,.17),(-.92,1.325,0,.345,.275),(-.71,1.315,0,.385,.325),(-.45,1.325,0,.32,.30),(-.15,1.295,0,.33,.325),(.15,1.285,0,.345,.32),(.40,1.31,0,.365,.27),(.60,1.38,18,.365,.225),(.76,1.50,40,.29,.175),(.90,1.67,54,.225,.135),(1.04,1.85,57,.18,.11),(1.17,2.01,50,.15,.095),(1.29,2.10,28,.125,.085),(1.35,2.12,0,.08,.06)]
HEAD=[(1.255,2.13,-42,.07,.055),(1.33,2.055,-42,.145,.098),(1.42,1.965,-42,.15,.104),(1.52,1.87,-42,.115,.082),(1.62,1.78,-42,.085,.066),(1.70,1.71,-42,.08,.068),(1.745,1.67,-42,.062,.056),(1.765,1.65,-42,.03,.03)]
def horse2(m,c,dark='#1b120c',nod=0.,seed=1,blaze=0,legn=8):
    r=random.Random(seed); P0=(.60,1.40)
    def ring(q,w,n):
        x,z,th,h,b=q; d=nod*w; th=th*pi/180+d; dx,dz=x-P0[0],z-P0[1]; x=P0[0]+dx*cos(d)-dz*sin(d); z=P0[1]+dx*sin(d)+dz*cos(d)
        return [V((x-sin(th)*h*cos(a),-b*(1-.10*cos(a))*sin(a),z+cos(th)*h*cos(a))) for a in [2*pi*i/n for i in range(n)]]
    wt=[0]*8+[.15,.45,.75,.95,1,1,1]; lite=mix(c,'#c79a6a',.16)
    B=[ring(q,w,14) for q,w in zip(BODY,wt)]; skin_(m,B,lambda j,i:mix(c,dark,.28) if 4<i<9 else (lite if i in(0,13) else c),blend=True)
    H=[ring(q,1,12) for q in HEAD]; skin_(m,H,lambda j,i:mix(c,dark,[0,0,.1,.35,.7,.85,.9][j]),blend=True)
    if blaze: up=(H[2][0]-H[2][6]).normalized()*.012; skin_(m,[[H[j][0]+up+V((0,q*wd,-abs(q)*.012)) for q in(1,0,-1)] for j,wd in((1,.012),(2,.040),(3,.028),(4,.022),(5,.03))],'#d9cfc0',close=False,caps=False)
    def hp(x,y,z): d=nod; dx,dz=x-P0[0],z-P0[1]; return V((P0[0]+dx*cos(d)-dz*sin(d),y,P0[1]+dx*sin(d)+dz*cos(d)))
    for s in(-1,1):
        tube(m,[hp(1.25,s*.055,2.17),hp(1.265,s*.075,2.27),hp(1.29,s*.07,2.37)],[(.03,.035),(.028,.034),.004],c,5); m.blob(*hp(1.435,s*.098,2.02),.022,.012,.02,'#0b0806',1,0,1); m.blob(*hp(1.705,s*.062,1.735),.018,.01,.014,'#0b0806',1,0,1)
        f=.05*s; col=[c,c,c,mix(c,dark,.35),mix(c,dark,.7),dark,dark]
        tube(m,[(.47,s*.165,1.36),(.50,s*.175,1.17),(.53+f*.4,s*.185,.96),(.56+f,s*.18,.62),(.56+f*1.4,s*.175,.55),(.555+f*1.7,s*.175,.33),(.56+f*2,s*.175,.155),(.60+f*2,s*.175,.075)],[(.13,.09),(.185,.135),(.115,.085),(.062,.058),(.055,.052),(.04,.036),(.052,.046),(.045,.045)],col,legn,blend=True)
        tube(m,[(-.74,s*.16,1.40),(-.72,s*.19,1.22),(-.68-f*.4,s*.20,.98),(-.79-f,s*.185,.73),(-.92-f*1.3,s*.175,.57),(-.90-f*1.3,s*.175,.33),(-.885-f*1.3,s*.175,.155),(-.84-f*1.3,s*.175,.075)],[(.17,.12),(.255,.165),(.17,.12),(.09,.068),(.066,.05),(.042,.036),(.053,.046),(.045,.045)],col,legn,blend=True)
        for hx_ in(.60+f*2,-.84-f*1.3): m.cyl((hx_-.005,s*.175,.085),(hx_+.025,s*.175,0),.05,.074,'#0f0b08',legn,cap=False)
    # mane: ragged locks both sides of the crest, forelock, full tail
    cr=[B[j][0] for j in range(8,14)]; ou=[(cr[min(i+1,5)]-cr[max(i-1,0)]).normalized() for i in range(6)]; K=11
    for s in(-1,1):
        top=[];low=[]
        for q in range(K+1):
            e=q/K*5; j=min(4,int(e)); p=cr[j].lerp(cr[j+1],e-j); t=ou[j].lerp(ou[j+1],e-j); up=V((-t.z,0,t.x)); w=(BODY[8+j][4]*(1-e+j)+BODY[9+j][4]*(e-j)); top.append(p+up*.035); low.append(p-up*(.15+.05*r.random()+(.05 if q%2 else 0))+V((-.03,s*(w*1.02+.035),-.03)))
        mid=[a.lerp(b,.42)+V((0,s*(.38*abs(b.y)+.02),.0)) for a,b in zip(top,low)]; rr=[list(z) for z in zip(top,mid,low)]
        skin_(m,rr if s<0 else [q[::-1] for q in rr],lambda j,i:mix(dark,c,.12*(j%2)),close=False,caps=False,blend=True)
    m.add([hp(1.27,-.05,2.2),hp(1.27,.05,2.2),hp(1.42,.0,2.02),hp(1.39,0,2.12)],[(0,2,3),(2,1,3),(0,3,1)],dark)
    tube(m,[(-1.05,0,1.54),(-1.14,0,1.53),(-1.225,.01,1.36),(-1.25,.02,1.05),(-1.23,.01,.74),(-1.20,0,.52)],[.035,.05,(.065,.075),(.075,.09),(.06,.07),.008],[dark,dark,mix(dark,c,.2),dark,dark],7,blend=True)
    return hp
def over(m,x0,x1,off,A,c,n=8,nx=3,edge=None,dz=None):
    """cloth or leather lying over the back between x0 and x1, down to angle A each side"""
    X=[q[0] for q in BODY[:8]]; rs=[]
    for i in range(nx+1):
        x=x0+(x1-x0)*i/nx; z,h,w=[np.interp(x,X,[q[k] for q in BODY[:8]]) for k in(1,3,4)]
        rs.append([V((x,-(w*(1-.10*cos(a))+off)*sin(a),z+(h+off)*cos(a)+(dz(i/nx) if dz else 0)*max(0,cos(a*1.3)))) for a in np.linspace(-A,A,n+1)])
    skin_(m,rs,(lambda j,i:edge if edge and (i in(0,n-1) or j in(0,nx-1)) else c),close=False,caps=False)
def sack(m,x,y,z,rx,ry,rz,c='#c3a878',seed=1,n=9):
    pr=[(-1,.50),(-.88,.86),(-.35,1.05),(.25,.98),(.62,.74),(.78,.34),(.86,.24),(1.0,.40)]; rs=[]
    for h,w in pr: rs.append([V((x+rx*w*cos(a)*(1+.07*noise.noise(V((cos(a)*2,h*2,seed)))*2),y+ry*w*sin(a)*(1+.10*noise.noise(V((sin(a)*2,h*2,seed+5)))*2),z+rz*h)) for a in [2*pi*i/n for i in range(n)]])
    skin_(m,rs,lambda j,i:'#4e3a22' if j==5 else mix(c,'#6b5434',.30*(j<1)+.10*((i+seed)%3==0)),blend=False)
# ---------- people
def figure(m,H,lean,legs,arms,shirt='#c2ad7c',shorts='#4a5372',skin='#d9a581',hair='#4a3423',sock='#59664c',boot='#2f2118',hat=None,hc='#8a6b42',scarf=None,S=1.,build_=1.,rider=0,face=0.,belt='#3b2a1b',sleeve=1,hd=1.):
    H=V(H); up=V((sin(lean),0,cos(lean))); fw=V((cos(lean),0,-sin(lean))); bw=build_
    P=lambda h,x,y:H+(up*h+fw*x)*S+V((0,y*S,0))
    # legs: skin/breeches, socks/boots, feet
    for q,(kn,an,yaw) in zip((-1,1),legs):
        kn=V(kn);an=V(an); hp=H+V((.0,q*.078*S,-.02*S)); d=(an-kn); e=(kn-hp); top=kn+d*.20
        bk=(d.normalized()-e.normalized())*.012*S*-1
        if rider:
            tube(m,[hp,hp+e*.5,kn-e*.10,kn+d*.05],[.115*S,.10*S,.075*S,.066*S],shorts,9); tube(m,[kn-e*.12,kn+d*.10,kn+d*.38,kn+d*.8,an],[.092*S,.082*S,.076*S,.056*S,.056*S],[mix(boot,'#6b4a30',.45),boot,boot,boot],9)
        else:
            tube(m,[hp+e*.50,kn-e*.18,kn+bk,kn+d*.14,kn+d*.22,kn+d*.25,kn+d*.36,kn+d*.42,kn+d*.78,an],[r*S for r in(.060,.060,.056,.049,.050,.060,.060,.055,.038,.037)],[skin,skin,skin,skin,mix(sock,'#ffffff',.18),mix(sock,'#ffffff',.18),mix(sock,'#000000',.15),sock,sock],9)
            tube(m,[hp+e*.02,hp+e*.35,hp+e*.70,hp+e*.80],[(.070*S,.055*S),(.094*S,.078*S),(.088*S,.082*S),(.090*S,.085*S)],[shorts,shorts,mix(shorts,'#000000',.2)],10)
            tube(m,[an-d*.12,an+V((0,0,-.03*S))],[.050*S,.047*S],boot,8)
        c,s=cos(yaw),sin(yaw); base=an.z-.075*S; F=lambda x,z:V((an.x+x*S*c,an.y+x*S*s,base+z*S))
        tube(m,[F(-.062,.04),F(-.045,.045),F(.03,.047),F(.10,.034),F(.155,.027),F(.18,.022)],[(.022*S,.022*S),(.045*S,.038*S),(.047*S,.043*S),(.034*S,.048*S),(.027*S,.040*S),(.012*S,.016*S)],boot,8,ref=(0,0,1))
    # trunk
    N=14; tr=[(-.075,.075,.085),(-.045,.105,.135),(.02,.108,.146),(.10,.098,.132),(.105,.104,.138),(.14,.104,.138),(.145,.098,.134),(.25,.112,.150),(.345,.112,.166),(.405,.098,.158),(.445,.074,.118),(.475,.052,.062),(.50,.045,.047)]
    rr=[[P(h,ax*bw*cos(a)*(1.06 if cos(a)>0 else .94),ay*bw*sin(a)) for a in [2*pi*i/N for i in range(N)]] for h,ax,ay in tr]
    skin_(m,rr,[shorts]*3+[belt]*3+[shirt]*6)
    if not rider: quadp(m,[P(h,.108,y) for h,y in((.105,-.018),(.105,.018),(.14,.018),(.14,-.018))],'#c9a24a')
    tube(m,[P(.44,0,0),P(.56,.012,0)],[.047*S,.043*S],skin,8,caps=False)
    # arms
    for q,(el,ha) in zip((-1,1),arms):
        el=V(el);ha=V(ha); sh=P(.395,0,q*.150*bw); a=el-sh; b=ha-el; w=ha-b.normalized()*.075*S; k=b.normalized()
        if sleeve: tube(m,[sh-a*.06+V((0,0,.012*S)),sh+a*.18,sh+a*.6,el,el+b*.45,w,w+k*.001],[r*S*bw for r in(.050,.066,.054,.049,.046,.046,.030)],[shirt]*5+[mix(shirt,'#000000',.35)],9)
        else: tube(m,[sh-a*.06+V((0,0,.012*S)),sh+a*.18,sh+a*.6,sh+a*.88,sh+a*.96,el],[r*S for r in(.036,.052,.045,.050,.050,.033)],[shirt,shirt,mix(shirt,'#ffffff',.12),mix(shirt,'#ffffff',.12),skin],9); tube(m,[sh+a*.9,el,el+b*.3,w],[r*S for r in(.031,.033,.032,.021)],skin,8)
        tube(m,[w-k*.01*S,w+k*.03*S,w+k*.065*S,w+k*.095*S],[(.022*S,.022*S),(.024*S,.036*S),(.022*S,.034*S),(.010*S,.016*S)],skin,7)
    # head
    hb=P(.535,.018,0); cy,sy=cos(face),sin(face); Q=lambda x,y,z:hb+V((x*cy-y*sy,(x*sy+y*cy)*(1+(hd-1)*.4),z))*S*hd; n=12
    hr=[(-.012,.045,-.03,.032),(.006,.074,-.04,.046),(.04,.083,-.062,.060),(.082,.086,-.088,.070),(.122,.083,-.100,.075),(.158,.086,-.098,.075),(.195,.068,-.082,.063),(.217,.03,-.045,.030)]
    skin_(m,[[Q((a_+b_)/2+(a_-b_)/2*cos(a),w*sin(a),z) for a in [2*pi*i/n for i in range(n)]] for z,a_,b_,w in hr],skin)
    m.add([Q(.080,0,.125),Q(.080,-.016,.074),Q(.080,.016,.074),Q(.110,0,.082)],[(0,1,3),(0,3,2),(1,2,3)],mix(skin,'#ffffff',.06))
    for q in(-1,1):
        quadp(m,[Q(.0865-.012*(y>.03),q*y,z) for y,z in((.021,.113),(.041,.112),(.041,.126),(.021,.128))][::q],'#2a1a12'); quadp(m,[Q(.090-.014*(y>.03),q*y,z) for y,z in((.014,.139),(.050,.138),(.050,.147),(.014,.146))][::q],hair); m.blob(*Q(-.008,q*.076,.098),.018*S,.011*S,.026*S,skin,1,0,1)
    quadp(m,[Q(.0868,-.02,.044),Q(.0868,.02,.044),Q(.0872,.018,.052),Q(.0872,-.018,.052)],'#9a5546')
    # hair cap: open shell, high at the brow and low at the nape
    hs=[]
    for f in(0,.35,.7,1):
        g=[]
        for i in range(n+1):
            a=2*pi*i/n; lo=.150 if cos(a)>.6 else (.095 if cos(a)>-.2 else .045); z=lo+(.232-lo)*f; w=(1-max(0,(z-.12)/.115)**2.6)**.5 if z>.12 else 1-.12*(.12-z)/.08; g.append(Q(-.008+.101*w*cos(a),.085*w*sin(a),z))
        hs.append(g)
    skin_(m,hs,hair,caps=False,close=False)
    if scarf:
        tube(m,[P(.425,.01,0),P(.455,.012,0),P(.50,.012,0)],[(.092*S,.118*S),(.078*S,.090*S),(.056*S,.058*S)],[mix(scarf,'#000000',.12),scarf],12,caps=False); m.blob(*P(.415,.112,0),.022*S,.022*S,.022*S,mix(scarf,'#000000',.2),1,0,1)
        for q in(-1,1): m.add([P(.415,.118,q*.004),P(.30,.142,q*.048),P(.285,.136,q*.010)],[(0,1,2)],scarf)
        m.add([P(.455,-.07,-.095),P(.455,-.07,.095),P(.27,-.125,0)],[(0,2,1)],scarf)
    if hat=='brim':
        n=18; z0=.158; A=[2*pi*i/n for i in range(n)]; cu=lambda a:.016*sin(a)**2*1.6-.012*cos(a)
        skin_(m,[[Q(-.01+r*cos(a)*1.02,r*sin(a),z0+dz+cu(a)*r/.18) for a in A] for r,dz in((.085,-.004),(.186,-.006),(.188,.004),(.095,.010))],[mix(hc,'#000000',.3),hc,hc],caps=False)
        skin_(m,[[Q(-.01+r*1.08*cos(a)*(1-pn*.22*cos(2*a)**2),r*.94*sin(a)*(1-pn*.22*cos(2*a)**2),z0+z) for a in A] for r,z,pn in((.094,.004,0),(.093,.030,0),(.090,.031,0),(.082,.075,.3),(.055,.112,1),(.012,.120,0))],['#2a1d12','#2a1d12',hc,hc,mix(hc,'#000000',.12)])
    if hat=='tri':
        n=24; z0=.150; A=[2*pi*i/n for i in range(n)]; li=lambda a:1-abs(cos(1.5*a))**1.2
        br=lambda t,a:.088+(.137-.105*li(a))*t; skin_(m,[[Q(-.01+br(t,a)*cos(a),br(t,a)*sin(a),z0+.01*t+.115*li(a)*t**1.3) for a in A] for t in(0,.55,1)],[hc,mix(hc,'#ffffff',.10)],caps=False)
        skin_(m,[[Q(-.01+r*1.05*cos(a),r*.95*sin(a),z0+z) for a in A[::2]] for r,z in((.092,-.01),(.092,.05),(.075,.09),(.03,.105))],hc)
    return P,Q
@mine
def rider():
    m=M(); c='#5a3a26'; hp=horse2(m,c,seed=2); le='#5b3620'
    over(m,-.42,.30,.016,1.25,'#6d2a24',edge='#b08a45',nx=4); over(m,-.24,.22,.034,.95,le,nx=5,dz=lambda t:.075*(2*t-1)**2+.01)
    tube(m,[V((.02,-(.324+.012)*sin(a)*(1-.10*cos(a)),1.289+(.338+.012)*cos(a))) for a in np.linspace(-pi,pi,13)],.022,'#2b1a10',4,caps=False)
    wool='#343c55'; H=(-.03,0,1.70); S=1.17; arm=[((.12,-.36,2.04),(.31,-.352,2.40)),((.05,.31,1.93),(.28,.13,1.90))]
    P,Q=figure(m,H,.03,[((.33,-.40,1.44),(.17,-.43,.98),-.12),((.33,.40,1.44),(.17,.43,.98),.12)],arm,shirt=wool,shorts='#6a5a45',boot='#1a120d',hair='#2c1d13',hat='tri',hc='#1c1a1c',scarf='#97332b',S=S,build_=1.14,rider=1,belt='#20160f',face=-.15)
    # skirts of the riding coat, split at the front, lying over saddle and thighs
    A=np.linspace(.62,2*pi-.62,17); sk=lambda f,a:V((-.03+(.125+.30*f)*cos(a)*(1 if cos(a)<0 else .75),(.165+(.33 if abs(sin(a))>.3 else .30)*f**.8)*sin(a),1.86-f*(.22+.30*abs(sin(a))**1.5)))
    skin_(m,[[sk(f,a) for a in A][::-1] for f in(0,.35,.7,1)],lambda j,i:mix(wool,'#000000',.10*(i%2)),close=False,caps=False)
    for i in range(4): m.blob(*P(.17+i*.062,.128,.022),.012,.012,.012,'#c9a24a',1,0,1)
    # torch: flame stays where the film adds its glow
    tube(m,[(.285,-.35,2.20),(.315,-.353,2.55),(.348,-.36,2.92)],[.018,.021,.026],'#6a4a2e',6); tube(m,[(.342,-.359,2.86),(.350,-.36,2.96),(.356,-.36,3.05)],[.034,.05,.042],'#2a1c12',7)
    m.blob(.36,-.36,3.14,.07,.07,.17,'#ffb347',2,.14,1,k=.45); m.blob(.352,-.36,3.09,.052,.052,.09,'#ffe08a',1,0,2,k=.45)
    # tack
    for s in(-1,1):
        tube(m,[hp(1.655,s*.075,1.775),V((1.05,s*.17,1.72)),V((.62,s*.16,1.80)),V((.27,.13+s*.02,1.90))],.011,'#1d130c',4); tube(m,[hp(1.29,s*.088,2.15),hp(1.48,s*.103,1.93),hp(1.63,s*.078,1.79)],.012,'#1d130c',4,caps=False)
        tube(m,[(.14,s*.385,1.50),(.19,s*.44,1.20),(.20,s*.445,.98)],.012,'#1d130c',4,caps=False); tube(m,[(.20,s*.385,.92),(.20,s*.385,.895),(.20,s*.485,.895),(.20,s*.485,.92)],.011,'#8a8a86',4)
        sack(m,-.60,s*.445,1.25,.27,.165,.37,seed=3+s)
    tube(m,[(-.60,s*.46,1.52+0*s) if abs(s)==1 else (-.60,s*.42,1.70) for s in(-1,-.5,0,.5,1)],.02,'#4e3a22',5); tube(m,[(-.40,-.30,1.72),(-.40,0,1.76),(-.40,.30,1.72)],.075,'#6f6a58',8,ref=(0,0,1)); return m
@mine
def packhorse():
    m=M(); horse2(m,'#80573a',nod=-.34,seed=5,blaze=1,legn=7); over(m,-.62,.36,.018,1.15,'#6f6248',n=8,nx=3,edge='#54482f')
    for x in(-.42,.14):
        for s in(-1,1): tube(m,[(x,s*.30,1.52),(x,-s*.10,1.86)],.022,'#6b4a2b',4)
        for s in(-1,1): sack(m,x+.01,s*.47,1.28,.27,.18,.38,'#c6ab7a' if x<0 else '#b8996a',int(7+x*10+s),n=8)
    for s in(-1,1): tube(m,[(-.52,s*.09,1.80),(.24,s*.09,1.80)],.02,'#6b4a2b',4)
    tube(m,[(-.14,-.47,1.62),(-.14,-.2,1.73),(-.14,.2,1.73),(-.14,.47,1.62)],.016,'#3d2c1a',4); return m
# ---------- scouts of 1907
def staff(m,x,y,h=1.62,dx=0,x1=None,y1=None,z0=0): tube(m,[(x,y,z0),(x+dx if x1 is None else x1,y if y1 is None else y1,h)],[.016,.015],'#a67c4a',6)
KB=dict(hat='brim',scarf='#2f6b4a',build_=.90,hd=1.17)
@mine
def scout():
    m=M(); figure(m,(0,0,.80),.0,[((.03,-.10,.435),(-.01,-.125,.075),-.25),((.015,.10,.435),(-.02,.12,.075),.3)],[((.03,-.235,1.0),(.20,-.245,1.075)),((-.05,.255,1.01),(.03,.215,.80))],sleeve=0,face=.18,**KB); staff(m,.205,-.262); return m
@mine
def scoutw():
    m=M(); figure(m,(0,0,.795),.07,[((.155,-.09,.44),(.20,-.095,.085),-.05),((.03,.09,.425),(-.20,.095,.125),.05)],[((.0,-.24,1.0),(.21,-.26,1.10)),((-.10,.235,.985),(.075,.235,.87))],sleeve=0,**{**KB,'scarf':'#b5392e'},hair='#6a4426',sock='#4c5562'); staff(m,.225,-.278,1.62,-.03)
    m.box(-.02,.185,.66,.20,.075,.17,'#8c7a52'); m.box(-.02,.226,.75,.205,.012,.085,'#76663f'); tube(m,[(-.02,.18,.82),(.10,.10,1.0),(.09,-.06,1.19),(.0,-.12,1.235),(-.10,-.05,1.16),(-.12,.08,.98),(-.03,.18,.82)],[(.006,.018)]*7,'#76663f',4,caps=False); return m
@mine
def scouts_sit():
    m=M(); figure(m,(0,0,.11),.20,[((.31,-.13,.36),(.52,-.13,.075),-.1),((.35,.13,.28),(.64,.15,.075),.12)],[((.17,-.215,.36),(.36,-.10,.33)),((.15,.225,.33),(.36,.09,.31))],sleeve=0,**{**KB,'scarf':'#c9952b'},hair='#7a5230',face=-.2); staff(m,.42,-.27,1.32,x1=-.06,y1=-.215); return m
@mine
def scouts_sit2():
    m=M(); figure(m,(0,0,.11),.12,[((.27,-.27,.15),(.36,.02,.085),1.2),((.27,.27,.15),(.27,-.06,.085),-1.2)],[((.05,-.26,.32),(.24,-.25,.225)),((.07,.25,.33),(.25,.24,.225))],sleeve=0,build_=.90,hd=1.17,scarf='#2d5f9a',hair='#a8743c',shirt='#cfbd8e',sock='#6b5a4a',face=.25)
    m.blob(-.24,.33,.05,.17,.17,.03,'#8a6b42',2,0,1); m.blob(-.24,.33,.09,.085,.08,.07,'#7d6039',2,0,1); return m
# ---------- ships
def hull2(m,n,ns,w,kl,sh,X,col,py=2.3,pz=1.6,k=1.):
    """clean strakes: each plank keeps its own band from stern to bow. returns gunwale points per station and a point sampler"""
    def pt(u,t,s): return V((X(u,t),s*w(u)*(1-(1-t)**py),kl(u)+(sh(u)-kl(u))*t**pz))
    rs=[[pt(j/n,abs(i)/ns,-1 if i<0 else 1) for i in range(-ns,ns+1)] for j in range(n+1)]
    skin_(m,rs,lambda j,i:col(ns-1-i if i<ns else i-ns,(j+.5)/n),close=False,caps=False); return pt
def rail(m,pt,n,t,c,o=.07,h=.16,u0=0,u1=1):
    for s in(-1,1):
        rs=[]
        for j in range(n+1): p=pt(u0+(u1-u0)*j/n,t,s); y=V((0,s,0)); g=[p+y*.01-V((0,0,h*.5)),p+y*o-V((0,0,h*.4)),p+y*o+V((0,0,h*.5)),p-y*.05+V((0,0,h*.6))]; rs.append(g if s>0 else g[::-1])
        skin_(m,rs,c,close=False,caps=False)
def crew(m,x,y,z,c,rnd,h=1.,lean=.0,sk='#c99672'):
    pr=[(0,.19,.0),(.28,.17,lean*.4),(.52,.19,lean*.8),(.60,.08,lean),(.72,.115,lean*1.1),(.88,.05,lean*1.15)]; n=5
    skin_(m,[[V((x+dx+r*h*.8*cos(a),y+r*h*sin(a),z+q*h)) for a in [2*pi*i/n for i in range(n)]] for q,r,dx in pr],[c,c,sk,sk,rnd],caps=False)
@mine
def galley():
    m=M(); r=random.Random(7)
    def w(u): a=max(0,(.42-u)/.42); b=max(0,(u-.52)/.48); return 2.6*max(.03,(1-a**2.1*.86)*(1-b**2.2))
    def kl(u): return -1.0+3.0*max(0,(.15-u)/.15)**1.9+1.7*max(0,(u-.86)/.14)**1.8
    def sh(u): return 1.45+2.35*max(0,(.36-u)/.36)**2.4+.95*max(0,(u-.62)/.38)**2.2
    def X(u,t): return -15.6+31.4*u-1.5*(1-t*.0)*max(0,(.12-u)/.12)**2*t+.9*t*max(0,(u-.88)/.12)
    W='#8a4b2b'; C=['#2b1d15','#2b1d15','#35231a',W,mix(W,'#000000',.16),W,mix(W,'#000000',.16),'#a5312a']
    pt=hull2(m,26,8,w,kl,sh,X,lambda i,u:C[i]); rail(m,pt,24,1,'#d9b24a',.10,.18); rail(m,pt,20,.80,'#5a3420',.06,.12,.04,.97)
    dk=[[pt(j/16,.86,s)*1 for s in(-1,1)] for j in range(17)]; skin_(m,[[p.lerp(q,f) for f in(0,.3,.5,.7,1)] for p,q in dk],lambda j,i:mix('#b08f5c','#000000',.10*(i%2)),close=False,caps=False)
    # stern and stem posts, spur, bow platform
    tube(m,[pt(0,t,0)+V((-.08,0,0)) for t in(0,.4,.75,1)]+[pt(0,1,0)+V((-.35,0,.8)),pt(0,1,0)+V((.15,0,1.45))],[.12,.13,.14,.14,.12,.05],'#d9b24a',6)
    tube(m,[(14.6,0,1.25),(17.5,0,1.55),(20.0,0,1.95),(21.0,0,2.12)],[(.30,.26),(.22,.19),(.15,.13),(.12,.11)],'#6b4427',8); tube(m,[(20.7,0,2.07),(21.1,0,2.14),(21.6,0,2.24)],[.16,.14,.01],'#4c4f52',8)
    for x in(16.4,18.4): z=1.25+(x-14.6)*.125; tube(m,[(x,0,z+.02),(x+.22,0,z+.05)],[(.30-.03*(x-16),.27-.03*(x-16))]*2,'#d9b24a',8)
    m.box(12.3,0,2.15,3.4,3.3,.18,'#a98450'); [m.box(12.3,s*1.6,2.33,3.4,.10,.55,('#a5312a')) for s in(-1,1)]; [m.box(10.85+i*.98,s*1.6,2.88,.55,.12,.32,'#e8d9a8') for i in range(4) for s in(-1,1)]
    # rowing frame, gangway, oars, shields, rowers
    m.box(0,0,1.15,22.5,1.0,.55,'#a98450'); m.box(0,0,1.70,22.5,.7,.06,'#c2a06a')
    for s in(-1,1): m.box(-.2,s*3.35,1.50,23.6,.20,.22,'#d9b24a'); [m.add([(x-.08,s*2.45,1.1),(x+.08,s*2.45,1.1),(x+.08,s*3.35,1.52),(x-.08,s*3.35,1.52)],[(0,1,2,3)],'#5a3420') for x in np.linspace(-11,10.6,10)]
    for x in(-11.95,11.55): m.box(x,0,1.50,.24,6.9,.22,'#d9b24a')
    SC=[('#c8372d','#eee0bb'),('#e0b542','#a5312a'),('#3c5f96','#eee0bb'),('#eee0bb','#3f6b4a')]; TC=['#9c4a35','#c7a765','#56688c','#7c8252','#d6c8a6']
    for i in range(17):
        x=-10.6+i*1.27
        for s in(-1,1):
            tube(m,[(x+.55,s*1.35,2.05),(x-.35,s*4.2,1.42),(x-1.55,s*7.9,-.02)],[.05,.06,.045],'#c9a870',4,caps=False); a=V((x-1.5,s*7.75,.05));b=V((x-2.05,s*9.55,-.62)); q=V((.16,0,.03)); m.add([a-q*.4,a+q*.4,a.lerp(b,.35)+q,b+q*1.1,b-q*1.1,a.lerp(b,.35)-q],[(0,1,2,5),(5,2,3,4)],'#d8bb84')
            crew(m,x+.35,s*1.75,1.35,TC[(i*3+(s>0))%5],r.choice(['#4a3423','#2c1d13','#7a5230','#a5312a','#d6c8a6']),1.15,.12)
            c0,c1=SC[(i+(s>0)*2)%4]; X0=x+.62; y=s*3.50; zz=1.72; o=[(0,.44),(.36,.42),(.36,.0),(.22,-.32),(0,-.52)]
            for g,cc in((1,c0),(-1,c1)): m.add([(X0+g*a_,y+s*(.10 if a_==0 else 0),zz+b_) for a_,b_ in o],[(0,1,2,3,4) if g*s<0 else (4,3,2,1,0)],cc)
    # mast, yard, lateen sail with cloths parallel to the leech
    tube(m,[(2.2,0,.6),(2.6,0,8),(2.95,0,14.6)],[.30,.25,.13],'#7a5937',8); m.cyl((2.86,0,12.6),(2.9,0,13.3),.34,.42,'#5a4128',8)
    a=V((10.6,0,4.9));b=V((-8.6,0,19.0));c=V((-8.2,0,4.0)); tube(m,[a+(a-b)*.03,a.lerp(b,.4)+V((0,.05,-.18)),b],[.10,.19,.07],'#7a5937',7); ns=26
    def f(u,v): p=a.lerp(b,u); q=a.lerp(c,u)+V((0,0,.45*sin(pi*u))); z=p.lerp(q,v); return (z.x,-.22-2.3*sin(pi*u**.85)**.8*sin(pi*min(1,v*.86+.02))**.9,z.z)
    m.grid(f,ns,8,lambda u,v:hx('#c23329') if int(u*ns/2)%3==1 else hx('#f1e7cd'),k=.8)
    for x in(-1.4,.2,4.4): [rig(m,(x,s*2.7,1.6),(2.88,0,12.7),.035) for s in(-1,1)]
    rig(m,c,(-12.6,1.2,2.6),.04); rig(m,a,(13.6,0,2.4),.04); rig(m,b,(-12.8,-1.2,3.0),.03)
    # stern: deck, painted panels, striped tilt on hoops, rudder, banner
    m.box(-13.0,0,2.05,4.6,3.5,.16,'#b08f5c')
    for i in range(6): x=-15.2+i*.95; [m.box(x,s*(1.3+.08*i),2.2,.10,.10,.75,'#d9b24a') for s in(-1,1)]
    N=12; xs=np.linspace(-15.9,-10.3,N+1); aw=lambda i,v:V((xs[i],-(1.85+.02*i)*cos(pi*v),2.95+1.95*sin(pi*v)**.8+.10*((i-6)/6)**2)); 
    for i in range(N): skin_(m,[[aw(i+d,v/8) for v in range(9)] for d in(0,1)],'#b8322a' if i%2 else '#edc558',close=False,caps=False,k=1.)
    for i in(0,N): tube(m,[aw(i,v/8)+V((0,0,-.03)) for v in range(9)],.05,'#d9b24a',4)
    for s in(-1,1): [m.add([(xs[i],s*1.86,2.95),(xs[i+1],s*1.88,2.95),((xs[i]+xs[i+1])/2,s*1.90,2.60)],[(0,1,2)],'#edc558' if i%2 else '#b8322a') for i in range(N)]
    m.add([(-15.9,.06,-.9),(-16.2,.06,3.4),(-16.8,.06,3.4),(-17.0,.06,-.7)],[(0,1,2,3)],'#5a3420'); tube(m,[(-16.4,0,3.6),(-16.6,0,7.2)],.05,'#7a5937',5); Q_=lambda u,v:'#c8372d' if (u<.5)==(v<.5) else '#f2ead4'
    flag(m,-16.6,0,7.1,2.6,1.7,Q_); flag(m,2.95,0,16.6,4.6,2.0,Q_); tube(m,[(2.95,0,14.5),(2.98,0,16.8)],.05,'#7a5937',5); return m
@mine
def cog():
    m=M()
    def w(u): a=max(0,(.42-u)/.42); b=max(0,(u-.50)/.50); return 3.7*max(.035,(1-a**2.3*.80)*(1-b**2.3))
    kl=lambda u:-1.9; sh=lambda u:2.6+1.7*max(0,(.45-u)/.45)**2+2.3*max(0,(u-.50)/.50)**2.1
    X=lambda u,t:-9.0+17.6*u-1.7*t*max(0,1-u/.3)+2.6*t*max(0,(u-.6)/.4)**1.3
    W='#80582f'; pt=hull2(m,14,8,w,kl,sh,X,lambda i,u:'#38281c' if i<3 else mix(W,'#1c1008',.10+.22*(i%2)),py=2.6,pz=1.35); rail(m,pt,12,1,'#4f3520',.12,.24); rail(m,pt,10,.74,'#4f3520',.10,.2,.05,.95)
    skin_(m,[[pt(j/8,.84,s) for s in(-1,1)] for j in range(9)],'#ab8a58',close=False,caps=False)
    tube(m,[pt(1,t,0) for t in(0,.6,1)]+[pt(1,1,0)+V((.4,0,.8))],.2,'#4f3520',4); m.add([(-9.15,.1,-1.8),(-10.75,.1,3.6),(-11.4,.1,3.5),(-10.5,.1,-1.7)],[(0,1,2,3)],'#4f3520')
    for x,l,z,y0,y1 in((-7.7,5.6,4.75,2.0,2.75),(9.3,4.0,5.35,1.75,1.25)):
        a,b=x-l/2,x+l/2; quadp(m,[(a,-y0,z),(b,-y1,z),(b,y1,z),(a,y0,z)],'#a5824f'); P=[(a,-y0),(b,-y1),(b,y1),(a,y0)]
        for (p,q),(r_,s_) in zip(P,P[1:]+P[:1]):
            nn=4 if abs(p-r_)>1 else 3; dx,dy=r_-p,s_-q; L=(dx*dx+dy*dy)**.5; rz=math.atan2(dy,dx); m.box((p+r_)/2,(q+s_)/2,z-.3,L,.14,.95,'#6f4c2b',rz=rz)
            for i in range(nn): t=(i+.5)/nn; m.box(p+dx*t,q+dy*t,z+.65,L/nn*.58,.14,.5,'#8d6539',rz=rz)
        for px in((a+.4,b-.4) if x<0 else (a+.3,)): Y=1.5 if x<0 else 1.15; zb=3.1 if x<0 else 4.0; [quadp(m,[(px-.12,s*Y,z),(px+.12,s*Y,z),(px+.12,s*Y,zb),(px-.12,s*Y,zb)],'#4f3520') for s in(-1,1)]
    tube(m,[(.5,0,-.5),(.5,0,10),(.5,0,19)],[.36,.31,.2],'#74532f',7); m.cyl((.5,0,17.4),(.5,0,18.7),.62,.88,'#6b4a2b',8); m.cyl((10.2,0,5.0),(15.4,0,8.0),.15,.08,'#74532f',5)
    def f(u,v): z=6.0+10.2*v; w_=11.5-v; y=(u-.5)*w_; q=sin(pi*u)**.75*sin(pi*min(1,.10+.90*v))**.6; return (1.0+2.3*q,y,z+.8*sin(pi*u)*(1-v)**2)
    m.grid(f,10,6,lambda u,v:hx('#efe3c4') if int(u*10)%2 else hx('#e3d3ac'),k=.8); m.cyl((1.0,-5.6,16.3),(1.0,5.6,16.3),.17,.17,'#5a4128',5)
    for s in(-1,1): [rig(m,(x,s*3.65,2.9),(.5,0,17.3),.05) for x in(-1.9,-.7,.5)]; rig(m,(1,s*5.5,16.2),(-6,s*2.4,5.2),.035)
    rig(m,(15.2,0,7.9),(.5,0,18)); rig(m,(-9.8,0,5.6),(.5,0,18)); tube(m,[(.5,0,18.9),(.5,0,20.8)],.06,'#5a4128',4,caps=False)
    flag(m,.5,0,20.6,3,1.5,lambda u,v:'#f2ead4' if .36<u<.6 or .36<v<.64 else '#c8372d'); m.box(-2.6,0,1.9,2.6,2.6,1.1,'#9a7748'); [m.cyl((3.2+i*1.0,.9*(-1)**i,1.8),(3.2+i*1.0,.9*(-1)**i,2.9),.42,.42,'#8a6238',7) for i in range(3)]; return m
# ---------- buildings
@mine
def h_custom():
    m=M(); br='#a9503a'; wh='#efe9da'; st='#c4bba4'; lx,ly=15,11; ev=7.55; hw,hd=lx/2,ly/2
    m.box(0,0,-1.5,lx+.24,ly+.24,3.3,'#9c4a36'); m.box(0,0,-1.5,lx+.4,ly+.4,1.75,'#a9a08c'); m.box(0,0,1.8,lx,ly,ev-1.8,br); m.box(0,0,1.72,lx+.34,ly+.34,.20,wh); m.box(0,0,4.98,lx+.14,ly+.14,.20,wh)
    def win(u,z,w,h,side,rows=3,cols=3,lint=1,off=0.):
        # local frame: a along the wall, o out of it
        F={'-y':lambda a,o,z:(u+a,-hd-o-off,z),'+y':lambda a,o,z:(u-a,hd+o,z),'+x':lambda a,o,z:(hw+o,u+a,z),'-x':lambda a,o,z:(-hw-o,u-a,z)}[side]
        def bx(a0,a1,z0,z1,o,c): v=[F(a,q,z_) for q in(0,o) for a,z_ in((a0,z0),(a1,z0),(a1,z1),(a0,z1))]; m.add(v,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
        bx(-w/2-.12,w/2+.12,z-.08,z+h+.10,.07,wh); quadp(m,[F(a,.075,q) for a,q in((-w/2,z),(w/2,z),(w/2,z+h),(-w/2,z+h))],'#5a6a78',.5); bx(-w/2-.22,w/2+.22,z-.24,z-.08,.20,wh)
        for i in range(1,cols): a=-w/2+w*i/cols; quadp(m,[F(a-.025,.095,z),F(a+.025,.095,z),F(a+.025,.095,z+h),F(a-.025,.095,z+h)],wh)
        for i in range(1,rows+1 if rows>3 else rows): q=z+h*i/(rows+(rows>3)); d=.05 if i*2==rows+(rows>3) else .025; quadp(m,[F(-w/2,.10,q-d),F(w/2,.10,q-d),F(w/2,.10,q+d),F(-w/2,.10,q+d)],wh)
        if lint: m.add([F(-w/2-.14,.05,z+h+.10),F(w/2+.14,.05,z+h+.10),F(w/2+.30,.05,z+h+.48),F(-w/2-.30,.05,z+h+.48)],[(0,1,2,3)],'#c56a4c'); bx(-.13,.13,z+h+.08,z+h+.54,.12,wh)
    xs=[-5.9,-3.35,0,3.35,5.9]
    for x in xs:
        if x: win(x,2.50,1.15,1.95,'-y',5); win(x,.45,1.05,.85,'-y',2,3,0,.13)
        win(x,5.45,1.15,1.45,'-y',3); win(x,2.50,1.15,1.95,'+y',5); win(x,5.45,1.15,1.45,'+y',3)
    for s in('+x','-x'):
        for y in(-2.8,2.8): win(y,2.50,1.15,1.95,s,5); win(y,5.45,1.15,1.45,s,3)
    for sx in(-1,1):
        for sy in(-1,1):
            for i in range(12): a,b=(.80,.50) if i%2 else (.50,.80); z=1.92+i*.465; m.box(sx*(hw+.05-a/2),sy*(hd+.05-b/2),z,a,b,.42,wh)
    # cornice with blocks, hipped tile roof with a slight kick at the eaves, chimneys
    m.box(0,0,ev-.32,lx+.30,ly+.30,.20,wh); m.box(0,0,ev,lx+.95,ly+.95,.24,wh); [m.box(-hw-.1+i*(lx+.2)/21,-hd-.28,ev-.16,.20,.36,.16,wh) for i in range(22)]
    pr=[(0,.24),(.55,.50),(1.3,.98),(2.05,1.50),(2.8,2.02),(3.55,2.54),(4.3,3.06),(5.05,3.58),(5.75,4.05)]; X0,Y0=hw+.55,hd+.55; rr=[]; pr=[(np.interp(t,range(9),[q[0] for q in pr]),np.interp(t,range(9),[q[1] for q in pr])) for t in np.linspace(0,8,17)]
    for d,z in pr: rr.append([(X0-d,Y0-min(d,Y0-.05),ev+z),(-X0+d,Y0-min(d,Y0-.05),ev+z),(-X0+d,-Y0+min(d,Y0-.05),ev+z),(X0-d,-Y0+min(d,Y0-.05),ev+z)])
    skin_(m,rr,lambda j,i:mix('#7f4a37','#3c2219',.06+.11*(j%2)),smooth=False,caps=False); quadp(m,rr[-1],'#6a3d2e')
    for sx in(-1,1):
        for sy in(-1,1): tube(m,[(sx*(X0-.05),sy*(Y0-.05),ev+.30),(sx*(X0-1.3),sy*(Y0-1.3),ev+1.02),(sx*(X0-5.75),sy*.15,ev+4.10)],.11,'#8f5742',4)
        m.box(sx*4.9,1.4,ev+1.2,1.0,1.7,3.6,br); m.box(sx*4.9,1.4,ev+4.55,1.22,1.92,.16,wh); m.box(sx*4.9,1.4,ev+4.71,1.05,1.75,.14,br); [m.cyl((sx*4.9,1.4+q,ev+4.85),(sx*4.9,1.4+q,ev+5.45),.19,.15,'#c0714f',7) for q in(-.45,.45)]
    m.box(0,0,ev+4.02,2*(X0-5.75)+.3,.26,.18,'#8f5742')
    # doorway: panelled door, fanlight, pilasters, pediment, painted shield
    L=1.95; y=-hd; m.box(0,y-.05,L,1.25,.14,2.15,'#27473c'); [m.box(sx*.30,y-.13,L+z,.42,.04,h,'#35604f') for sx in(-1,1) for z,h in((.2,.7),(1.1,.85))]; m.blob(.12,y-.16,L+1.02,.045,.045,.045,'#d9b24a',1,0,1)
    n=8; fan=[(0,y-.14,L+2.2)]+[(.62*cos(a),y-.14,L+2.2+.50*sin(a)) for a in np.linspace(0,pi,n+1)]; m.add(fan,[(0,i+1,i+2) for i in range(n)],'#ffd98a',.5); [m.add([(.03*sin(a),y-.16,L+2.2-.03*cos(a)),(.62*cos(a)+.02*sin(a),y-.16,L+2.2+.5*sin(a)-.02*cos(a)),(.62*cos(a)-.02*sin(a),y-.16,L+2.2+.5*sin(a)+.02*cos(a))],[(0,1,2)],wh) for a in np.linspace(.5,pi-.5,4)]
    for s in(-1,1): m.box(s*.88,y-.12,L,.30,.26,2.85,wh); m.box(s*.88,y-.15,L,.38,.34,.25,wh); m.box(s*.88,y-.15,L+2.72,.40,.36,.16,wh)
    m.box(0,y-.08,L+2.15,1.5,.12,.07,wh); m.box(0,y-.20,L+2.86,2.5,.55,.18,wh); m.add([(-1.25,y-.47,L+3.04),(1.25,y-.47,L+3.04),(0,y-.47,L+3.62),(-1.25,y,L+3.04),(1.25,y,L+3.04),(0,y,L+3.62)],[(0,1,2),(1,4,5,2),(3,0,2,5)],wh)
    sd=lambda s,o:[(0,y-o,L+3.52+s*.38),(-.30*s,y-o,L+3.62+s*.33),(-.30*s,y-o,L+3.62),(-.17*s,y-o,L+3.62-.28*s),(0,y-o,L+3.62-.40*s),(.17*s,y-o,L+3.62-.28*s),(.30*s,y-o,L+3.62),(.30*s,y-o,L+3.62+s*.33)]
    # landing and the two curved flights
    sy=y-1.0; m.box(0,y-1.0,-1.5,2.7,2.0,1.5+L,st); m.box(0,y-2.0,L-.12,2.9,.18,.16,wh); m.box(0,y-2.02,0,1.05,.06,1.35,'#3a2c22'); [m.add([(.52*cos(a),y-2.05,1.35+.30*sin(a)) for a in np.linspace(0,pi,7)],[tuple(range(7))],'#3a2c22')]
    Rr=2.05; NS=10; iron='#22262a'
    for s in(-1,1):
        def c(ph,rad,z): return V((s*(1.35+rad*sin(ph)),sy-Rr+rad*cos(ph),z))
        ri,ro=Rr-.72,Rr+.72; hi_=[];ho=[]
        for i in range(NS):
            a0=(pi/2*1.05)*i/NS; a1=(pi/2*1.05)*(i+1)/NS; z=L*(1-(i+.6)/(NS+.2)); v=[c(a0,ri,z),c(a0,ro,z),c(a1,ro,z),c(a1,ri,z)]; v=v+[V((p.x,p.y,-1.2)) for p in v]
            fs=[(0,1,2,3),(3,2,6,7),(1,5,6,2),(0,3,7,4)]; m.add(v,fs,[mix(st,'#ffffff',.25),mix(st,'#000000',.22),st,st],one=False)
            am=(a0+a1)/2
            for rad,lst in((ri+.06,hi_),(ro-.06,ho)): p=c(am,rad,z); lst.append(p+V((0,0,.92))); m.cyl(p,p+V((0,0,.92)),.022,.022,iron,3,cap=False); q=c(a0+.01,rad,z); m.cyl(q,q+V((0,0,.96)),.016,.016,iron,3,cap=False)
        for lst,rad in((hi_,ri+.06),(ho,ro-.06)): tube(m,[c(0,rad,L+.92)]+lst+[c(pi/2*1.08,rad,.75),c(pi/2*1.12,rad,.62)],.036,iron,4)
        m.box(s*(1.35+Rr+.66),sy-Rr-.12,-.6,.24,.24,1.45,st); m.blob(s*(1.35+Rr+.66),sy-Rr-.12,.98,.16,.16,.16,wh,2,0,1)
    fx=[(q,y-1.96) for q in np.linspace(-1.3,1.3,9)]; [m.cyl((a,b,L),(a,b,L+.92),.02,.02,iron,3,cap=False) for a,b in fx]; tube(m,[(-1.33,y-1.96,L+.92),(1.33,y-1.96,L+.92)],.036,iron,4)
    # lamps where the film puts its glow
    for s in(-1,1): m.box(s*2.6,-5.75,3.02,.30,.30,.46,'#ffd27a',k=.5,taper=1.25); m.box(s*2.6,-5.75,3.48,.44,.44,.14,iron,taper=.3); m.box(s*2.6,-5.75,2.96,.26,.26,.06,iron); m.box(s*2.6,-5.60,3.62,.05,.34,.05,iron)
    return m
@mine
def belltent():
    m=M(); n=24; A=[2*pi*(i+.5)/n for i in range(n)]; can='#efe8d3'; rib=lambda i:1 if i%2 else .955
    skin_(m,[[V((r*rib(i)*cos(a),r*rib(i)*sin(a),z)) for i,a in enumerate(A)] for r,z in((2.38,0),(2.27,.68))],lambda j,i:mix('#d8cfb4','#8d8468',.10*(i%2)),caps=False)
    pf=[(2.36,.60),(2.28,.72),(1.62,1.35),(.98,2.10),(.44,2.85),(.13,3.38)]; skin_(m,[[V((r*(1-(1-rib(i))*(1 if j<5 else 0))*cos(a),r*(1-(1-rib(i))*(1 if j<5 else 0))*sin(a),z)) for i,a in enumerate(A)] for j,(r,z) in enumerate(pf)],lambda j,i:mix(can,'#9a8f70',.05+.12*(i%2)) if j else '#cdbf98')
    m.cyl((0,0,3.30),(0,0,3.52),.17,.05,'#8a6b42',8); m.cyl((0,0,3.45),(0,0,3.8),.035,.03,'#6e5133',5)
    # doorway: dark inside, both flaps folded back
    m.add([(2.40,-.52,0),(2.40,.52,0),(2.30,.40,.70),(1.22,0,1.88),(2.30,-.40,.70)],[(0,1,2,3,4)],'#33291c')
    for s in(-1,1): m.add([(2.41,s*.50,0),(2.31,s*.38,.71),(1.20,s*.0,1.92),(1.72,s*.62,1.20),(2.14,s*1.0,.66),(2.16,s*1.08,.02),(2.52,s*.74,.30)],[(0,1,6),(1,4,6),(4,5,6),(5,0,6),(1,2,3),(1,3,4)],'#fbf6e6')
    for i in range(12): a=2*pi*(i+.5)/12; e=(cos(a),sin(a)); m.cyl((e[0]*2.33,e[1]*2.33,.70),(e[0]*3.46,e[1]*3.46,.06),.013,.013,'#b9a878',3,smooth=False,cap=False); m.cyl((e[0]*3.44,e[1]*3.44,-.02),(e[0]*3.51,e[1]*3.51,.20),.035,.03,'#6e5133',4)
    return m
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.world=bpy.data.worlds.new('w')
    names=ONLY or MINE; obs=[build(n) for n in names]
    for i,o in enumerate(obs): o.location=((i%9)*400,(i//9)*400,0)
    mat=bpy.data.materials.new('vcol'); mat.use_nodes=True; nt=mat.node_tree; vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='col'; nt.links.new(vc.outputs[0],nt.nodes['Principled BSDF'].inputs[0])
    for o in obs:
        o.data.materials.append(mat); ao=o.data.color_attributes.new('ao','FLOAT_COLOR','CORNER'); o.data.color_attributes.active_color=ao; o.data.attributes.active_color=ao
    sc.world.light_settings.distance=6; sc.render.bake.target='VERTEX_COLORS'
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    if not ONLY: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'models2.blend'),compress=True)
    idx=json.load(open(OUT+'/models.json')) if ONLY and os.path.exists(OUT+'/models.json') else {}; blob={}
    if idx: raw=open(OUT+'/models.bin','rb').read(); blob={k:raw[v[0]:v[0]+v[1]*28] for k,v in idx.items()}
    for o in obs:
        me=o.data; me.calc_loop_triangles(); nl=len(me.loops); lt=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',lt); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        nn=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',nn); nn=nn.reshape(-1,3); c=np.empty(nl*4,np.float32); me.color_attributes['col'].data.foreach_get('color',c); c=c.reshape(-1,4); a=np.empty(nl*4,np.float32); me.color_attributes['ao'].data.foreach_get('color',a); a=a.reshape(-1,4)[:,0]
        ar=np.empty(len(me.polygons),np.float32); me.polygons.foreach_get('area',ar)
        gf=np.empty(len(me.polygons),np.int32); me.attributes['grp'].data.foreach_get('value',gf); lp=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_total',lp); ls=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_start',ls); gl=np.repeat(gf,lp); q=gl>=0; big=np.repeat(ar>3,lp)&~q; a[big]=np.maximum(a[big],.80); lit=~q&(c[:,:3].min(1)>.8); a[lit]=np.maximum(a[lit],.72)
        if q.any():
            _,iv=np.unique(vi[q].astype(np.int64)*100000+gl[q],return_inverse=True); ct=np.bincount(iv); va=np.bincount(iv,a[q])/ct
            # vertices buried inside another part bake black: take their occlusion from the visible neighbours, so joints stay clean
            ids=np.full(nl,-1); ids[q]=iv; nx=np.arange(nl)+1; nx[ls+lp-1]=ls; e0,e1=ids,ids[nx]; g=(e0>=0)&(e1>=0); e0,e1=np.r_[e0[g],e1[g]],np.r_[e1[g],e0[g]]
            bad=va<.12
            for _ in range(4):
                ok=~bad; w=np.bincount(e0,ok[e1],len(va)); s=np.bincount(e0,ok[e1]*va[e1],len(va)); fix=bad&(w>0); va[fix]=np.maximum(va[fix],.8*s[fix]/w[fix]); bad=bad&~fix
            a[q]=va[iv]; [c.__setitem__((q,h),(np.bincount(iv,c[q,h])/ct)[iv]) for h in range(3)]
        p=co[vi][lt]; n=nn[lt]; c=c[lt]; a=np.clip(a[lt]*1.05+.0,0,1); k=c[:,3]; aa=np.where((k<.6)&(k>.35),1,.42+.58*a); rgb=c[:,:3]*aa[:,None]
        rec=np.zeros(len(p),dtype=[('p','<f4',3),('n','i1',4),('c','u1',4),('k','<f4'),('x','<f4')]); rec['p']=np.c_[p[:,0],p[:,2],-p[:,1]]; rec['n'][:,:3]=np.round(np.c_[n[:,0],n[:,2],-n[:,1]]*127); rec['c']=np.round(np.c_[rgb,np.ones(len(p))].clip(0,1)*255); rec['k']=k; blob[o.name]=rec.tobytes()
    off=0; idx={}
    with open(OUT+'/models.bin','wb') as f:
        for k,b in blob.items(): idx[k]=[off,len(b)//28]; off+=len(b); f.write(b)
    json.dump(idx,open(OUT+'/models.json','w')); print(len(idx),'models',off>>20,'MB', {k:v[1]//3 for k,v in idx.items()})
