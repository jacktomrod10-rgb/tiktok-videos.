// World engine for the Poole film: real terrain, sea, sky, buildings and trees, all driven by a few global uniforms.
import * as T from 'three';
export const W=1080,H=1920; export {T};
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,u)=>a+(b-a)*u, ss=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
export const rnd=s=>{let a=s*1831565813|0;return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
T.ColorManagement.enabled=true;
const D='data/'; const X0=-9600,Z0=-6144,SZ=16384,HN=4096;
export const U={uT:{value:0},uYear:{value:2026},uSea:{value:0},uOld:{value:0},uMod:{value:1},uSB:{value:1},uSnow:{value:0},uWild:{value:0},uMud:{value:0},uTree:{value:1},uNight:{value:0},uIsl:{value:1},uFlood:{value:0},uWave:{value:1},uWind:{value:1},
 uSun:{value:new T.Vector3(.5,.5,.5)},uSunC:{value:new T.Color(1,1,1)},uZen:{value:new T.Color(.2,.4,.8)},uHor:{value:new T.Color(.7,.8,.9)},uFog:{value:new T.Color(.7,.8,.9)},uFogS:{value:new T.Color(1,.8,.6)},uFogD:{value:1/9000},uCloud:{value:.5},uCloudC:{value:new T.Color(1,1,1)},uCloudD:{value:new T.Color(.6,.65,.75)},
 uH:{value:null},uA:{value:null},uM:{value:null},uK:{value:null},uN:{value:null},uSBa:{value:null},uSBm:{value:null},uTown:{value:null},uWv:{value:null},uI:{value:null},uRef:{value:null},uRefl:{value:0},uClip:{value:-1e6},uRes:{value:new T.Vector2(W,H)}};
const COMMON=`
uniform float uT,uYear,uSea,uOld,uMod,uSB,uSnow,uWild,uMud,uTree,uNight,uIsl,uFogD,uCloud,uRefl,uClip,uFlood,uWave,uWind; uniform vec3 uSun,uSunC,uZen,uHor,uFog,uFogS,uCloudC,uCloudD; uniform sampler2D uH,uN,uWv; uniform vec2 uRes;
vec2 huv(vec2 w){return (w-vec2(${X0}.,${Z0}.))/${SZ}.;}
float hAt(vec2 w){vec2 h=texture2D(uH,huv(w)).rg;return mix(h.r,h.g,uOld);}
`;
const SKYF=`
vec3 skyG(vec3 d){float y=clamp(d.y,0.,1.);vec3 c=mix(uHor,uZen,pow(y,.55));float s=max(dot(d,uSun),0.);c+=uSunC*(.22*pow(s,6.)+.35*pow(s,40.));return c;}
vec3 fogC(vec3 d){float s=max(dot(d,normalize(vec3(uSun.x,max(uSun.y*.4,.02),uSun.z))),0.);return mix(uFog,uFogS,pow(s,5.)*.85);}
`;
T.ShaderChunk.fog_pars_vertex='varying vec3 vFV;'; T.ShaderChunk.fog_vertex='vFV=mvPosition.xyz;';
T.ShaderChunk.fog_pars_fragment='varying vec3 vFV;'; T.ShaderChunk.fog_fragment=`{vec3 wv=vFV*mat3(viewMatrix);float d=length(wv);float yy=cameraPosition.y+wv.y; if(yy<uClip) discard; vec3 wd=wv/d;float hm=mix(1.,.55,clamp((cameraPosition.y+yy)*.5/900.,0.,1.));float f=1.-exp(-pow(d*uFogD*hm,1.35));gl_FragColor.rgb=mix(gl_FragColor.rgb,fogC(wd),clamp(f,0.,1.));}`;
T.ShaderChunk.tonemapping_pars_fragment=T.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }',`vec3 CustomToneMapping(vec3 c){c*=toneMappingExposure;float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.1);c=max(c,0.);vec3 x=c*.92;return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14)*1.02,0.,1.);}`);
// fog must run before tone mapping so haze and sky agree
for(const k of ['lambert','basic']) (T.ShaderLib[k].fragmentShader=T.ShaderLib[k].fragmentShader.replace('#include <fog_fragment>','').replace('#include <tonemapping_fragment>','#include <fog_fragment>\n#include <tonemapping_fragment>'));
export const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.setPixelRatio(1);renderer.setSize(W,H);renderer.toneMapping=T.CustomToneMapping;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.sortObjects=true;
export const scene=new T.Scene();scene.fog=new T.Fog(0xffffff,1,2);
export const camera=new T.PerspectiveCamera(42,W/H,1,42000);
export const sun=new T.DirectionalLight(0xffffff,3);sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);sun.shadow.bias=-.0006;sun.shadow.normalBias=.5;scene.add(sun,sun.target);
export const hemi=new T.HemisphereLight(0xaaccff,0x887755,1.2);scene.add(hemi);
export function patch(mat,{vs=[],fs=[],vh='',fh='',u={},key=''}){
  mat.onBeforeCompile=s=>{Object.assign(s.uniforms,U,u);s.vertexShader=COMMON+vh+'\n'+s.vertexShader;s.fragmentShader=COMMON+SKYF+fh+'\n'+s.fragmentShader;for(const[a,b]of vs)s.vertexShader=s.vertexShader.replace(a,b);for(const[a,b]of fs)s.fragmentShader=s.fragmentShader.replace(a,b);};
  mat.customProgramCacheKey=()=>key;return mat;}
