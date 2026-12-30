// The film: timeline, light, camera path, every era's scene, and the on-screen text.
import {T,W,H,U,clamp,lerp,ss,rnd,renderer,scene,camera,sun,hemi,water,bld,Inst,single,Puffs,geo,houseMat,houseD,propMat,hAt,init,patch,updateTerrain,updateTrees,reflect} from './engine.js';
const PI=Math.PI,sin=Math.sin,cos=Math.cos;
export const TOTAL=80.2;
const key=(K,t,ease=true)=>{if(t<=K[0][0])return K[0].slice(1);for(let i=0;i<K.length-1;i++){const a=K[i],b=K[i+1];if(t<b[0]){let u=(t-a[0])/(b[0]-a[0]);if(ease)u=u*u*(3-2*u);return a.slice(1).map((v,k)=>v+(b[k+1]-v)*u)}}return K[K.length-1].slice(1)};
const k1=(K,t,e=true)=>key(K,t,e)[0];
// ------- the year counter
const YEAR=[[0,2026],[11.75,2026],[13.3,-25000],[15.4,-25000],[16.5,-10500],[18.5,-3500],[19.3,-300],[24.95,-300],[26.0,1405],[32.15,1405],[32.6,1407],[37.55,1407],[40.0,1747],[46.95,1747],[47.8,1896],[53.5,1896],[54.1,1907],[59.5,1907],[60.1,1940],[63.0,1940],[63.5,1944],[66.7,1944],[70.4,2023],[74.2,2023],[74.9,2026],[90,2026]];
const yearAt=t=>k1(YEAR,t);
const yearLabel=t=>{const y=yearAt(t);if(t>47.8&&t<53.5)return'1890s';if(y<0){const a=-y;if(a>24000)return'ICE AGE';const r=a>3000?Math.round(a/100)*100:Math.round(a/10)*10;return r.toLocaleString('en-GB')+' BC'}return y<1000?'AD '+Math.round(y):''+Math.round(y)};
// ------- light: [t, sunAz, sunEl, sunR,G,B, sunI, zenRGB, horRGB, fogRGB, fogSunRGB, hemiI, fogDist, cloud, night, exposure]
const L={
 gold:[-62,18, 1,.82,.58,4.5, .04,.24,.70, .66,.78,.90, .60,.67,.76, 1.,.80,.56, 1.9,17000,.36,.10,1.06],
 day:[-120,42, 1,.95,.86,3.9, .05,.27,.74, .55,.77,.95, .58,.73,.86, .95,.90,.80, 2.1,15000,.42,0,1.05],
 ice:[-75,19, .97,.91,.88,3.7, .12,.33,.66, .68,.80,.92, .70,.79,.89, .98,.90,.80, 2.1,10000,.5,0,1.05],
 mist:[-115,16, 1,.84,.62,3.9, .12,.36,.68, .84,.83,.76, .70,.75,.76, 1.,.86,.66, 1.9,6500,.42,0,1.05],
 raid:[-104,12, 1,.62,.36,4.4, .16,.24,.52, .96,.58,.34, .60,.46,.44, 1.,.60,.34, 1.7,8000,.55,.30,1.08],
 morn:[118,30, 1,.93,.80,4.1, .05,.29,.74, .60,.79,.93, .60,.74,.85, 1.,.90,.74, 2.0,16000,.45,0,1.05],
 night:[150,38, .42,.55,.95,1.7, .016,.034,.12, .06,.10,.22, .04,.07,.15, .09,.13,.25, .8,5200,.35,1,1.25],
 beach:[-62,42, 1,.95,.85,4.0, .03,.26,.76, .50,.78,.97, .58,.76,.90, .98,.93,.82, 2.1,17000,.38,0,1.03],
 heath:[-125,33, 1,.89,.72,4.1, .05,.28,.72, .64,.80,.92, .64,.74,.81, 1.,.88,.68, 2.0,13000,.42,0,1.05],
 war:[-242,28, 1,.88,.70,3.9, .10,.32,.62, .72,.80,.84, .66,.71,.75, 1.,.84,.64, 2.0,11000,.62,0,1.06],
 dday:[-108,14, 1,.76,.54,4.2, .10,.26,.54, .86,.74,.62, .60,.60,.63, 1.,.68,.46, 1.8,9500,.72,.1,1.06],
 dusk:[-64,18, 1,.78,.52,4.5, .05,.23,.62, .92,.80,.68, .64,.64,.70, 1.,.74,.48, 1.9,16500,.36,.35,1.08]};
const LK=[[0,'gold'],[11.6,'gold'],[13.2,'ice'],[15.4,'ice'],[17.6,'day'],[19.2,'mist'],[24.8,'mist'],[25.9,'raid'],[31.9,'raid'],[32.8,'morn'],[40.1,'morn'],[41.0,'night'],[46.7,'night'],[47.7,'beach'],[53.4,'beach'],[54.3,'heath'],[59.4,'heath'],[60.2,'war'],[62.7,'war'],[63.5,'dday'],[66.7,'dday'],[67.8,'beach'],[73.9,'beach'],[75.6,'dusk'],[78.3,'dusk'],[80.2,'gold'],[90,'gold']];
function light(t){let i=0;while(i<LK.length-2&&t>=LK[i+1][0])i++;const a=L[LK[i][1]],b=L[LK[i+1][1]],u=ss(LK[i][0],LK[i+1][0],t);const v=a.map((q,k)=>lerp(q,b[k],u));const az=v[0]*PI/180,el=v[1]*PI/180;
 // az: compass bearing measured from north (−z), clockwise
 const s=new T.Vector3(sin(az)*cos(el),sin(el),-cos(az)*cos(el));U.uSun.value.copy(s);U.uSunC.value.setRGB(v[2],v[3],v[4]);sun.color.setRGB(v[2],v[3],v[4]);sun.intensity=v[5];const SR=T.SRGBColorSpace;U.uZen.value.setRGB(v[6]*1.25,v[7]*1.25,v[8]*1.15,SR);U.uHor.value.setRGB(v[9],v[10],v[11],SR);U.uFog.value.setRGB(v[12],v[13],v[14],SR);U.uFogS.value.setRGB(v[15],v[16],v[17],SR);hemi.intensity=v[18];hemi.color.setRGB(lerp(v[6],v[9],.6)+.12,lerp(v[7],v[10],.6)+.12,lerp(v[8],v[11],.6)+.12);hemi.groundColor.setRGB(.34,.29,.2).multiplyScalar(1-.7*v[21]);U.uFogD.value=1/v[19];U.uCloud.value=v[20];U.uNight.value=v[21];renderer.toneMappingExposure=v[22];
 const nl=1-.88*clamp((v[21]-.76)/.24);U.uCloudC.value.setRGB(lerp(v[2],1,.35)*nl,lerp(v[3],1,.3)*nl,lerp(v[4],1,.35)*nl);U.uCloudD.value.setRGB(v[12]*.95*lerp(1,.6,v[21]),v[13]*.95*lerp(1,.6,v[21]),v[14]*.98*lerp(1,.65,v[21]))}