const tl=new T.TextureLoader(); const loadT=(f,srgb=true,rep=false)=>new Promise((r,j)=>tl.load(D+f,t=>{t.flipY=false;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.anisotropy=8;t.minFilter=T.LinearMipmapLinearFilter;if(rep)t.wrapS=t.wrapT=T.RepeatWrapping;r(t)},undefined,j));
let HD; const h2f=T.DataUtils.fromHalfFloat;
export function hAt(x,z,old=U.uOld.value){const u=clamp((x-X0)/4-.5,0,HN-2),v=clamp((z-Z0)/4-.5,0,HN-2),i=u|0,j=v|0,a=u-i,b=v-j,g=(p,q,c)=>h2f(HD[((q*HN+p)<<1)+c]);const f=c=>lerp(lerp(g(i,j,c),g(i+1,j,c),a),lerp(g(i,j+1,c),g(i+1,j+1,c),a),b);return old<=0?f(0):old>=1?f(1):lerp(f(0),f(1),old)}
// ---------------- terrain (quadtree-ish LOD tiles, height in the vertex shader)
const terrain=new T.Group(); let tiles=[];
function gridGeo(n){const p=[],s=[],ix=[];for(let j=0;j<=n+2;j++)for(let i=0;i<=n+2;i++){const ci=clamp(i-1,0,n),cj=clamp(j-1,0,n),sk=(i==0||j==0||i==n+2||j==n+2)?1:0;p.push(ci/n-.5,0,cj/n-.5);s.push(sk)}const w=n+3;for(let j=0;j<w-1;j++)for(let i=0;i<w-1;i++){const a=j*w+i;ix.push(a,a+w,a+1,a+1,a+w,a+w+1)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(p.map((_,i)=>i%3==1?1:0),3));g.setAttribute('aS',new T.Float32BufferAttribute(s,1));g.setIndex(ix);g.boundingSphere=new T.Sphere(new T.Vector3(),1.2);return g}
function terrainMat(){return patch(new T.MeshLambertMaterial(),{key:'terr',vh:'attribute float aS;varying vec3 vW;',vs:[['#include <begin_vertex>','vec2 wp=(modelMatrix*vec4(position,1.)).xz;vec3 transformed=vec3(position.x,hAt(wp)-aS*14.,position.z);vW=vec3(wp.x,transformed.y,wp.y);']],
 fh:`varying vec3 vW;uniform sampler2D uA,uM,uK,uSBa,uSBm,uTown,uI;
 float win(vec2 w,vec2 o,float s,out vec2 uv){uv=(w-o)/s;vec2 e=min(uv,1.-uv);return smoothstep(0.,.04,min(e.x,e.y));}`,
 fs:[['#include <color_fragment>',`
 vec2 w=vW.xz,uv=huv(w),q;float h=hAt(w);float dist=length(vFV);
 vec3 n1=texture2D(uN,w/900.).rgb,n2=texture2D(uN,w/137.).rgb,n3=mix(vec3(.5),texture2D(uN,w/19.).rgb,exp(-dist/1100.)),n4=mix(vec3(.5),texture2D(uN,w/3.1).rgb,exp(-dist/200.));
 vec3 an=texture2D(uA,uv).rgb,mo=texture2D(uM,uv).rgb;vec3 k=texture2D(uK,uv).rgb;
 float a=win(w,vec2(1400.,780.),1536.,q);if(a>0.){vec3 sa=texture2D(uSBa,q).rgb,sm=texture2D(uSBm,q).rgb;float g=smoothstep(-.08,.08,uSB*1.16-.08-(n2.r*.6+n1.g*.4));an=mix(an,mix(sa,sm,g),a);mo=mix(mo,mix(sa,sm,g),a);}
 a=win(w,vec2(-1700.,-2100.),1536.,q);if(a>0.)an=mix(an,texture2D(uTown,q).rgb,a);
 a=win(w,vec2(-1700.,1100.),2048.,q);if(a>0.){vec3 s=texture2D(uI,q).rgb;an=mix(an,s,a*uIsl);mo=mix(mo,s,a*uIsl);}
 float gd=length(w-vec2(-900.,-1450.));float gr=smoothstep(-500.,500.,uMod*9500.-gd+(n1.r-.5)*2600.);vec3 col=mix(an,mo,gr);
 float dt=mix(1.,.78+.44*n2.g,.7)*mix(1.,.74+.52*n3.g,exp(-dist/900.))*mix(1.,.7+.6*n4.b,exp(-dist/120.));
 float nr=exp(-dist/520.);vec3 hu=mix(vec3(1.18,1.06,.72),vec3(.80,1.02,.88),smoothstep(.35,.65,n2.r*.55+n3.r*.45));col*=mix(vec3(1.),hu,nr*.75);col*=dt;float lm=dot(col,vec3(.3,.55,.15));col=mix(vec3(lm),col,.86)*1.12;
 col=mix(col,col*vec3(.62,.66,.5),smoothstep(.55,.72,n3.g*.6+n4.g*.4)*nr*.6);
 {float gx=max(0.,col.g-max(col.r,col.b*1.1));col.g-=gx*.30;col.r+=gx*.10;}
 // sea floor laid bare: mud, then tundra or young forest
 float bed=1.-smoothstep(-.15,.35,h);vec3 mud=vec3(.23,.19,.125)*(.75+.5*n2.r)*(.85+.3*n3.b);mud=mix(mud,vec3(.13,.15,.10),k.b*.6);
 vec3 sandb=vec3(.50,.43,.28)*(.8+.4*n3.g);col=mix(col,mix(sandb,mud,smoothstep(0.,-.6,h)),bed);
 vec3 wild=mix(vec3(.075,.105,.040),vec3(.155,.150,.072),smoothstep(.35,.65,n1.r*.6+n2.b*.4))*(.7+.6*n2.g);wild=mix(wild,vec3(.27,.23,.12),smoothstep(.58,.68,n2.r)*.4);
 col=mix(col,wild*(.8+.4*n3.r),uWild);
 vec3 tun=1.25*mix(vec3(.20,.165,.10),vec3(.13,.15,.07),n2.r)*(.75+.5*n3.g);col=mix(col,tun,uSnow*.85);
 float rv=k.b;float ed=n2.r*.5+n3.r*.18+n1.g*.25;float ri=smoothstep(.20,.36,rv+(ed-.45)*.42);
 if(uSnow+uWild>.01&&rv>.05){vec3 ice=mix(vec3(.30,.50,.62),vec3(.72,.86,.93),smoothstep(.35,.7,n3.r*.6+n2.b*.4));float crack=smoothstep(.49,.5,n3.g)*smoothstep(.53,.51,n3.g);ice=mix(ice,vec3(.12,.30,.42),crack*.6);vec3 rw=vec3(.07,.18,.22);col=mix(col,vec3(.42,.38,.27),smoothstep(.05,.22,rv+(ed-.45)*.3)*max(uSnow,uWild)*.7);col=mix(col,mix(rw,ice,uSnow),ri*max(uSnow,uWild));}
 float sn=smoothstep(.62-uSnow*.25,.72-uSnow*.19,n1.r*.45+n2.g*.4+n3.r*.2);col=mix(col,vec3(.80,.85,.92)*(.88+.16*n3.g),sn*smoothstep(0.,.25,uSnow)*(1.-ri*.75));
 // wet edge
 col*=mix(.8,1.,smoothstep(uSea-.05,uSea+.5,h));
 diffuseColor.rgb=col;`],
 ['#include <normal_fragment_begin>',`float faceDirection=1.;vec3 normal;{float e=5.;vec2 w_=vW.xz;float hx=hAt(w_+vec2(e,0.))-hAt(w_-vec2(e,0.)),hz=hAt(w_+vec2(0.,e))-hAt(w_-vec2(0.,e));vec3 nn=vec3(-hx/(2.*e),1.,-hz/(2.*e));float dd=length(vFV);vec2 b=(texture2D(uN,w_/23.).rg-.5)*.5*exp(-dd/1500.)+(texture2D(uN,w_/4.3).gb-.5)*.55*exp(-dd/160.);nn.xz+=b;normal=normalize((viewMatrix*vec4(normalize(nn),0.)).xyz);}vec3 nonPerturbedNormal=normal;`]]})}
export function updateTerrain(){const c=camera.position;for(const m of tiles){const d=Math.hypot(Math.max(0,Math.abs(c.x-m.position.x)-m.userData.s/2),Math.max(0,Math.abs(c.z-m.position.z)-m.userData.s/2),c.y*.7);const l=d<420?0:d<1000?1:d<2300?2:d<5500?3:4;m.geometry=LODS[l]}}
let LODS;
// ---------------- water
export let water; function mkWater(){const g=new T.PlaneGeometry(90000,90000,1,1);g.rotateX(-Math.PI/2);
 const m=patch(new T.MeshLambertMaterial({transparent:true}),{key:'water',vh:'varying vec3 vW;',vs:[['#include <fog_vertex>','#include <fog_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;']],fh:`varying vec3 vW;uniform sampler2D uA,uM,uRef;`,
 fs:[['#include <color_fragment>',`vec2 w=vW.xz,uv=huv(w);float dist=length(vFV);bool inn=uv.x>0.&&uv.x<1.&&uv.y>0.&&uv.y<1.;float h=inn?hAt(w):-20.;if(uv.x>.985||uv.y>.985)h=-20.;float dep=uSea-h;if(dep<-.02)discard;
 vec3 nA=texture2D(uN,w/410.+uT*.004).rgb,nB=texture2D(uN,w/61.-uT*.013).rgb,nC=texture2D(uN,w/9.7+vec2(uT*.05,-uT*.03)).rgb;
 vec3 deep=vec3(.012,.085,.105),shal=vec3(.10,.27,.235);vec3 wc=mix(shal,deep,1.-exp(-dep*.38));vec3 sat=mix(texture2D(uM,clamp(uv,0.,1.)).rgb,texture2D(uA,clamp(uv,0.,1.)).rgb,uOld);
 float useS=inn?(1.-uFlood)*.72*smoothstep(-3.,-.5,uSea):0.;useS*=smoothstep(0.,.05,min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y)));wc=mix(wc,sat*vec3(.80,1.05,1.16),useS);
 wc*=.88+.24*nA.r;wc*=1.+(texture2D(uWv,w/95.+vec2(uT*.012,uT*.007)).b-.5)*.22;wc=mix(wc,vec3(.17,.37,.33),.72*(1.-smoothstep(0.,1.1,dep))*(1.-uFlood*.6));float wl=dot(wc,vec3(.3,.55,.15));wc=mix(wc,wl*vec3(.42,1.02,1.32),.42);float al=mix(.22,.97,smoothstep(0.,uRefl>0.?1.3:.55,dep));al=mix(al,min(1.,al+.25),smoothstep(300.,1500.,dist));
 float fm=smoothstep(.5+dep*(1.1-uFlood*.75),.62+dep*(1.1-uFlood*.75),nB.r*.45+nC.g*.35+.2+.09*sin(uT*1.3+nA.g*12.));fm*=1.-smoothstep(.45+uFlood*1.8,.9+uFlood*2.6,dep);fm*=mix(1.,.6,smoothstep(500.,3000.,dist));
 wc=mix(wc,vec3(.86,.9,.9),fm*.75);al=max(al,fm*.8);diffuseColor=vec4(wc,al);`],
 ['#include <opaque_fragment>',`{vec3 Vd=normalize(cameraPosition-vW);float fd=exp(-dist/1300.),f2=exp(-dist/220.);mat2 m2=mat2(.8,.6,-.6,.8);vec2 g=(texture2D(uWv,w/95.+vec2(uT*.012,uT*.007)).rg-.5)*.30*mix(.5,1.,fd)+(texture2D(uWv,m2*w/27.-vec2(uT*.031,-uT*.012)).rg-.5)*.27*exp(-dist/480.)+(texture2D(uWv,w.yx/7.3+vec2(uT*.07,uT*.045)).rg-.5)*.26*exp(-dist/75.);
 vec3 N=normalize(vec3(g.x*uWave,1.,g.y*uWave));float F=.035+.965*pow(1.-max(dot(N,Vd),0.),4.6);F*=.86;vec3 R=reflect(-Vd,N);R.y=abs(R.y);vec3 sk=skyG(R);
 if(uRefl>0.){vec2 su=gl_FragCoord.xy/uRes;su.x=1.-su.x;su.x=1.-su.x;vec4 rr=texture2D(uRef,vec2(su.x,su.y)+N.xz*vec2(.035,.06));sk=mix(sk,rr.rgb,uRefl);}
 float sp=pow(max(dot(R,uSun),0.),260.)*2.6+pow(max(dot(R,uSun),0.),34.)*.12;{float q=dot(outgoingLight,vec3(.3,.55,.15));outgoingLight=mix(outgoingLight,q*vec3(.50,1.04,1.24),.5*(1.-fm)*(1.-uNight*.5));}outgoingLight=mix(outgoingLight,sk,F*(1.-fm*.8))+uSunC*sp*(1.-fm);diffuseColor.a=max(diffuseColor.a,F);}
 #include <opaque_fragment>`]]});m.uniforms;water=new T.Mesh(g,m);water.receiveShadow=true;water.renderOrder=2;water.frustumCulled=false;Object.assign(U,{});return water}