// ------- camera: [t, x,y,z, look x,y,z, fov]
const CAM=[
 [0,   -2150,430,3560,  -150,-60,1050,46],
 [2.6, -1640,300,2960,  -380,-40,1500,46],
 [4.6, -1120,150,2330,  -690,0,1880,48],
 [7.2, -930,105,2130,   -640,2,1830,48],
 [8.9, -612.5,2.0,1458.5, -606.6,.85,1451.8,42],
 [11.5,-611.2,1.45,1456.6,-606.5,.75,1451.8,42],
 [12.9,-619,2.4,1464,   -590,2.9,1441,50],
 [14.1,-624,4.6,1469,   -594,3.6,1441,50],
 [15.0,-1290,120,2590,  -380,-30,1900,52],
 [16.0,-1830,235,2760,  60,-60,1840,52],
 [18.1,-2080,330,2830,  100,-60,1640,52],
 [20.5,-1417,3.4,2616,  -1406.5,1.3,2602.6,50],
 [24.4,-1409.5,3.6,2592.5, -1395.5,1.4,2586,50],
 [24.8,-1475,46,2500,  -1240,8,1400,50],
 [25.4,-1180,130,900,   -1010,0,-1000,50],
 [26.5,-880,20,-1165,   -985,9,-1380,50],
 [29.0,-945,14,-1228,   -985,11,-1400,50],
 [31.9,-1000,26,-1235,  -975,9,-1400,50],
 [33.4,-1165,115,-1650, -520,-12,-930,54],
 [37.0,-1110,84,-1560,  -470,-12,-900,54],
 [38.6,-1130,26,-1318,  -860,8,-1330,50],
 [40.4,-1060,15,-1306,  -935,8,-1345,48],
 [42.6,-996,6.4,-1322,  -955,6.6,-1364,48],
 [46.6,-982,5.4,-1326,  -959,6.0,-1364,46],
 [46.87,-958,24,-1282,  -868,14,-1330,48],
 [47.12,-915,56,-1210,  -640,6,-1090,48],
 [47.4,-650,74,-850,  40,0,-420,48],
 [48.4,1200,92,880,     2000,-10,1590,48],
 [53.2,1530,58,1190,    2060,0,1590,48],
 [54.7,330,120,1820,    -300,10,1410,48],
 [55.9,-338,13,1441,    -379,11.5,1398,48],
 [59.2,-347,10,1434,    -380,11.5,1396,48],
 [59.85,560,150,1330,   1250,25,520,46],
 [60.4,1659,9,738,      1474,15,452,40],
 [61.5,1660,7,734,      1538,6,573,38],
 [62.9,1662,6,730,      1587,5,684,42],
 [64.0,1395,44,300,     1610,2,1000,50],
 [66.5,1555,60,560,     1660,0,1400,50],
 [67.8,1190,165,1050,   1960,0,1620,47],
 [71.4,1330,118,1240,   1880,0,1610,46],
 [73.9,1500,58,1470,    1712,3,1612,44],
 [75.4,900,330,2050,    1100,0,900,48],
 [80.2,-2150,430,3560,  -150,-60,1050,46],
];
function camAt(t){let i=0;while(i<CAM.length-2&&t>=CAM[i+1][0])i++;const p0=CAM[Math.max(0,i-1)],p1=CAM[i],p2=CAM[i+1],p3=CAM[Math.min(CAM.length-1,i+2)],h=p2[0]-p1[0],u=clamp((t-p1[0])/h);const o=[];for(let k=1;k<8;k++){const lin=(a,b)=>(b[k]-a[k])/Math.max(1e-6,b[0]-a[0]);let d0=lin(p0,p1),d1=lin(p1,p2),d2=lin(p2,p3);const m=(a,b,ha,hb)=>a*b<=0?0:(3*(ha+hb))/((2*hb+ha)/a+(hb+2*ha)/b);let m1=i?m(d0,d1,p1[0]-p0[0],h):d1,m2=i<CAM.length-2?m(d1,d2,h,p3[0]-p2[0]):0;if(!i)m1=d1*.8;const u2=u*u,u3=u2*u;o.push((2*u3-3*u2+1)*p1[k]+(u3-2*u2+u)*h*m1+(-2*u3+3*u2)*p2[k]+(u3-u2)*h*m2)}return o}
// ------- per-scene groups
const G={};const grp=(n,a,b)=>{const g=new T.Group();g.userData=[a,b];scene.add(g);return G[n]=g};
const up=[];const on=(a,b,f)=>up.push([a,b,f]);
const wv=(x,z,t,a=1)=>a*(sin(t*1.1+x*.021+z*.013)*.16+sin(t*1.7+x*.05-z*.031)*.07);
let smoke,glow,houses=[];
const QF=[[-1200,-1396],[-1160,-1374],[-1120,-1364],[-1080,-1350],[-1040,-1342],[-1000,-1340],[-960,-1334],[-920,-1332],[-880,-1326],[-840,-1326],[-800,-1324],[-760,-1318],[-720,-1310],[-686,-1309]],QY=2.8;const qz=x=>{if(x<=QF[0][0])return QF[0][1];for(let i=0;i<QF.length-1;i++)if(x<QF[i+1][0])return lerp(QF[i][1],QF[i+1][1],(x-QF[i][0])/(QF[i+1][0]-QF[i][0]));return QF[QF.length-1][1]};
const LBL=[],LBP=new T.Vector3(),FBP=new T.Vector3();const label=(a,b,x,y,z,txt,dx=0,dy=-90,sub='')=>LBL.push({a,b,p:new T.Vector3(x,y,z),txt,dx,dy,sub});
function build(){
 smoke=new Puffs(2600);glow=new Puffs(900,{add:true});const r=rnd(7);
 // ===== 2026: Furzey Island's hidden wells
 {const g=grp('oil',0,13.2),g2=G.oil;const pads=[[-800,1878,96,60],[-585,1872,88,58]];const pm=new T.MeshLambertMaterial({color:0xb9b3a4});for(const[x,z,w,d]of pads){const m=new T.Mesh(new T.BoxGeometry(w,1,d),propPlain(0xb5ad9b));m.position.set(x,hAt(x,z)+.5,z);m.receiveShadow=true;g.add(m)}
  const wl=new Inst('wellhead',22,{parent:g});let k=0;for(const[x,z,w,d]of pads)for(let i=0;i<11;i++){const px=x-w*.36+i*w*.072,pz=z-6;wl.set(k++,px,hAt(x,z)+1,pz,0,1.5)}
  const dr=single('derrick',g);dr.position.set(-776,hAt(-800,1878)+1,1862);dr.scale.setScalar(1.05);const tk=new Inst('tank',4,{parent:g});[[-836,1895],[-824,1895],[-556,1893],[-568,1893]].forEach(([x,z],i)=>tk.set(i,x,hAt(x,z)+.8,z,0,1));const cb=new Inst('cabin',6,{parent:g});[[-790,1899],[-776,1899],[-762,1899],[-610,1893],[-596,1893],[-596,1886]].forEach(([x,z],i)=>cb.set(i,x,hAt(x,z)+1,z,0,1.1));
  // x-ray wells: glowing bores under the harbour
  const mk=(x0,z0,x1,z1,dep,seed)=>{const q=[];for(let i=0;i<=60;i++){const u=i/60;const v=ss(0,.35,u);q.push(new T.Vector3(lerp(x0,x1,Math.pow(u,1.7)),2-dep*(1-Math.pow(1-Math.min(1,u*1.6),2.2)),lerp(z0,z1,Math.pow(u,1.7))))}return new T.CatmullRomCurve3(q)};
  const wm=new T.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,blending:T.AdditiveBlending,uniforms:{uP:{value:0},uA:{value:0},uT:U.uT},vertexShader:'varying vec2 vU;void main(){vU=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 vU;uniform float uP,uA,uT;void main(){float a=smoothstep(uP,uP-.02,vU.x);float hd=smoothstep(uP-.07,uP,vU.x)*step(vU.x,uP);float fl=.55+.45*sin(vU.x*60.-uT*9.);gl_FragColor=vec4(vec3(1.,.55,.12)*(a*.55*fl+hd*1.6),1.)*uA;}'});
  const ends=[[-1250,1500],[-1100,1250],[-820,1080],[-480,1050],[-160,1240],[60,1520],[220,1880],[60,2230],[-260,2480],[-620,2560],[-1000,2420]];ends.forEach(([x,z],i)=>{const p=pads[i%2];const m=new T.Mesh(new T.TubeGeometry(mk(p[0]-20+i*4,p[1]-6,x,z,170,i),60,1.6,6),wm);m.renderOrder=20;m.frustumCulled=false;g.add(m)});
  on(0,13.2,t=>{const a=ss(4.7,5.3,t)*(1-ss(7.6,8.4,t));wm.uniforms.uA.value=a;wm.uniforms.uP.value=ss(4.7,6.9,t)*1.05;for(let i=0;i<22;i++){const p=pads[i<11?0:1];glow.put(p[0]-p[2]*.36+(i%11)*p[2]*.072,hAt(p[0],p[1])+5,p[1]-6,3.2,1,.55,.15,.55*(.4+a))}glow.put(-775,45,1862,4,1,.25,.12,.7*(.5+.5*sin(t*4)))})}
 // ===== the 48 cm wader, and modern boats
 const WD=[-606,1452];{const g=grp('wade',7,12.6);const m=single('wader',g);m.position.set(WD[0],-.48,WD[1]);m.rotation.y=-2.2;const av=new Inst('avocet',16,{parent:g});const ap=[];for(let i=0;i<16;i++){const f=2.5+r()*15,q=(r()-.42)*(5+f*.55);ap.push([WD[0]+.74*f+.67*q,WD[1]-.67*f+.74*q,r()*6.28])};on(7,12.6,t=>{U.uRefl.value=ss(8,8.8,t)*(1-ss(12,12.5,t))*.9;const v=1-ss(11.8,12.1,t);m.scale.setScalar(Math.max(.001,v));ap.forEach(([x,z,a],i)=>av.set(i,x+sin(t*.3+i)*.3,-.22,z,a+.3*sin(t*.7+i*2),v*1.25,0,-.25*Math.max(0,sin(t*2.2+i*1.7))**6))})}
 {const g=grp('fleet26',0,13);const y=new Inst('yacht',46,{parent:g}),mo=new Inst('motoryacht',16,{parent:g});const P=[];for(let i=0;i<46;i++){let x,z;do{x=-1500+r()*3300;z=-900+r()*2900}while(hAt(x,z,0)>-1.2);P.push([x,z,r()*6.28,1.3+r()*.5])}on(0,13,t=>{P.forEach(([x,z,a,s],i)=>y.set(i,x+cos(a)*t*3,wv(x,z,t),z-sin(a)*t*3,a,s,.1,0));for(let i=0;i<16;i++){const p=P[i*2];mo.set(i,p[0]+130,wv(p[0],p[1],t),p[1]+90,p[2]+1,1.2)}})}
 // ===== ice age
 {const g=grp('ice',11.7,18.4);const mm=new Inst('mammoth',9,{parent:g}),rd=new Inst('reindeer',60,{parent:g});const mp=[[-592,1443,1.15],[-583,1447,1],[-586,1438,.6],[-576,1436,1.1],[-568,1444,1.05],[-561,1430,.6],[-554,1424,1.1],[-540,1418,1],[-532,1428,1]];const rp=[];for(let i=0;i<60;i++)rp.push([-660+r()*150,1318+r()*88,.95+r()*.25]);
  on(11.7,18.4,t=>{const v=ss(12.6,13.2,t)*(1-ss(16,17,t));const d=(t-13)*1.7;mp.forEach(([x,z,s],i)=>{const X=x-d*.92,Z=z+d*.18;mm.set(i,X,hAt(X,Z)-.05+Math.abs(sin(t*2.6+i))*.06,Z,PI+.2+.05*sin(t+i),s*v*1.05,0,.02*sin(t*2.6+i))});rp.forEach(([x,z,s],i)=>{const X=x-d*1.6,Z=z+d*.3;rd.set(i,X,hAt(X,Z)+Math.abs(sin(t*6+i))*.08,Z,PI+.2,s*v)});
   for(let i=0;i<420;i++){const a=ss(12.3,13.2,t)*(1-ss(15.6,16.8,t));if(a<=0)break;const q=rnd(i+3);const R=i<200?14:70;const c=camera.position;const x=((q()*2*R+t*(3+q()*2)*-1)%(2*R)+2*R)%(2*R)-R,y_=(((q()*R*1.2-t*(1.6+q()))%(R*1.2))+R*1.2)%(R*1.2)-R*.4,z=((q()*2*R+t*1.2)%(2*R))-R;smoke.put(c.x+x,c.y+y_,c.z+z,i<200?.035:.16,.95,.97,1,.75*a)}})}
 // ===== 300 BC logboat, jetties, Green Island
 {const g=grp('iron',18.6,25.6);const lb=single('logboat',g);const pdl=[-3.6,-2.2,-.8,.6,2.0,3.3].map((x,i)=>{const m=single(['paddler_a','paddler_b','paddler_c'][[0,1,0,2,0,1][i]],lb);m.position.set(x,.43,0);return m});const j1=single('jetty',g);j1.position.set(-1345,-.1,2478);j1.rotation.y=.35+PI;j1.scale.set(1,1,1.2);const j2=single('jetty',g);j2.position.set(-1410,-.1,2700);j2.rotation.y=.2;j2.scale.set(1,1,.9);
  const rh=new Inst('roundhouse',9,{parent:g});const hp=[[-1330,2440,1],[-1306,2446,.85],[-1290,2424,1],[-1346,2418,.8],[-1316,2412,.9],[-1268,2438,.8],[-1450,2790,1],[-1425,2800,.9],[-1476,2806,.95]];hp.forEach(([x,z,s],i)=>rh.set(i,x,Math.max(.6,hAt(x,z,1)),z,r()*6,s*1.1));const pp=new Inst('towns',14,{parent:g});for(let i=0;i<14;i++){const h=hp[i%6];const x=h[0]+8-r()*4,z=h[1]+9+r()*5;pp.set(i,x,Math.max(.4,hAt(x,z,1)),z,r()*6,1.1)}const cl=new Inst('clutter',3,{parent:g});cl.set(0,-1340,1.1,2484,.4,.9);cl.set(1,-1336,1,2470,1.4,.8);cl.set(2,-1408,1.1,2694,2,.9);
  const lb2=single('logboat',g);[-2.2,.6,2.].forEach((x,i)=>single(['paddler_b','paddler_a','paddler_c'][i],lb2).position.set(x,.43,0));on(18.6,25.6,t=>{const u=(t-19)/6;const x=lerp(-1412,-1396,u),z=lerp(2612,2586,u);LBP.set(x+1,1.2,z-2);lb.position.set(x,.1+wv(x,z,t,.4),z);lb.rotation.set(.02*sin(t*2.4),Math.atan2(26,16),0,'YXZ');lb.scale.setScalar(1.15);pdl.forEach((m,i)=>{const w=t*2.5-i*.12;m.rotation.z=-.10-.17*sin(w);m.rotation.y=.10*cos(w)*(i%2?-1:1)});lb2.position.set(-1362-u*9,.1,2546-u*3);lb2.rotation.y=PI-.3;wake(t,x,z,Math.atan2(26,16),6,.18);U.uRefl.value=Math.max(U.uRefl.value,ss(19.6,20.4,t)*(1-ss(24.7,25.2,t))*.85);
   hp.slice(0,8).forEach(([x,z],i)=>plume(t,x,Math.max(.6,hAt(x,z,1))+6.5*1.1,z,14,5,.9,.5,i,.32));for(let i=0;i<46;i++){const q=rnd(i+90);smoke.put(-1650+q()*560+((t*2)%40),1.5+q()*3,2380+q()*330,26+q()*30,.95,.9,.82,.075)}})}
 // ===== old Poole (real street plan)
 {const g=grp('town',24.6,48.2);const nm=['h_cottage','h_timber','h_georgian','h_mansion','h_ware','h_ware','h_church','h_cellars','h_custom'],nl=[10,10,10,19,10,10,1,36,15],nw=[7.5,7.5,7.5,13,7.5,7.5,1,9.5,11],by={};HS.forEach(h=>(by[h[7]]??=[]).push(h));for(const k in by){const L_=by[k],gg=geo(nm[k]).clone();gg.setAttribute('aL',new T.InstancedBufferAttribute(new Float32Array(L_.flatMap(h=>[h[8],h[9]])),2));const m=new T.InstancedMesh(gg,houseMat,L_.length);const M=new T.Matrix4(),q=new T.Quaternion(),ax=new T.Vector3(0,1,0),c=new T.Color();L_.forEach((h,i)=>{q.setFromAxisAngle(ax,h[3]);const s=k==6?1:1;const hs=k==6?1:(k>2?1:1.0+(h[10]-.5)*.22);M.compose(new T.Vector3(h[0],h[1],h[2]),q,new T.Vector3(k==6?1:h[4]/nl[k],hs,k==6?1:h[6]/nw[k]));m.setMatrixAt(i,M);const v=.84+h[10]*.3,q1=(h[10]*7.3)%1,q2=(h[10]*13.7)%1;const wm=q2<.28?[1.12,.86,.72]:q2<.55?[1.06,1.03,.94]:q2<.8?[.92,.96,1.0]:[1.12,1.02,.80];m.setColorAt(i,c.setRGB(v*wm[0],v*wm[1]*(.96+.08*q1),v*wm[2]))});m.customDepthMaterial=houseD;m.castShadow=m.receiveShadow=true;m.frustumCulled=false;g.add(m)}
  // quay wall and cobbled deck, set along the old shoreline
  for(let i=0;i<QF.length-1;i++){const[a,b]=QF[i],[c,d]=QF[i+1],l=Math.hypot(c-a,d-b),ry=-Math.atan2(d-b,c-a);const w=new T.Mesh(new T.BoxGeometry(l+1.2,7,1.3),propPlain(0x8d8474));w.position.set((a+c)/2,QY-3.38,(b+d)/2);w.rotation.y=ry;w.castShadow=w.receiveShadow=true;g.add(w);const k=new T.Mesh(new T.BoxGeometry(l+1.6,2.4,15),propPlain(0x9c8f78));k.position.set((a+c)/2,QY-1.2,(b+d)/2-8);k.rotation.y=ry;k.receiveShadow=true;g.add(k);for(let q=0;q<l/8;q++){const u=q*8/l;const pm=new T.Mesh(PCYL,propPlain(0x4a3826));pm.position.set(lerp(a,c,u),QY-.6,lerp(b,d,u)+.95);pm.scale.y=1.5;g.add(pm)}}
  const mill=single('windmill',g);mill.position.set(-330,3,-1420);mill.rotation.y=-1.2;
  const cl=new Inst('clutter',22,{parent:g});for(let i=0;i<22;i++){const x=-1100+i*17+r()*6;cl.set(i,x,QY,qz(x)-2.6-r()*2,r()*6,.95)}
  const pe=new Inst('towns',100,{parent:g}),pf=new Inst('townsf',50,{parent:g});const pd=[];for(let i=0;i<150;i++)pd.push([-1100+r()*380,-2-r()*12,r()<.5?0:PI,.6+r()*.5]);on(24.6,48.2,t=>{const nt=ss(40.6,41.2,t);pd.forEach(([x,z,a,s],i)=>{const I=i%3==2?pf:pe,k=i%3==2?(i/3|0):i-(i/3|0);if(nt>.5){I.hide(k);return}const X=x+cos(a)*((t*s*1.1)%60);I.set(k,X,Math.max(QY,hAt(X,qz(X)+z)),qz(X)+z,a,1.05)});
   HS.forEach((h,i)=>{if(i%9==0&&U.uYear.value>h[8]+4&&U.uYear.value<h[9]-4)plume(t,h[0],h[1]+10,h[2],14,4,.7,.62,i,.2*(1-.6*U.uNight.value))})})}
 // ===== 1405 raid
 {const g=grp('raid',24.7,33.4);const ga=new Inst('galley',5,{parent:g}),cg=new Inst('cog',4,{parent:g});const gp=[[-938,-1212,-977,-1313,1.05],[-905,-1190,-944,-1308,1],[-958,-1160,-1012,-1318,1.05],[-868,-1150,-908,-1300,1],[-1000,-1150,-1050,-1322,1]],cp=[[-840,-1130,-868,-1268],[-760,-1080,-800,-1230],[-1020,-1120,-1085,-1290],[-660,-1060,-720,-1190]];
  const so=new Inst('soldier',90,{parent:g});const sp=[];for(let i=0;i<90;i++){const x=-1035+r()*210;sp.push([x,qz(x)-1-r()*13,r()])};const fires=[[-962,-1378,8,1],[-905,-1395,7,.95],[-1000,-1420,8,.9],[-868,-1372,7,1.1],[-940,-1440,7,.8],[-1050,-1405,7,.75]];
  on(24.7,33.4,t=>{const u=ss(25,30.5,t),ot=ss(32.1,32.6,t);if(ot>=1){g.visible=false;return}gp.forEach(([a,b,c,d,s],i)=>{const x=lerp(a,c,u),z=lerp(b,d,u);ga.set(i,x,wv(x,z,t),z,Math.atan2(-(d-b),c-a),s*(1-ot),.03*sin(t*1.3+i),.02*sin(t+i));wake(t,x,z,Math.atan2(-(d-b),c-a),34,.5*(1-u*.7))});cp.forEach(([a,b,c,d],i)=>{const x=lerp(a,c,u),z=lerp(b,d,u);cg.set(i,x,wv(x,z,t),z,Math.atan2(-(d-b),c-a),1.05*(1-ot),.03*sin(t+i*2))});
   sp.forEach(([x,z,q],i)=>{const v=ss(27.2+q*1.4,27.5+q*1.4,t)*(1-ot);const Z=z-(t-27)*1.2*q;so.set(i,x+sin(i)*2,Math.max(QY,hAt(x,Z)),Z,PI/2+(q-.5),1.1*v)});
   fires.forEach(([x,z,s,k],i)=>fire(t,x,hAt(x,z)+4,z,s,ss(26.6+i*.35,28.2+i*.35,t)*(1-ot)*k,i));
   for(let i=0;i<70;i++){const q=rnd(i+500),t0=26.4+q()*4.6,d=1.25,v=(t-t0)/d;if(v<0||v>1)continue;const x0=-980+q()*200,z0=-1255,x1=x0-30+q()*60,z1=-1370-q()*60;const x=lerp(x0,x1,v),z=lerp(z0,z1,v),y=6+v*4+48*v*(1-v);for(let j=0;j<5;j++)glow.put(x-(x1-x0)*j*.006,y-j*.25*(1-2*v),z-(z1-z0)*j*.006,.42-.06*j,1,.5,.15,.7-.13*j)}})}
 // ===== 1407: a hundred and twenty prizes
 {const g=grp('prize',32,41.2);const cg=new Inst('cog',120,{parent:g});const P=[];const path=[[-690,-1120],[-420,-880],[-60,-640],[420,-420],[860,-160],[1210,240],[1380,720],[1480,1220],[1640,1800],[2150,2350]];const C=new T.CatmullRomCurve3(path.map(p=>new T.Vector3(p[0],0,p[1])));C.arcLengthDivisions=400;for(let i=0;i<120;i++)P.push([(i/120)*.80+.125,(r()-.5),r()]);const v=new T.Vector3(),d=new T.Vector3();
  on(32,41.2,t=>{const s=ss(32.1,32.7,t)*(1-ss(38.2,39.4,t));P.forEach(([u,o,q],i)=>{const w=clamp(u-.019*(t-32),0.0,.999);C.getPointAt(w,v);C.getTangentAt(w,d);const wd=lerp(170,420,clamp(w*2.6));const x=v.x+d.z*o*wd,z=v.z-d.x*o*wd;if(hAt(x,z,1)>-.6){cg.hide(i);return}cg.set(i,x,wv(x,z,t),z,Math.atan2(d.z,-d.x),1.25*s,.05*sin(t*1.1+i),.02*sin(t*1.4+i*2));if(i<60)wake(t,x,z,Math.atan2(d.z,-d.x),24,.35*s)})})}
 // ===== 1747: cod fleet by day, smugglers by night
 {const g=grp('cod',37.4,48);const bg=new Inst('brig',26,{parent:g});const P=[];for(let i=0;i<11;i++){const x=(i<3?-1172:-1000)+i*36;P.push([x,qz(x)+9+(i%2)*1.5,PI+(i%3-1)*.03,1])};for(let i=0;i<15;i++)P.push([-900+r()*900,-1200+r()*620,r()*6.28,1]);const cr=new Inst('codrack',12,{parent:g});for(let i=0;i<12;i++){const x=-1076+i*11;cr.set(i,x,QY,qz(x)-7,.15,1.15)};
  on(37.4,48,t=>{const s=ss(38.3,39.6,t);P.forEach(([x,z,a],i)=>bg.set(i,x+(i>10?cos(a)*(t-38)*2:0),wv(x,z,t,.7),z-(i>10?sin(a)*(t-38)*2:0),a,1.05*s,.03*sin(t+i)));cr.m.visible=s>.3});
  const gn=grp('smug',40.4,47.7);const ri=new Inst('rider',18,{parent:gn}),ph=new Inst('packhorse',9,{parent:gn}),sm=new Inst('smuggler',16,{parent:gn});const RP=[];for(let i=0;i<18;i++)RP.push([-988+(i%6)*4.9+r()*2,-1348+Math.floor(i/6)*4.0+r()*1.2,r()]);
  on(40.4,47.7,t=>{const v=ss(41,41.8,t)*(1-ss(47,47.5,t));RP.forEach(([x,z,q],i)=>{const X=x-lerp(26,0,ss(40.8,43.2+q,t)),y=QY;ri.set(i,X,y+.04*Math.abs(sin(t*7+i))*(1-ss(42.8,43.6,t)),z,.1+q*.3,v*1.05,0,.02*sin(t*2+i));const fl=.9+.2*sin(t*17+i*3);glow.put(X+.65,y+3.42,z+.3,.34*fl,1,.62,.22,1.*v);glow.put(X+.65,y+3.62,z+.3,.24*fl,1,.45,.1,.9*v);glow.put(X+.65,y+3.4,z+.3,1.5,1,.38,.08,.11*v)});for(let i=0;i<9;i++)ph.set(i,-954+i*3.3,QY,-1345+(i%3)*2.2,2.4+sin(i)*.5,v*1.05);
   for(let i=0;i<16;i++){const u=((t-41.5)*.16+i/16)%1;const x=lerp(-962,-948+(i%5)*3,u),z=lerp(-1357,-1344,u);sm.set(i,x,QY+(u<.12?.9*(1-u/.12):0),z,-PI/2+.5,v*1.05*(u>.02?1:0))}
   for(const x of[-964.5,-959.5]){glow.put(x,6.2,-1359.6,.5,1,.72,.35,1.*v);glow.put(x,6.2,-1359.6,2.2,1,.55,.2,.16*v)};for(let i=0;i<8;i++){const x=-1080+i*45;glow.put(x,5.7,qz(x)-6,.45,1,.7,.35,1.*v);glow.put(x,5.7,qz(x)-6,2.,1,.5,.2,.12*v)}});
  for(let i=0;i<3;i++){const p=new T.PointLight(0xff9440,0,60,1.4);p.position.set([-975,-958,-985][i],7,[-1346,-1353,-1341][i]);gn.add(p);on(40.4,47.7,t=>p.intensity=95*ss(41,41.8,t)*(1-ss(46.9,47.5,t))*(1+.12*sin(t*13+i*2)))}}
 // ===== 1890s Sandbanks
 {const g=grp('dune',46.8,59.6);const c=single('cottages',g);c.position.set(2130,hAt(2130,1430,1)+.2,1430);c.rotation.y=.2;c.scale.setScalar(1.35);const n=single('inn',g);n.position.set(1935,hAt(1935,1850,1)+.2,1850);n.rotation.y=.35;n.scale.setScalar(1.35);const s=new Inst('sloop',14,{parent:g});const P=[];for(let i=0;i<14;i++)P.push(i<8?[1180+r()*520,850+r()*420,-1.3+r()*.8]:[2300+r()*1400,1900+r()*1300,r()*6]);const gr=new Inst('grass',1500,{parent:g,shadow:false});let k=0;for(let i=0;i<9000&&k<1500;i++){const x=1640+r()*760,z=1290+r()*560;const h=hAt(x,z,1);if(h>1.1)gr.set(k++,x,h-.1,z,r()*6,2.4+r()*2)}
  on(46.8,59.6,t=>P.forEach(([x,z,a],i)=>{const X=x+cos(a)*(t-47)*3.5,Z=z-sin(a)*(t-47)*3.5;s.set(i,X,wv(X,Z,t),Z,a,1.7,.12);if(i<8)wake(t,X,Z,a,14,.4)}))}
 // ===== 1907 camp on Brownsea
 {const g=grp('camp',53,60.4);const cx=-375,cz=1400;const y=(x,z)=>hAt(x,z);const bt=new Inst('belltent',9,{parent:g});for(let i=0;i<9;i++){const a=PI*.02+i*PI*.12;const x=cx+cos(a)*31,z=cz-sin(a)*21;bt.set(i,x,y(x,z),z,-a+PI,1.25)}const fp=single('flagpole',g);fp.position.set(cx+1,y(cx,cz),cz-5);fp.rotation.y=.35;fp.scale.setScalar(1.15);const cf=single('campfire',g);cf.position.set(cx-6,y(cx-6,cz+8)+.05,cz+8);cf.scale.setScalar(1.3);
  const st=new Inst('scout',12,{parent:g}),sw=new Inst('scoutw',10,{parent:g}),si=new Inst('scouts_sit',5,{parent:g}),si2=new Inst('scouts_sit2',4,{parent:g});for(let i=0;i<9;i++){const a=i*.62+.3;const x=cx-6+cos(a)*4.2,z=cz+8+sin(a)*3.8;(i%2?si2:si).set(i>>1,x,y(x,z),z,-a+PI,1.25)}for(let i=0;i<2;i++)st.set(i,cx+3+i*3,y(cx+3,cz-1),cz-1,2+i,1.35);for(let i=2;i<12;i++)st.hide(i);
  const bu=new Inst('bush',46,{parent:g}),gt=new Inst('grass',900,{parent:g,shadow:false}),oa=new Inst('oak',9,{parent:g}),pi=new Inst('pine',12,{parent:g});for(let i=0;i<46;i++){const a=r()*6.28,R_=1+r()*.9;const x=cx+cos(a)*40*R_,z=cz-sin(a)*29*R_;if(x>cx+16&&z>cz+12){bu.hide(i);continue}bu.set(i,x,y(x,z)-.2,z,r()*6,1.1+r()*1.5)}for(let i=0;i<900;i++){const a=r()*6.28,R_=Math.sqrt(r());const x=cx+8+cos(a)*52*R_,z=cz+8-sin(a)*44*R_;gt.set(i,x,y(x,z)-.06,z,r()*6,.8+r()*1.1)}for(let i=0;i<9;i++){const a=.5+i*.36;const x=cx+cos(a)*(47+r()*10),z=cz-sin(a)*(36+r()*12);oa.set(i,x,y(x,z)-.2,z,r()*6,.8+r()*.35)}for(let i=0;i<12;i++){const a=.2+i*.27;const x=cx+cos(a)*(62+r()*22),z=cz-sin(a)*(50+r()*18);pi.set(i,x,y(x,z)-.2,z,r()*6,.85+r()*.4)}
  on(53,60.4,t=>{for(let i=0;i<9;i++){const x=cx+20-i*2.1-(t-54)*1.0,z=cz+15+i*.35;sw.set(i,x,y(x,z)+Math.abs(sin(t*5+i))*.05,z,PI-.15,1.25)}sw.hide(9);fire(t,cx-6,y(cx-6,cz+8)+.5,cz+8,1.1,1,77);plume(t,cx-6,y(cx-6,cz+8)+2,cz+8,26,5,.9,.75,5,.3)})}
 // ===== 1940 flying boats, 1944 D-Day
 {const g=grp('fly',59.3,64.2);const f=single('flyboat',g);const mo=new Inst('flyboat',4,{parent:g});on(59.3,64.2,t=>{const u=(t-59.6)/3.6;const td=ss(.0,.40,u),e=1-Math.pow(1-clamp(u),1.6);const x=lerp(1403,1600,e),z=lerp(319,690,e),y=lerp(26,.95,td)+wv(x,z,t)*td;FBP.set(x,y+9,z);f.position.set(x,y,z);f.rotation.set(0,Math.atan2(-371,197),0,'YXZ');f.rotation.z=lerp(-.02,.055,td)*(1-ss(.8,1,u));{const o=1-ss(63.4,63.95,t);f.scale.setScalar(1.25*o+.0001)}
   const sp=ss(.36,.46,u)*(1-ss(.95,1.05,u)*.4)*(1-ss(1.02,1.2,u));if(sp>.01){const dx=197/420,dz=371/420;for(let i=0;i<210;i++){const q=rnd(i+40),a=(t*1.6+q())%1,b=q(),sd=i%2?1:-1;const bk=4+a*46*(.5+b);const X=x-dx*(bk-9)+dz*sd*(1.4+a*7*(.4+q())),Z=z-dz*(bk-9)-dx*sd*(1.4+a*7*(.4+q()));smoke.put(X,.3+(4.4+q()*3)*a*(1-a)*2.2,Z,(1+a*3.6),.95,.97,.98,.55*(1-a)*sp)}wake(t,x-dx*10,z-dz*10,Math.atan2(-dz,dx),60,.9*sp)}
   [[1440,560,.5],[1640,470,2.3],[1390,330,.9],[1560,330,2.0]].forEach(([X,Z,a],i)=>mo.set(i,X,wv(X,Z,t,.6)+.1,Z,a,1.2*(1-ss(63.4,63.95,t))+.0001))});
  const g2=grp('dday',62.6,68.2);const lc=new Inst('lct',60,{parent:g2}),lv=new Inst('lcvp',104,{parent:g2}),cu=new Inst('cutter83',24,{parent:g2}),ba=new Inst('balloon',30,{parent:g2});const path=[[620,-330],[1000,-140],[1269,111],[1500,480],[1670,880],[1625,1240],[1570,1560],[1784,2222],[2450,2700],[3400,3300],[4300,3700]];const C=new T.CatmullRomCurve3(path.map(p=>new T.Vector3(p[0],0,p[1])));C.arcLengthDivisions=500;const v=new T.Vector3(),d=new T.Vector3();const A=[[lc,60,2,38,1.2],[lv,104,4,58,1.5],[cu,24,2,100,1.4]];const wl=new T.InstancedMesh(new T.CylinderGeometry(.06,.06,1,4),propPlain(0x333333),30);wl.frustumCulled=false;g2.add(wl);const M=new T.Matrix4();
  on(62.6,68.2,t=>{const s=ss(62.9,63.5,t)*(1-ss(66.9,67.7,t));A.forEach(([I,n,c,off,sc],ai)=>{for(let i=0;i<n;i++){const row=Math.floor(i/c),sd=(i%c)-(c-1)/2;const w=clamp(.10+row/(n/c)*.86+(t-63)*.011,0,.999);C.getPointAt(w,v);C.getTangentAt(w,d);const o=(ai==1?sd*22+(sd>0?34:-34):sd*off)*(1+1.3*ss(1500,2100,v.z)*(v.z>1900?1:0));const x=v.x+d.z*o,z=v.z-d.x*o;const a=Math.atan2(-d.z,d.x);I.set(i,x,wv(x,z,t,1.3),z,a,sc*s,.03*sin(t*1.4+i),.025*sin(t*1.7+i*2));wake(t,x,z,a,ai?14:58,.55*s);if(ai==0&&i<30){const y=62+(i%5)*7+sin(t*.8+i)*2;ba.set(i,x+4,y,z+3,a+.25,1.15*s);M.compose(new T.Vector3(x+2,y/2,z+1.5),new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),new T.Vector3(4,y,3).normalize()),new T.Vector3(1,y*s+.001,1));wl.setMatrixAt(i,M)}}});wl.instanceMatrix.needsUpdate=true})}
 // ===== Sandbanks grows; the bungalow
 {const g=grp('sb',66.2,81);const b=single('bungalow',g);b.position.set(1684,hAt(1684,1600,0)+.3,1600);b.rotation.y=1.15;const y=new Inst('yacht',34,{parent:g}),m=new Inst('motoryacht',22,{parent:g}),cf=single('chainferry',g),fe=single('ferry',g);fe.position.set(2950,0,2500);fe.rotation.y=-.5;const P=[];for(let i=0;i<34;i++)P.push([1080+r()*560,820+r()*900,r()*6.28]);const Mo=[];for(let i=0;i<22;i++){const a=PI*.62+i*.075;let R_=150;const x0=1900,z0=1560;while(hAt(x0+cos(a+.5)*R_,z0-sin(a+.5)*R_*.95,0)>-.3&&R_<600)R_+=4;Mo.push([x0+cos(a+.5)*(R_+26),z0-sin(a+.5)*(R_+26)*.95,a+.5])}
  const pr=new T.InstancedMesh(new T.BoxGeometry(1,.35,2.6),propPlain(0xb8a588),22);Mo.forEach(([x,z,a],i)=>{const M=new T.Matrix4().compose(new T.Vector3(x-cos(a)*13+sin(a)*5,.9,z+sin(a)*13+cos(a)*5),new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),a),new T.Vector3(38,1,1));pr.setMatrixAt(i,M)});pr.frustumCulled=false;pr.castShadow=true;g.add(pr);
  on(66.2,81,t=>{const yr=U.uYear.value;b.visible=yr>1955;b.scale.setScalar(1.25*ss(1955,1960,yr));P.forEach(([x,z,a],i)=>{const v=ss(1952+i*1.6,1957+i*1.6,yr);const X=x+cos(a)*(t-67)*3,Z=z-sin(a)*(t-67)*3;y.set(i,X,wv(X,Z,t),Z,a,1.35*v,.1);if(i%2==0)wake(t,X,Z,a,12,.35*v)});Mo.forEach(([x,z,a],i)=>{const v=ss(1965+i*2,1972+i*2,yr);m.set(i,x,wv(x,z,t,.5),z,a+PI/2,.95*v)});pr.visible=yr>1968;const u=.5+.42*sin((t-67)*.35);cf.position.set(lerp(1880,1772,u),.3,lerp(1965,2170,u));cf.rotation.y=-Math.atan2(205,-108);cf.scale.setScalar(ss(1945,1947,yr));fe.scale.setScalar(ss(1973,1978,yr)*1.0);fe.position.x=2700+(t-67)*8;fe.position.z=2560+(t-67)*3})}
 {const g=grp('end',73.6,81);const y=new Inst('yacht',60,{parent:g});const P=[];for(let i=0;i<60;i++){let x,z;do{x=-1700+r()*3400;z=-900+r()*3000}while(hAt(x,z,0)>-1.2);P.push([x,z,r()*6.28])}on(73.6,81,t=>{P.forEach(([x,z,a],i)=>y.set(i,x+cos(a)*(t-78)*3,wv(x,z,t),z-sin(a)*(t-78)*3,a,1.5,.08));for(let i=0;i<60;i++)glow.put(P[i][0],16,P[i][1],3,1,.8,.5,.4);for(let i=0;i<26;i++){const p=[[-800,1878],[-585,1872]][i%2];glow.put(p[0]-34+(i>>1)*6,hAt(p[0],p[1])+6,p[1]-5,9,1,.5,.12,.6*ss(75.4,76.6,t))}})}
 // gulls everywhere near water
 {const gl=new Inst('gull',26,{shadow:false});on(0,81,t=>{const c=camera.position;for(let i=0;i<26;i++){const q=rnd(i+11);const R=22+q()*90;const a=q()*6.28+t*(.12+q()*.12)*(i%2?1:-1);const x=c.x+cos(a)*R+20*sin(t*.2+i),z=c.z+sin(a)*R,y=Math.max(4,c.y*.75+q()*16-2+sin(t+i)*2);const hide=(t>12&&t<19.4)||(t>40.6&&t<47.4);if(hide)gl.hide(i);else gl.set(i,x,y,z,-a+(i%2?-PI/2:PI/2),1.15,.35*sin(t*7+i*2))}})}
 // labels
 label(3.7,7.7,-690,36,1880,'FURZEY ISLAND',-40,-190,'22 OIL WELLS');label(.5,3.2,212,60,1000,'BROWNSEA ISLAND',60,-120);label(.7,3.2,-900,10,-1400,'POOLE',-70,-90);label(.9,3.2,1950,20,1600,'SANDBANKS',10,-70);
 label(9.0,11.5,WD[0]-.53,0,WD[1]+.2,'AVERAGE DEPTH',-300,40,'48 CM');LBL[LBL.length-1].big=128;
 label(14.6,16.2,-830,-8,2290,'A RIVER, FROZEN SOLID',60,-170);
 label(20.9,24.6,0,0,0,'10 METRES LONG',-10,-300,'MADE FROM ONE OAK');LBL[LBL.length-1].p=LBP;
 label(28.2,31.6,-1000,20,-1450,'POOLE, 1405',-10,-230,'THEY CALLED HIM "ARRIPAYE"');
 label(48.6,53.2,1960,12,1640,'SANDBANKS',30,-190,'£200 THE LOT?');
 label(56.0,59.2,-381,7,1408,'THE FIRST SCOUT CAMP',150,420,'1 AUGUST 1907');
 label(60.7,62.7,0,0,0,'FLYING BOATS',-120,-250,'BOAC’S WARTIME BASE');LBL[LBL.length-1].p=FBP;
 label(64.1,66.6,1600,2,1400,'300+ VESSELS',-60,-260,'BOUND FOR NORMANDY');
 label(70.9,74.1,1684,12,1600,'NORTH HAVEN POINT',30,-260,'£');
 label(76.6,79.7,-690,30,1880,'22 OIL WELLS',-20,-150);label(76.9,79.7,212,60,1000,'BROWNSEA',70,-110);label(77.2,79.7,-900,10,-1400,'POOLE',-70,-90);label(77.5,79.7,1950,20,1600,'SANDBANKS',10,-70);
}
const PCYL=new T.CylinderGeometry(.35,.4,2.6,7);PCYL.setAttribute('aK',new T.Float32BufferAttribute(new Float32Array(PCYL.attributes.position.count).fill(1),1));
const PM={};function propPlain(c){return PM[c]??=(()=>{return patch(new T.MeshLambertMaterial({color:c}),{key:'plain'})})()}
function plume(t,x,y,z,n,sz,rate,g,seed,al){for(let i=0;i<n;i++){const q=rnd(seed*31+i),a=(t*.16*rate+i/n+q()*.02)%1;smoke.put(x+a*sz*4.2+(q()-.5)*sz*a*2,y+a*sz*5.2,z+a*sz*1.6+(q()-.5)*sz*a*2,sz*(.16+a*.9),g,g*.97,g*.93,al*(1-a)*Math.min(1,a*7))}}
function fire(t,x,y,z,s,k,seed){if(k<=0)return;const n=s>2?54:30;for(let i=0;i<n;i++){const q=rnd(seed*77+i),a=(t*(1.1+q()*.7)+i/n)%1;const X=x+(q()-.5)*s*1.7*(1-a*.75),Z=z+(q()-.5)*s*1.3*(1-a*.6);glow.put(X+a*s*.35,y-s*.25+a*s*1.9*k*(.6+q()*.7),Z,s*(.30-.22*a)*k,1,.40-.26*a,.07*(1-a),.42*(1-a)*Math.min(1,a*8)*k)}glow.put(x,y+s*.6,z,s*3.4,1,.30,.06,.13*k);if(s>2)for(let i=0;i<30;i++){const q=rnd(seed*91+i),a=(t*.17+i/30)%1;const g=.09+.16*a;smoke.put(x+a*s*13+(q()-.5)*s*2*a,y+s*1.2+a*s*8.5,z-a*s*3+(q()-.5)*s*2*a,s*(.6+a*2.5),g*1.25,g,g*.92,.62*(1-a)*Math.min(1,a*6)*k)}}
// foam wakes are drawn as soft flat puffs on the water
let wakeI=0;function wake(t,x,z,a,len,al){if(al<=.02)return;const c=camera.position;const D=Math.hypot(c.x-x,c.z-z);if(D>2200)return;const n=D<500?9:4;for(let i=0;i<n;i++){const u=(i+((t*1.2+x*.01)%1))/n;const b=len*(.35+u*1.5);for(const s of[-1,1])smoke.put(x-cos(a)*b+sin(a)*s*len*.12*u*2.2,.25,z+sin(a)*b+cos(a)*s*len*.12*u*2.2,len*(.05+u*.1),.92,.95,.95,al*(1-u)*.8)}}
// ------- captions
const CAPS=C_=>C_;let TIM=null;
const DISP=['This harbour is | *hiding* an *oil field*','There are more than | *twenty oil wells* | on that island, | tucked behind the trees','And the water around it | averages just | *48 cm* deep','Because in the | last ice age, | this was a | *frozen river valley*. | Then the ice melted, | and the *sea poured in*','Around *300 BC*, | people crossed it in a | *ten-metre boat* | carved from a | *single oak*','In *1405*, | French and Spanish ships | *attacked Poole*, | because a local pirate, | *Harry Paye*, | kept raiding them','His reply? | He’s said to have | sailed home with | *120 captured ships*','Then *Newfoundland cod* | made Poole *rich*','And in *1747*, | smugglers broke into | the *Custom House*, | to steal back | *their own tea*','In the *1890s*, | this empty sandbank | reportedly sold for | *£200*. | Remember that','In *1907*, | twenty boys camped on | *Brownsea Island*, | and that’s how | the *Scouts* began','In the war, | *flying boats* used | the harbour as a runway, | and over *300 vessels* | left here for *D-Day*','And that | *£200* sandbank? | In 2023, | one *bungalow* there | sold for *£13.5 million*','Which town should we | *rewind next*? | Tell me in | the comments, | and follow for more | *everyday genius*'];
// phrase start times, measured from the recorded voice
const PH=[[1.45],[4.12,5.25,6.2],[9.25,10.28],[12.78,14.0,14.55,15.95,17.3],[21.15,22.35,23.55,24.25],[26.75,27.9,29.05,30.3,31.08],[33.3,34.1,35.0],[39.3],[42.6,43.72,44.92,45.78],[48.6,49.88,51.1,52.52],[55.2,56.6,57.77,58.45],[60.65,61.92,63.5,65.1],[67.45,69.3,70.72,71.74],[75.45,76.65,77.12,77.95,78.95]];
let CH=[];function mkCaps(){TIM.lines.forEach((l,i)=>{let hot=false;const ws=DISP[i].split(' ').filter(w=>w!='|').map(w=>{let h=hot;if(w.startsWith('*')){h=true;hot=true}const e=/\*[.,?!]*$/.test(w.slice(1))||(/^\*[^*]+\*/.test(w));if(e)hot=false;return{w:w.replace(/\*/g,''),h}});
  // split into short phrases at punctuation or ~3-4 words
  const ph=[];let k_=0;DISP[i].split(' | ').forEach(q=>{const n=q.split(' ').length;ph.push(ws.slice(k_,k_+n));k_+=n});
  const wt=p=>p.reduce((a,b)=>a+Math.max(2.2,b.w.replace(/[^\w]/g,'').length)+(/\d/.test(b.w)?b.w.length*1.7:0),0)+(/[.,?!]$/.test(p[p.length-1].w)?2.6:0);const tot=ph.reduce((a,p)=>a+wt(p),0);let c=0;
  // snap phrase boundaries to real pauses in the voice
  const B=[0];ph.forEach(p=>{c+=wt(p);let b=c/tot*l.dur;B.push(b)});for(let k=1;k<B.length-1;k++){let best=null;for(const[a,z]of l.pauses){const m=(a+z)/2;if(Math.abs(m-B[k])<.6&&/[.,?!]$/.test(ph[k-1][ph[k-1].length-1].w)&&(!best||Math.abs(m-B[k])<Math.abs(best-B[k])))best=z}if(best)B[k]=best}for(let k=1;k<B.length;k++)B[k]=Math.max(B[k],B[k-1]+.18);
  PH[i].forEach((b,k)=>B[k+1]=b-l.start);
  ph.forEach((p,k)=>CH.push({a:l.start+B[k]-.04,b:l.start+(k==ph.length-1?l.dur+.12:B[k+1]-.04),p}))})}