// ---------------- sky
let dome;function mkSky(){const m=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:U,vertexShader:'varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
 fragmentShader:COMMON+SKYF+`varying vec3 vD;void main(){vec3 d=normalize(vD);vec3 c=skyG(d);if(d.y>-.02){vec2 p=d.xz/(max(d.y,0.)+.11);vec2 q=p*.055+uT*.0011;float n=texture2D(uN,q).r*.55+texture2D(uN,q*2.7+.3).g*.3+texture2D(uN,q*5.1+vec2(uT*.0009,0.)).b*.15;float n_=texture2D(uN,q+uSun.xz*.012).r*.55+texture2D(uN,(q+uSun.xz*.012)*2.7+.3).g*.3+.075;
 float cv=smoothstep(1.-uCloud*.62,1.18-uCloud*.5,n+.24);float lit=clamp(.5+(n-n_)*5.,0.,1.);vec3 cc=mix(uCloudD,uCloudC,lit);cc+=uSunC*pow(max(dot(d,uSun),0.),8.)*.35;c=mix(c,cc,cv*smoothstep(-.01,.16,d.y)*.92);}
 float s=max(dot(d,uSun),0.);c+=uSunC*smoothstep(.99955,.9998,s)*6.;c=mix(fogC(d),c,smoothstep(-.005,.075,d.y));gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`.replace('void main()','\n#include <tonemapping_pars_fragment>\n#include <colorspace_pars_fragment>\nvoid main()')});
 // three injects the tonemapping function itself; remove the duplicate includes
 m.fragmentShader=m.fragmentShader.replace('#include <tonemapping_pars_fragment>\n#include <colorspace_pars_fragment>','');m.toneMapped=true;
 dome=new T.Mesh(new T.SphereGeometry(100,48,32),m);dome.frustumCulled=false;dome.renderOrder=-10;return dome}
// ---------------- models from Blender
let MB,MI;const GC={};
export const propVS=[['#include <begin_vertex>',`vec3 transformed=vec3(position);vK=aK;
 #ifdef USE_INSTANCING
 vec3 ip=instanceMatrix[3].xyz;
 #else
 vec3 ip=modelMatrix[3].xyz;
 #endif
 if(aK>.72&&aK<.87){float s=sin(uT*5.+position.x*1.3+position.y*.7+ip.x*.3)*.06+sin(uT*3.1+position.y*1.1+ip.z*.2)*.05;transformed+=normal*s*uWind*min(1.,abs(position.y)*.2);}
 if(aK>.87&&aK<.95){transformed.xz+=vec2(sin(uT*1.7+ip.x*.13+position.y*.4),cos(uT*1.3+ip.z*.11))*.012*position.y*uWind;}`]];
const GRAIN=`{vec3 wq=cameraPosition+vFV*mat3(viewMatrix);float L=length(vFV);float a=exp(-L/90.);if(a>.03){float n=vK>.87&&vK<.95?(texture2D(uN,wq.xz*.23+wq.y*.19).g*.5+texture2D(uN,wq.zy*.61+wq.x*.37).b*.5):(texture2D(uN,wq.xy*.11+wq.z*.07).b*.4+texture2D(uN,wq.zy*.47+wq.x*.31).g*.6);diffuseColor.rgb*=mix(1.,vK>.87&&vK<.95?.35+1.3*n:.80+.4*n,a);}}`;
export const propFS=[['#include <color_fragment>',`#include <color_fragment>\nif(vK>.29&&vK<.33&&mod(floor(gl_FragCoord.x)+2.*floor(gl_FragCoord.y),4.)>.5)discard;\n${GRAIN}`],['#include <emissivemap_fragment>',`if(vK>.47&&vK<.53){totalEmissiveRadiance+=vec3(1.,.62,.24)*uNight*1.5;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.3,.2,.1),uNight*.5);}if(vK>.42&&vK<.47)totalEmissiveRadiance+=diffuseColor.rgb*3.;`],
 ['#include <opaque_fragment>',`if(vK<.28||(vK>.47&&vK<.53)){vec3 wv=normalize(vFV*mat3(viewMatrix));vec3 nw=normalize(normal*mat3(viewMatrix));vec3 r=reflect(wv,nw);float f=.12+.7*pow(1.-abs(dot(nw,wv)),3.);r.y=abs(r.y);outgoingLight=mix(outgoingLight,skyG(r),f*(1.-uNight*.8));}\n#include <opaque_fragment>`]];
export function geo(name){if(GC[name])return GC[name];const[o,n]=MI[name];const g=new T.BufferGeometry();const f=new T.InterleavedBuffer(new Float32Array(MB,o,n*7),7),b=new T.InterleavedBuffer(new Int8Array(MB,o,n*28),28),u=new T.InterleavedBuffer(new Uint8Array(MB,o,n*28),28);
 g.setAttribute('position',new T.InterleavedBufferAttribute(f,3,0));g.setAttribute('normal',new T.InterleavedBufferAttribute(b,3,12,true));const c=new Float32Array(n*3),cc=new T.Color();for(let i=0;i<n;i++){cc.setRGB(u.array[i*28+16]/255,u.array[i*28+17]/255,u.array[i*28+18]/255,T.SRGBColorSpace);c[i*3]=cc.r;c[i*3+1]=cc.g;c[i*3+2]=cc.b}g.setAttribute('color',new T.BufferAttribute(c,3));g.setAttribute('aK',new T.InterleavedBufferAttribute(f,1,5));g.computeBoundingSphere();return GC[name]=g}