const ov=document.createElement('canvas');ov.width=W;ov.height=H;const g=ov.getContext('2d');
let vig;function text(s,x,y,size,col,{font='LatoB',sp=0,sh=1,al=1}={}){g.save();g.globalAlpha=al;g.font=`${size}px ${font}`;g.letterSpacing=sp+'px';g.textBaseline='alphabetic';g.shadowColor=`rgba(0,0,0,${.55*sh})`;g.shadowBlur=size*.28;g.shadowOffsetY=size*.05;g.lineJoin='round';g.lineWidth=size*.09;g.strokeStyle='rgba(8,14,26,.55)';g.strokeText(s,x,y);g.fillStyle=col;g.fillText(s,x,y);g.shadowColor='transparent';g.fillText(s,x,y);const w=g.measureText(s).width;g.restore();return w}
const meas=(s,size,font='LatoB',sp=0)=>{g.font=`${size}px ${font}`;g.letterSpacing=sp+'px';return g.measureText(s).width};
const YEL='#ffd23f';
function overlay(t){g.clearRect(0,0,W,H);g.drawImage(renderer.domElement,0,0);
 if(!vig){vig=g.createLinearGradient(0,0,0,H);vig.addColorStop(0,'rgba(6,14,34,.22)');vig.addColorStop(.22,'rgba(6,14,34,.10)');vig.addColorStop(.34,'rgba(6,12,28,0)');vig.addColorStop(.8,'rgba(6,12,28,0)');vig.addColorStop(1,'rgba(6,12,28,.26)')}g.fillStyle=vig;g.fillRect(0,0,W,H);
 // labels pinned to real places
 const v=new T.Vector3();for(const l of LBL){if(t<l.a||t>l.b)continue;const SZ=l.big||46,SF=l.big?'Anton':'LatoB';const k=ss(l.a,l.a+.35,t)*(1-ss(l.b-.25,l.b,t));v.copy(l.p).project(camera);if(v.z>1)continue;const x=(v.x*.5+.5)*W,y=(-v.y*.5+.5)*H;if(x<-60||x>W+60||y<380||y>H-120)continue;let sub=l.sub,sz=34;if(sub=='£'){const u=ss(70.8,72.5,t);sub='£'+(Math.round(Math.exp(lerp(Math.log(200),Math.log(13.5e6),u))/(u>.999?1:1))).toLocaleString('en-GB');if(u>=.999)sub='£13,500,000'}const bw=Math.max(meas(l.txt,34,'LatoB',1.5),sub?meas(sub,SZ,SF):0);let X=clamp(x+l.dx,bw/2+50,W-bw/2-60),Y=Math.max(sub?600:550,y+l.dy*(.6+.4*k));g.save();g.globalAlpha=k;g.strokeStyle='rgba(255,255,255,.95)';g.lineWidth=3;g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=6;g.beginPath();g.moveTo(x,y);l.big?g.lineTo(lerp(x,X+bw/2+14,k),lerp(y,Y-SZ*.36,k)):g.lineTo(lerp(x,X,k),lerp(y,Y+14,k));g.stroke();g.fillStyle=YEL;g.beginPath();g.arc(x,y,8,0,7);g.fill();g.restore();text(l.txt,X-meas(l.txt,34,'LatoB',1.5)/2,Y-(sub?SZ*1.04:0),34,'#fff',{sp:1.5,al:k});if(sub)text(sub,X-meas(sub,SZ,SF)/2,Y,SZ,YEL,{al:k,font:SF})}
 // counters
 const cnt=(a,b,n,txt)=>{if(t<a||t>b)return;const k=ss(a,a+.25,t)*(1-ss(b-.3,b,t));const s=Math.round(n)+'';const sz=170;text(s,W/2-meas(s,sz,'Anton')/2,1560,sz,YEL,{font:'Anton',al:k});text(txt,W/2-meas(txt,40,'LatoB',3)/2,1625,40,'#fff',{sp:3,al:k})};
 cnt(33.6,37.6,120*ss(33.7,36.2,t),'CAPTURED SHIPS');
 // year + place in time
 const yl=yearLabel(t),sp=Math.abs(yearAt(t+.03)-yearAt(t-.03));const spin=sp>.6;const sz=132;const j=spin?sin(t*90)*2.2:0;text(yl,W/2-meas(yl,sz,'Anton',2)/2,300+j,sz,'#fff',{font:'Anton',sp:2});
 // time ruler: from the ice age to today, log-spaced
 {const y=yearAt(t),pos=q=>{const ago=2026-q;return 1-Math.log(1+ago/12)/Math.log(1+27026/12)};const x0=230,x1=850,Y=334;g.save();g.globalAlpha=.9;g.fillStyle='rgba(255,255,255,.35)';g.fillRect(x0,Y,x1-x0,4);const X=lerp(x0,x1,clamp(pos(y)));g.fillStyle=YEL;g.fillRect(x0,Y,X-x0,4);for(const q of[-25000,-300,1405,1747,1907,1944,2023]){g.fillStyle='rgba(255,255,255,.75)';g.fillRect(lerp(x0,x1,pos(q))-1.5,Y-4,3,12)}g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=8;g.fillStyle=YEL;g.beginPath();g.arc(X,Y+2,11,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(X,Y+2,4.5,0,7);g.fill();g.restore()}
 const c=CH.find(c=>t>=c.a&&t<c.b);if(c){const k=clamp((t-c.a)/.12);let size=66;const words=c.p.map(w=>({s:w.w.replace(/[.,]$/,'').toUpperCase(),h:w.h}));let tw=words.reduce((a,w,i)=>a+meas(w.s,size)+(i?18:0),0);if(tw>960){size*=960/tw;tw=960}let x=W/2-tw/2;const e=1-Math.pow(1-k,3);const yb=424+(1-e)*14;words.forEach(w=>{text(w.s,x,yb,size,w.h?YEL:'#fff',{al:e});x+=meas(w.s,size)+18*size/66})}
}
// ------- world state over time
function state(t){const y=yearAt(t);U.uT.value=t;U.uYear.value=y;
 U.uSea.value=k1([[0,0],[11.7,0],[12.6,-26],[16.5,-26],[17.1,-10],[17.75,-3.6],[18.8,0],[90,0]],t,false);
 U.uSnow.value=ss(11.9,13.0,t)*(1-ss(15.4,16.5,t));U.uWild.value=ss(15.3,16.4,t)*(1-ss(19.0,19.8,t));U.uTree.value=1-ss(11.9,12.6,t)*(1-ss(18.5,19.4,t));U.uFlood.value=ss(15.6,16,t)*(1-ss(18.4,19.2,t));
 U.uOld.value=t<11.7?0:t<12.4?ss(11.7,12.3,t):t<66.8?1:1-ss(66.8,68.6,t);
 U.uMod.value=k1([[0,1],[11.7,1],[12.5,-.1],[46.9,-.1],[47.8,.16],[59.5,.2],[60.1,.42],[66.7,.5],[70.4,1],[90,1]],t);U.uSB.value=k1([[0,1],[11.8,1],[12.4,0],[59.5,0],[60.1,.22],[66.7,.25],[70.6,1],[90,1]],t);U.uIsl.value=t<12?1:t>73?1:.0;
 U.uWave.value=t>19&&t<25?.6:t>62.8&&t<66.8?1.15:1;U.uRefl.value=0}
function frame(t){t=clamp(t,0,TOTAL-.001);state(t);light(t);
 const c=camAt(t);const sh=.35;camera.position.set(c[0]+sin(t*.9)*sh*Math.min(4,c[1]*.02),Math.max(c[1]+sin(t*.7+1)*sh*Math.min(3,c[1]*.015),0),c[2]);const gy=Math.max(hAt(c[0],c[2]),U.uSea.value)+1.3;if(camera.position.y<gy)camera.position.y=gy;camera.fov=c[6];camera.near=clamp(camera.position.y*.12,.25,6);camera.updateProjectionMatrix();camera.lookAt(c[3],c[4],c[5]);camera.updateMatrixWorld();
 // shadow box follows the action
 const d=Math.hypot(c[3]-c[0],c[4]-c[1],c[5]-c[2]);const R=clamp(d*.75,26,1050);const f=clamp(R/d,.0,.8);const F=new T.Vector3(lerp(c[0],c[3],f),0,lerp(c[2],c[5],f));const q=R*2/4096*8;F.x=Math.round(F.x/q)*q;F.z=Math.round(F.z/q)*q;sun.target.position.copy(F);sun.position.copy(F).addScaledVector(U.uSun.value,3000);const sc=sun.shadow.camera;sc.left=sc.bottom=-R;sc.right=sc.top=R;sc.near=500;sc.far=5200;sc.updateProjectionMatrix();sun.shadow.normalBias=R/900;sun.shadow.bias=-.00025;
 for(const k in G)G[k].visible=t>=G[k].userData[0]&&t<=G[k].userData[1];
 bld.visible=U.uYear.value>1852;smoke.begin();glow.begin();for(const[a,b,fn]of up)if(t>=a&&t<=b)fn(t);smoke.end();glow.end();
 updateTerrain();updateTrees({modern:U.uYear.value>1895,shR:R,treeNear:c[1]>250?450:650,treeFar:c[1]>250?8000:4200});
 const s0=water.scale.x;water.position.set(0,U.uSea.value,0);
 reflect();renderer.render(scene,camera);overlay(t)}
let HS;window.ready=(async()=>{await init();HS=await fetch('data/houses.json').then(r=>r.json());TIM=await fetch('voice/timing.json').then(r=>r.json());mkCaps();await Promise.all([document.fonts.load('80px Anton'),document.fonts.load('40px LatoB')]);build();window.ok=1})();
window.shot=(t,q=.95,s=1)=>{frame(t);if(s==1)return ov.toDataURL('image/jpeg',q);const c=document.createElement('canvas');c.width=W*s;c.height=H*s;const x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(ov,0,0,W*s,H*s);return c.toDataURL('image/jpeg',q)};
window.info=()=>renderer.info.render;window.CH=()=>CH.map(c=>[c.a.toFixed(2),c.p.map(w=>w.h?'*'+w.w+'*':w.w).join(' ')]);