export const propMat=patch(new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}),{key:'prop',vh:'attribute float aK;varying float vK;',fh:'varying float vK;',vs:propVS,fs:propFS});
let HVS,WVS,TVS;const lifeVS=(expr)=>[...propVS.map(([a,b])=>[a,b+expr])];
export const houseMat=patch(new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}),{key:'house',vh:'attribute float aK;attribute vec2 aL;varying float vK;',fh:'varying float vK;',vs:HVS=lifeVS(`float gr=smoothstep(aL.x,aL.x+6.,uYear)*(1.-smoothstep(aL.y-5.,aL.y,uYear));transformed*=vec3(mix(.6,1.,gr),gr,mix(.6,1.,gr));if(gr<.01)transformed*=0.;`),fs:[['#include <color_fragment>',propFS[0][1]+`{float q=dot(diffuseColor.rgb,vec3(.35,.5,.15));diffuseColor.rgb=mix(vec3(q),diffuseColor.rgb,.70);}`],...propFS.slice(1)]});
const wildMat=patch(new T.MeshLambertMaterial({vertexColors:true}),{key:'wild',vh:'attribute float aK;varying float vK;',fh:'varying float vK;',vs:WVS=lifeVS(`float gr=smoothstep(-14500.+fract(ip.x*.37)*4000.,-13200.+fract(ip.x*.37)*4000.,uYear)*(1.-smoothstep(-1.2,.5,uSea-ip.y));transformed*=gr;`),fs:propFS});
const treeMat=patch(new T.MeshLambertMaterial({vertexColors:true}),{key:'tree',vh:'attribute float aK;varying float vK;',fh:'varying float vK;',vs:TVS=lifeVS(`transformed*=clamp(uTree*1.6-fract(ip.x*.37+ip.z*.11)*.6,0.,1.);`),fs:propFS});
const depthOf=(vh,vs,key)=>patch(new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide}),{key:'d'+key,vh,vs});const K_='attribute float aK;varying float vK;';
export const houseD=depthOf('attribute float aK;attribute vec2 aL;varying float vK;',HVS,'house');const wildD=depthOf(K_,WVS,'wild'),treeD=depthOf(K_,TVS,'tree');
const M4=new T.Matrix4(),Q=new T.Quaternion(),E=new T.Euler(),V=new T.Vector3(),S=new T.Vector3(),CC=new T.Color();
export class Inst{constructor(name,n,{mat=propMat,parent=scene,shadow=true}={}){this.m=new T.InstancedMesh(geo(name),mat,n);this.m.frustumCulled=false;this.m.castShadow=shadow;this.m.receiveShadow=true;this.n=n;parent.add(this.m);for(let i=0;i<n;i++)this.hide(i)}
 set(i,x,y,z,ry=0,s=1,rx=0,rz=0){E.set(rx,ry,rz,'YXZ');Q.setFromEuler(E);Array.isArray(s)?S.set(...s):S.setScalar(s);M4.compose(V.set(x,y,z),Q,S);this.m.setMatrixAt(i,M4);this.m.instanceMatrix.needsUpdate=true;return this}
 hide(i){M4.makeScale(0,0,0);M4.setPosition(0,-999,0);this.m.setMatrixAt(i,M4);this.m.instanceMatrix.needsUpdate=true}
 tint(i,r,g,b){this.m.setColorAt(i,CC.setRGB(r,g,b));return this}}
export function single(name,parent=scene){const m=new T.Mesh(geo(name),propMat);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;parent.add(m);return m}
// ---------------- real buildings (Overture / OpenStreetMap footprints)
export const bld=new T.Group();async function mkBld(){const[j,b]=await Promise.all([fetch(D+'bld.json').then(r=>r.json()),fetch(D+'bld.bin').then(r=>r.arrayBuffer())]);const n=j.nv;let o=0;const g0={position:new T.BufferAttribute(new Float32Array(b,o,n*3),3)};o+=n*12;g0.normal=new T.BufferAttribute(new Int8Array(b,o,n*4),4,true);o+=n*4;g0.aC=new T.BufferAttribute(new Uint8Array(b,o,n*4),4,true);o+=n*4;g0.aU=new T.BufferAttribute(new Float32Array(b,o,n*2),2);o+=n*8;g0.aL=new T.BufferAttribute(new Float32Array(b,o,n*2),2);o+=n*8;const ix=new Uint32Array(b,o,j.nt*3);const BVH='attribute vec4 aC;attribute vec2 aU,aL;varying vec4 vC;varying vec2 vU;varying float vS;';let BVS;
 const mat=patch(new T.MeshLambertMaterial({side:T.DoubleSide}),{key:'bld',vh:BVH,vs:BVS=[['#include <begin_vertex>',`float gr=smoothstep(aL.y,aL.y+4.,uYear);gr=gr<1.?gr*(1.+.25*sin(gr*3.14159)):1.;vec3 transformed=vec3(position.x,aL.x+(position.y-aL.x)*gr,position.z);if(gr<.004)transformed.y=-60.;vC=aC;vU=aU;vS=fract(aL.y*7.13);`]],
 fh:'varying vec4 vC;varying vec2 vU;varying float vS;',fs:[['#include <color_fragment>',`vec3 bc=pow(vC.rgb,vec3(2.2));float dist=length(vFV);float isW=step(vC.a,.6);float wn=0.;vec2 cell=vec2(0.);if(isW>.5&&vU.y>=0.){vec2 g=vU/vec2(2.9,3.7);cell=floor(g);vec2 f=fract(g);wn=step(.29,f.x)*step(f.x,.71)*step(.32,f.y)*step(f.y,.74);wn*=exp(-dist/2600.);bc*=mix(.72,1.,smoothstep(0.,1.6,vU.y));}else if(isW<.5){float q=dot(bc,vec3(.35,.5,.15));bc=mix(vec3(q),bc,.62)*1.4+.012;bc*=.88+.24*texture2D(uN,vU*.9).b;}if(isW>.5)bc=min(bc*1.18+.02,vec3(.95));
 float rn=fract(sin(dot(cell,vec2(12.98,78.23))+vS*91.7)*4375.5);diffuseColor.rgb=mix(bc,vec3(.10,.14,.18),wn*mix(.8,.45,smoothstep(150.,900.,dist)));`],['#include <emissivemap_fragment>',`totalEmissiveRadiance+=vec3(1.,.66,.3)*(wn*step(.45,rn)*1.7+isW*.05*exp(-dist/9000.)+isW*step(.5,rn)*.18*smoothstep(1200.,4000.,dist))*uNight;`],['#include <opaque_fragment>',`if(wn>.1){vec3 wv=normalize(vFV*mat3(viewMatrix));vec3 nw=normalize(normal*mat3(viewMatrix));vec3 r=reflect(wv,nw);r.y=abs(r.y);outgoingLight=mix(outgoingLight,skyG(r),wn*.35*(1.-uNight*.7));}\n#include <opaque_fragment>`]]});
 const bD=depthOf(BVH,BVS,'bld');for(const[a,z]of j.ranges){if(z<=a)continue;const g=new T.BufferGeometry();const sub=ix.subarray(a*3,z*3);let lo=1e9,hi=0;for(const i of sub){if(i<lo)lo=i;if(i>hi)hi=i}for(const k in g0){const at=g0[k],s=at.itemSize;g.setAttribute(k,new T.BufferAttribute(at.array.subarray(lo*s,(hi+1)*s),s,at.normalized))}g.setIndex(new T.BufferAttribute(sub.map(i=>i-lo),1));g.computeBoundingSphere();const m=new T.Mesh(g,mat);m.customDepthMaterial=bD;m.castShadow=m.receiveShadow=true;bld.add(m)}scene.add(bld)}
// ---------------- trees
const chunks=[];async function mkTrees(){const f=new Float32Array(await fetch(D+'trees.f32').then(r=>r.arrayBuffer()));const n=f.length/8,B={};for(let i=0;i<n;i++){const o=i*8,x=f[o],z=f[o+2];if(((x+371)/38)**2+((z-1404)/29)**2<1&&(f[o+6]>-3000||f[o+6]<-50000))continue;const cat=f[o+6]<-50000?0:f[o+6]<0?1:f[o+6]>1000&&f[o+7]<3000?2:f[o+6]<1920?3:4;(B[`${cat}|${f[o+4]}|${Math.floor(x/700)}|${Math.floor(z/700)}`]??=[]).push(o)}
 for(const k in B){const[cat,p]=k.split('|').map(Number),L=B[k];let cx=0,cz=0,cy=0;const im=new T.InstancedBufferAttribute(new Float32Array(L.length*16),16),ic=new T.InstancedBufferAttribute(new Float32Array(L.length*3),3);L.forEach((o,i)=>{const s=f[o+3],r=f[o+5];E.set(0,r*6.28,0);Q.setFromEuler(E);M4.compose(V.set(f[o],f[o+1]-.2,f[o+2]),Q,S.set(s,s*(.85+r*.35),s));M4.toArray(im.array,i*16);const v=.72+((r*97)%1)*.55;ic.array.set([v*(.92+((r*31)%1)*.2),v,v*(.8+((r*53)%1)*.25)],i*3);cx+=f[o];cz+=f[o+2];cy+=f[o+1]});cx/=L.length;cz/=L.length;cy/=L.length;
  const mk=g=>{const m=new T.InstancedMesh(geo(g),cat==1?wildMat:treeMat,L.length);m.customDepthMaterial=cat==1?wildD:treeD;m.instanceMatrix=im;m.instanceColor=ic;m.castShadow=m.receiveShadow=true;m.frustumCulled=true;m.boundingSphere=new T.Sphere(new T.Vector3(cx,cy,cz),560);scene.add(m);return m};chunks.push({cat,x:cx,z:cz,y:cy,bush:p==2,hi:mk(['oak','pine','bush'][p]),lo:mk(['oak_lo','pine_lo','bush'][p])})}}
export function updateTrees(cfg){const c=camera.position,y=U.uYear.value;for(const k of chunks){const on=k.cat==0?U.uTree.value>.01:k.cat==1?(U.uT.value>15.4&&y>-16000&&y<-400):k.cat==2?(y>1100&&y<1850):k.cat==3?y>1895&&cfg.modern:y>1938;const d=Math.hypot(c.x-k.x,c.z-k.z,c.y-k.y);const near=d<(cfg.treeNear??700);k.hi.visible=on&&near;k.lo.visible=on&&!near&&d<(k.bush?1500:cfg.treeFar??7000);const sh=d<cfg.shR*1.6+500;k.hi.castShadow=sh;k.lo.castShadow=sh}}
// ---------------- billboards: smoke, fire, spray, mist, glows
export class Puffs{constructor(n,{add=false}={}){this.n=n;const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);this.p=new T.InstancedBufferAttribute(new Float32Array(n*4),4);this.c=new T.InstancedBufferAttribute(new Float32Array(n*4),4);g.setAttribute('aP',this.p);g.setAttribute('aC',this.c);
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:add?T.AdditiveBlending:T.NormalBlending,uniforms:U,vertexShader:COMMON+'attribute vec4 aP,aC;varying vec4 vC;varying vec2 vQ;varying float vR;varying vec3 vFV;void main(){vC=aC;float a=aP.x*3.1+aP.z*1.7+float(gl_InstanceID)*2.4;vR=fract(sin(float(gl_InstanceID)*12.9)*437.5);mat2 r=mat2(cos(a),sin(a),-sin(a),cos(a));vQ=position.xy;vec4 mv=viewMatrix*vec4(aP.xyz,1.);mv.xy+=r*position.xy*aP.w;vFV=mv.xyz;gl_Position=projectionMatrix*mv;if(aC.a<=.001)gl_Position=vec4(0.,0.,9.,1.);}',
 fragmentShader:COMMON+SKYF+`varying vec4 vC;varying vec2 vQ;varying float vR;varying vec3 vFV;void main(){float d=length(vQ);float n=texture2D(uN,vQ*.16+vR*7.).r*.65+texture2D(uN,vQ*.4+vR*3.).g*.35;float a=smoothstep(1.,.15,d+(n-.5)*.9)*vC.a;if(a<.004)discard;vec3 c=vC.rgb*(.8+.4*n);vec3 wv=vFV*mat3(viewMatrix);float L=length(wv);float f=1.-exp(-pow(L*uFogD,1.35));${add?'a*=1.-f;':'c=mix(c,fogC(wv/L),f);'}gl_FragColor=vec4(c,a);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`});this.mesh=new T.Mesh(g,m);this.mesh.frustumCulled=false;this.mesh.renderOrder=5;scene.add(this.mesh);this.i=0}
 begin(){this.i=0} put(x,y,z,s,r,g,b,a){if(this.i>=this.n)return;const o=this.i++*4;this.p.array.set([x,y,z,s],o);this.c.array.set([r,g,b,a],o)}
 end(){for(let k=this.i;k<this.n;k++)this.c.array[k*4+3]=0;this.p.needsUpdate=this.c.needsUpdate=true;this.mesh.geometry.instanceCount=Math.max(1,this.i);this.mesh.visible=this.i>0}}
// ---------------- reflections for low cameras
const rt=new T.WebGLRenderTarget(W/2,H/2,{type:T.HalfFloatType});const mcam=new T.PerspectiveCamera();
export function reflect(){U.uRefl.value>0&&(()=>{const y=U.uSea.value,r=U.uRefl.value;mcam.copy(camera);mcam.position.y=2*y-camera.position.y;const d=new T.Vector3();camera.getWorldDirection(d);const up=new T.Vector3(0,1,0).applyQuaternion(camera.quaternion);d.y*=-1;up.y*=-1;mcam.up.copy(up).negate();mcam.lookAt(mcam.position.clone().add(d));
 // mirrored camera renders upside-correct: flip x in projection
 mcam.updateMatrixWorld();mcam.projectionMatrix.copy(camera.projectionMatrix);const v0=mcam.matrixWorld.clone();const Rm=new T.Matrix4().set(1,0,0,0,0,-1,0,2*y,0,0,1,0,0,0,0,1);const vm=camera.matrixWorldInverse.clone().multiply(Rm);mcam.matrixWorldInverse.copy(vm);mcam.matrixWorld.copy(vm).invert();mcam.matrixAutoUpdate=false;mcam.matrixWorldAutoUpdate=false;
 water.visible=false;U.uClip.value=y-.05;U.uRefl.value=0;const tm=renderer.toneMapping;renderer.toneMapping=T.NoToneMapping;const sa=renderer.shadowMap.autoUpdate;renderer.setRenderTarget(rt);const gl=renderer.getContext();flip(true);renderer.clear();renderer.render(scene,mcam);flip(false);renderer.setRenderTarget(null);renderer.toneMapping=tm;water.visible=true;U.uClip.value=-1e6;U.uRefl.value=r;U.uRef.value=rt.texture})()}
const allM=[];function flip(b){scene.traverse(o=>{if(o.isMesh&&o.material.side===T.FrontSide&&b){o.material.side=T.BackSide;o.material._f=1;}else if(!b&&o.isMesh&&o.material._f){o.material.side=T.FrontSide;o.material._f=0}})}
export async function init(){
 const[m,a,k,n,sa,sm,tw,il]=await Promise.all([loadT('modern2.jpg'),loadT('ancient3.jpg'),loadT('mask.png',false),loadT('noise.png',false,true),loadT('i_sb_a3.jpg'),loadT('i_sb_m.jpg'),loadT('i_town3.jpg'),loadT('i_isl.jpg')]);U.uWv.value=await loadT('waves.png',false,true);U.uM.value=m;U.uA.value=a;U.uK.value=k;U.uN.value=n;U.uSBa.value=sa;U.uSBm.value=sm;U.uTown.value=tw;U.uI.value=il;
 HD=new Uint16Array(await fetch(D+'height2.f16').then(r=>r.arrayBuffer()));const h=new T.DataTexture(HD,HN,HN,T.RGFormat,T.HalfFloatType);h.magFilter=h.minFilter=T.LinearFilter;h.needsUpdate=true;U.uH.value=h;
 MB=await fetch(D+'models.bin').then(r=>r.arrayBuffer());MI=await fetch(D+'models.json').then(r=>r.json());
 LODS=[128,64,32,16,8].map(gridGeo);const tm=terrainMat(),ts=512;for(let j=0;j<32;j++)for(let i=0;i<32;i++){const g=new T.Mesh(LODS[2],tm);g.position.set(X0+(i+.5)*ts,0,Z0+(j+.5)*ts);g.scale.set(ts,1,ts);g.userData.s=ts;g.receiveShadow=true;terrain.add(g);tiles.push(g)}scene.add(terrain);
 scene.add(mkWater(),mkSky());await Promise.all([mkBld(),mkTrees()])}
