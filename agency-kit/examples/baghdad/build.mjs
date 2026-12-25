// Baghdad reel, all in code. Run from this folder:
// 1) OUT=fr SPP=48 blender -b --factory-startup -P city.py -- all 100      -> 240 frames + track.json
// 2) ffmpeg joins fr/*.jpg into reel/assets/city.mp4 and a reversed city_back.mp4 (eq=contrast=1.13:saturation=1.34:gamma=0.98)
// 3) python mix.py -> raw.wav, then level to -14.5 LUFS into reel/assets/mix.wav
// 4) node build.mjs, then hyperframes check and render inside reel/
// Take the techniques, not the look: every brand gets its own.
import fs from 'fs'; 
const K='C:/Users/seefo/agency-kit/node_modules/',S='./';
const J=p=>JSON.parse(fs.readFileSync(p,'utf8')); const W=1080,H=1920,BX=600,BY=1000;
// map projection and shape decoding written by hand: no library needed
const Kx=56,mer=l=>Math.log(Math.tan(Math.PI/4+l*Math.PI/360))*180/Math.PI; const pr=([o,l])=>[BX+(o-44.4)*Kx,BY-(mer(l)-mer(33.32))*Kx];
const topo=J(K+'world-atlas/land-50m.json'),{scale:ts,translate:tt}=topo.transform;
const arcs=topo.arcs.map(A=>{let x=0,y=0;return A.map(([dx,dy])=>{x+=dx;y+=dy;return [x*ts[0]+tt[0],y*ts[1]+tt[1]]})});
const ring=r=>r.flatMap((i,k)=>{const A=i<0?[...arcs[~i]].reverse():arcs[i];return k?A.slice(1):A});
const near=L=>L.some(([o,l])=>o>31&&o<58&&l>12&&l<53);
const line=(L,z)=>{let o='',q=null;for(const p of L){const v=pr([p[0],Math.max(-60,Math.min(80,p[1]))]).map(n=>Math.round(n*10)/10);if(q&&Math.abs(v[0]-q[0])<.6&&Math.abs(v[1]-q[1])<.6)continue;o+=(q?'L':'M')+v;q=v}return o+(z?'Z':'')};
const polys=topo.objects.land.geometries.flatMap(g=>g.type==='Polygon'?[g.arcs]:g.arcs);
const land=polys.map(p=>p.map(ring)).filter(p=>near(p[0])||p[0].length>4000).map(p=>p.filter((r,i)=>i===0||near(r)).map(r=>line(r,1)).join('')).join('');
const path=f=>f===land?land:(f.geometry.type==='LineString'?[f.geometry.coordinates]:f.geometry.coordinates).map(L=>line(L)).join('');
const riv=J(S+'rivers.json').features; const inview=riv.filter(f=>['Tigris','Euphrates','Dicle','Firat','Al Furat','Shatt al Arab'].includes(f.properties.name)); const rv=inview.map(f=>path(f)).filter(Boolean);
const P=(lon,lat)=>pr([lon,lat]).map(v=>+v.toFixed(1));
const C={kufa:P(44.40,32.03),basra:P(47.81,30.45),sham:P(36.30,33.51)}, kh=[985,790];
const curve=(a,b,k)=>{const mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,dx=b[0]-a[0],dy=b[1]-a[1];return `M${a} Q${(mx-dy*k).toFixed(1)},${(my+dx*k).toFixed(1)} ${b}`}; const B=[BX,BY];
const roads=[['kufa',C.kufa,0,12.35],['basra',C.basra,-.12,12.8],['sham',C.sham,.12,13.3],['kh',kh,-.14,13.8]];
const tr=J('track.json');
const T0=3.4; // city clip start
const gates=[['nw','باب الشام',7.3,-1],['ne','باب خراسان',7.65,1],['se','باب البصرة',8.0,1],['sw','باب الكوفة',8.35,-1]];
const ar=s=>s.replace(/[0-9]/g,d=>'٠١٢٣٤٥٦٧٨٩'[d]);
const ground='data:image/jpeg;base64,'+fs.readFileSync('reel/assets/img/ground.jpg').toString('base64'); fs.writeFileSync('reel/assets/ground.js','window.GROUND="'+ground+'";');
const words=(s,c='w')=>s.split(' ').map(w=>`<span class="${c}">${w}</span>`).join(' ');
const html=`<!doctype html><html lang="ar" dir="rtl"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/><script src="assets/gsap.min.js"></script><script src="assets/ground.js"></script><style>
@font-face{font-family:"Rakkas";src:url("assets/fonts/Rakkas-Regular.ttf")}
@font-face{font-family:"PlexAr";src:url("assets/fonts/IBMPlexSansArabic-Medium.ttf");font-weight:500}
@font-face{font-family:"PlexAr";src:url("assets/fonts/IBMPlexSansArabic-Bold.ttf");font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;overflow:hidden;background:#c4a98e}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#c4a98e;direction:rtl;text-align:center}
.clip,.fill{position:absolute;inset:0}canvas,video,svg{position:absolute;inset:0;width:1080px;height:1920px}
.t{position:absolute;left:110px;width:860px}.w{display:inline-block}
.big{font-family:"Rakkas";font-size:132px;line-height:1.14;color:#3a1c0c}.sub{font-family:"PlexAr";font-weight:700;font-size:50px;line-height:1.4;color:#4a2814}
.onfire .big{color:#ffe9c4}.onfire .sub{color:#ffe3b8}.src{font-family:"PlexAr";font-weight:500;font-size:40px;color:#ffdcae}
.gate{position:absolute;left:0;top:0;width:0;height:0}.gate .stem{position:absolute;width:5px;height:92px;left:-2.5px;top:-96px;background:#3a1c0c;transform-origin:50% 100%}.gate .dot{position:absolute;width:20px;height:20px;left:-10px;top:-10px;border-radius:50%;background:#fff3dc;border:5px solid #3a1c0c}
.gate .tag{position:absolute;left:0;top:-172px;height:80px;line-height:76px;padding:0 28px;border-radius:14px;background:#3a1c0c;color:#ffeccb;font-family:"PlexAr";font-weight:700;font-size:42px;white-space:nowrap}
#map{background:#7fa9a3}.lbl{paint-order:stroke;stroke:#e6cfa2;stroke-width:9px;stroke-linejoin:round;font-family:"PlexAr";font-weight:700;fill:#3a1c0c;font-size:56px}.rl{font-family:"PlexAr";font-weight:500;fill:#1d5a5c;font-size:30px}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="22" data-width="1080" data-height="1920">
<div id="fire" class="clip" data-start="0" data-duration="4.1" data-track-index="0" style="z-index:1"><canvas id="gl" width="1080" height="1920"></canvas></div>
<div id="cityw" class="fill" style="z-index:3"><div id="cityin" class="fill"><video id="v1" class="clip" src="assets/city.mp4" data-start="3.4" data-duration="8" data-track-index="2" muted playsinline></video></div></div>
<div id="mapw" class="clip" data-start="10.7" data-duration="5.7" data-track-index="3" style="z-index:2"><div id="map" class="fill"><svg id="mapsvg" viewBox="0 0 1080 1920"><defs><filter id="pap" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".012 .016" numOctaves="4" seed="7"/><feColorMatrix values="0 0 0 0 .32  0 0 0 0 .18  0 0 0 0 .08  .55 0 0 0 -.18"/></filter><clipPath id="lc"><path d="${path(land)}"/></clipPath><marker id="ah" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#b2481b"/></marker></defs>
<g id="mapg"><path d="${path(land)}" fill="none" stroke="#e9f0e4" stroke-opacity=".35" stroke-width="26"/><path d="${path(land)}" fill="none" stroke="#e9f0e4" stroke-opacity=".35" stroke-width="13"/><path d="${path(land)}" fill="#e6cfa2" stroke="#8a6238" stroke-width="3"/><g clip-path="url(#lc)"><rect width="1080" height="1920" filter="url(#pap)" opacity=".55"/></g>
${rv.map((d,i)=>`<path class="riv" pathLength="1" d="${d}" fill="none" stroke="#2b7a7a" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>`).join('')}
${roads.map(([n,b,k])=>`<path id="r_${n}" class="road" d="${curve(B,b,k)}" fill="none" stroke="#b2481b" stroke-width="9" stroke-linecap="round" pathLength="1" stroke-dasharray="1.02" stroke-dashoffset="1.02"/>`).join('')}
${roads.map(([n,b])=>n==='kh'?`<path id="p_kh" d="M0 -26L34 0L0 26z" fill="#b2481b" transform="translate(${b[0]-8} ${b[1]+4}) rotate(-14)"/>`:`<circle id="p_${n}" cx="${b[0]}" cy="${b[1]}" r="15" fill="#fff3dc" stroke="#b2481b" stroke-width="8"/>`).join('')}
<g id="hub"><circle cx="${BX}" cy="${BY}" r="34" fill="#e6cfa2" stroke="#1f6f6c" stroke-width="9"/><circle cx="${BX}" cy="${BY}" r="21" fill="none" stroke="#a5481c" stroke-width="8"/><circle cx="${BX}" cy="${BY}" r="7" fill="#1d7a5f"/></g>
<text id="l_hub" class="lbl" x="${BX-60}" y="${BY-84}" text-anchor="middle" direction="rtl" style="font-size:70px">بغداد</text>
<text id="l_kufa" class="lbl" x="${C.kufa[0]-40}" y="${C.kufa[1]+44}" text-anchor="middle" direction="rtl" dx="-70">الكوفة</text>
<text id="l_basra" class="lbl" x="${C.basra[0]+34}" y="${C.basra[1]-20}" text-anchor="middle" direction="rtl" dx="80">البصرة</text>
<text id="l_sham" class="lbl" x="${C.sham[0]+55}" y="${C.sham[1]-46}" text-anchor="middle" direction="rtl">دمشق</text>
<text id="l_kh" class="lbl" x="${kh[0]-120}" y="${kh[1]-58}" text-anchor="middle" direction="rtl">إلى خراسان</text></g></svg></div></div>
<div id="backw" class="fill" style="z-index:4"><video id="v2" class="clip" src="assets/city_back.mp4" data-start="16" data-duration="3" data-track-index="5" muted playsinline></video></div>
<div id="fire2" class="clip" data-start="18.7" data-duration="3.3" data-track-index="6" style="z-index:5"><canvas id="gl2" width="1080" height="1920"></canvas></div>
<div id="tx1" class="clip onfire" data-start="0" data-duration="3.5" data-track-index="7" style="z-index:9"><div class="t" id="h1" style="top:268px"><div class="big" style="font-size:122px">مدينة رُسمت بالنار</div></div><div class="t sub" id="h1s" style="top:838px;font-size:66px;line-height:1.55;left:270px;width:540px">قبل أن يُبنى<br/>فيها جدار</div><div class="t src" id="h1c" style="top:1112px">كما تروي كتب التاريخ</div></div>
<div id="tx2" class="clip" data-start="4.7" data-duration="2.5" data-track-index="7" style="z-index:9"><div class="t" style="top:290px"><div class="big" id="c1">${words('بغداد المدوّرة')}</div><div class="sub" id="c1s" style="margin-top:0">بدأ بناؤها سنة ${ar('762')} للميلاد</div></div></div>
<div id="tx3" class="clip" data-start="7.2" data-duration="3.6" data-track-index="7" style="z-index:9"><div class="t" style="top:290px"><div class="big" id="c2">${words('أربعة أبواب')}</div></div>
${gates.map(([k,n,t,s])=>`<div class="gate" id="g_${k}"><div class="stem"></div><div class="dot"></div><div class="tag">${n}</div></div>`).join('')}</div>
<div id="tx4" class="clip" data-start="11.6" data-duration="4.4" data-track-index="7" style="z-index:9"><div class="t" style="top:290px"><div class="big" id="m1" style="font-size:136px;text-shadow:0 0 30px #e6cfa2,0 0 30px #e6cfa2,0 0 14px #e6cfa2">${words('كل باب باسم طريق')}</div></div></div>
<div id="tx5" class="clip" data-start="16.3" data-duration="3.1" data-track-index="7" style="z-index:9"><div class="t" style="top:290px"><div class="big" id="e1" style="font-size:140px">${words('ولم يبقَ منها أثر')}</div></div></div>
<div id="tx6" class="clip" data-start="19.4" data-duration="2.6" data-track-index="7" style="z-index:9"><div class="t" style="top:290px"><div class="big" id="q1" style="font-size:128px">${words('أي مدينة نُعيد بناءها بعدها؟')}</div></div></div>
<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="22" data-track-index="9" data-volume="1"></audio>
</div><script>
const TR=${JSON.stringify(tr.map(o=>({ne:o.ne,se:o.se,sw:o.sw,nw:o.nw})))};
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
const VS="attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}";
const FS=\`precision highp float;uniform sampler2D G;uniform float T,amb,lit,pw,rdy;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.5;}return s;}
void main(){vec2 q=vec2(gl_FragCoord.x,1920.-gl_FragCoord.y);vec3 g=texture2D(G,q/vec2(1080.,1920.)).rgb;g=pow(g,vec3(2.2));if(rdy<.5)g=vec3(.55,.40,.27);
vec2 c=q-vec2(540.,960.);float r=length(c),R=465.;float a=atan(c.x,c.y);float fr=abs(a)/3.14159; // 0 at bottom, 1 at top
float on=smoothstep(lit+.012,lit-.03,fr)*step(.0005,lit);float head=exp(-pow((fr-lit)*26.,2.))*step(.001,lit)*step(lit,1.04);
vec2 u=vec2(cos(a),sin(a))*7.;float lick=fb(u*1.7+vec2(T*.9,-T*1.3));float lick2=fb(vec2(a*16.+sin(T)*.4,r*.016-T*2.6)+lick*2.);
float d=r-R;float wd=mix(16.,95.,lick2)*(d>0.?1.25:.55)*(1.+.5*head);
float fl=exp(-pow(abs(d)/wd,1.5)*2.1)*smoothstep(.18,.62,lick2+.32*exp(-abs(d)/22.));fl*=(on+head*.6)*pw;
float core=exp(-abs(d)/9.)*(.65+.5*lick)*(on+head)*pw;float al=min(lit,1.)*3.14159;float dl=abs(a)<=al?abs(d):length(vec2(abs(c.x),c.y)-R*vec2(sin(al),cos(al)));float glow=(exp(-dl/95.)*.62+exp(-dl/300.)*.26)*smoothstep(0.,.03,lit)*pw*(.86+.2*n(vec2(T*7.,3.)));
float ash=exp(-pow(d/13.,2.))*smoothstep(.0,.1,lit)*step(fr,lit+.01);
vec3 day=g;vec3 night=g*vec3(.036,.043,.088);vec3 col=mix(night,day,amb);col*=1.-.72*ash*(.7+.5*fb(q*.05));
col+=g*vec3(1.9,.74,.20)*glow*(1.-.75*amb);
vec3 f=vec3(2.6,.62,.07)*fl+vec3(2.6,1.7,.55)*fl*fl*1.1+vec3(3.,2.2,1.1)*core;col+=f;
float sp=0.;for(int k=0;k<3;k++){float fk=float(k);vec2 cell=vec2(floor(a*(13.+fk*5.)),fk);float s=h(cell+3.1);float life=fract(T*(.55+.4*s)+s*9.);float rr=R+(life*(150.+170.*s))*(s>.32?1.:-.7);float aa=(cell.x+.5+.35*sin(T*3.+s*20.))/(13.+fk*5.);vec2 pp=vec2(sin(aa),cos(aa))*rr;sp+=smoothstep(5.5*(1.-life)+1.5,0.,length(c-pp))*(1.-life)*step(abs(aa)/3.14159,lit);}
col+=vec3(3.,1.35,.35)*sp*pw;
col=col/(1.+max(col-0.62,0.)*.62);col=pow(clamp(col,0.,1.),vec3(1./2.2));gl_FragColor=vec4(col+(h(q+T)-.5)*.012,1.);}\`;
function mk(id){const cv=document.getElementById(id),g=cv.getContext('webgl',{preserveDrawingBuffer:true,antialias:false});const sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))console.error(g.getShaderInfoLog(o));return o};const p=g.createProgram();g.attachShader(p,sh(g.VERTEX_SHADER,VS));g.attachShader(p,sh(g.FRAGMENT_SHADER,FS));g.linkProgram(p);g.useProgram(p);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);const l=g.getAttribLocation(p,'p');g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);const U=k=>g.getUniformLocation(p,k),u={T:U('T'),amb:U('amb'),lit:U('lit'),pw:U('pw'),rdy:U('rdy')};let rdy=0;const o={draw(T,amb,lit,pw){o.a=[T,amb,lit,pw];g.uniform1f(u.T,T);g.uniform1f(u.amb,amb);g.uniform1f(u.lit,lit);g.uniform1f(u.pw,pw);g.uniform1f(u.rdy,rdy);g.drawArrays(g.TRIANGLES,0,3);g.finish()}};
const im=new Image();im.onload=()=>{const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.texImage2D(g.TEXTURE_2D,0,g.RGB,g.RGB,g.UNSIGNED_BYTE,im);for(const [a,b] of [[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,a,b);rdy=1;if(o.a)o.draw(...o.a)};im.src=window.GROUND;return o}
const F1=mk('gl'),F2=mk('gl2');
function paint(t){if(t<4.2)F1.draw(t+30,.0+ss(2.5,3.5,t),.16+.9*ss(0,1.75,t+.12),1-ss(2.7,3.5,t));
 if(t>18.6)F2.draw(t+8,1-ss(19.3,20.5,t),.16*ss(20.7,22,t)+.0,ss(20.7,21.1,t));
 if(t>10.5&&t<16.6){const c=x=>Math.min(1,Math.max(0,x)),z=1.55-.55*(1-Math.pow(1-c((t-10.75)/2.4),3))+.05*c((t-13.6)/2.6),u=c((t-11.2)/.45),hz=1+.55*(1-u)*Math.cos(u*4.5);document.getElementById('mapg').setAttribute('transform','translate(${BX} ${BY}) scale('+z.toFixed(4)+') translate(-${BX} -${BY})');document.getElementById('hub').setAttribute('transform','translate(${BX} ${BY}) scale('+hz.toFixed(4)+') translate(-${BX} -${BY})')}
 if(t>7&&t<11){const f=Math.max(0,Math.min(239,(t-${T0})*30)),i=Math.floor(f),j=Math.min(239,i+1),m=f-i;for(const k of ['ne','se','sw','nw']){const a=TR[i][k],b=TR[j][k],e=document.getElementById('g_'+k);e.style.transform='translate('+(a[0]+(b[0]-a[0])*m).toFixed(1)+'px,'+(a[1]+(b[1]-a[1])*m).toFixed(1)+'px)'}}}
const tl=gsap.timeline({paused:true});const px={t:0};tl.to(px,{t:22,duration:22,ease:'none',onUpdate:()=>paint(px.t)},0);window.addEventListener('hf-seek',e=>{if(e.detail&&typeof e.detail.time==='number')paint(e.detail.time)});paint(0);
${gates.map(([k])=>`gsap.set('#g_${k} .tag',{xPercent:-50,x:${({sw:86,ne:-96,se:-64,nw:0})[k]}});`).join('')}
const up=(s,t,o={})=>tl.fromTo(s,{y:60,opacity:0},{y:0,opacity:1,duration:.5,ease:'power3.out',stagger:.09,...o},t),out=(s,t)=>tl.to(s,{opacity:0,y:-30,duration:.3,ease:'power2.in'},t);
tl.fromTo('#h1 .big',{scale:1.05},{scale:1,duration:2.4,ease:'power2.out'},0);up('#h1s',.55);up('#h1c',.95);out('#h1',2.85);out('#h1c',2.85);out('#h1s',2.85);
tl.fromTo('#cityw',{opacity:0},{opacity:1,duration:.45,ease:'none'},3.4);
up('#c1 .w',4.75);up('#c1s',5.15);out('#c1',6.8);out('#c1s',6.8);
up('#c2 .w',7.25);out('#c2',10.35);
${gates.map(([k,n,t,s])=>`tl.fromTo('#g_${k} .dot',{scale:0},{scale:1,duration:.3,ease:'back.out(2)'},${t});tl.fromTo('#g_${k} .stem',{scaleY:0},{scaleY:1,duration:.25,ease:'power2.out'},${t+.1});tl.fromTo('#g_${k} .tag',{opacity:0,y:24},{opacity:1,y:0,duration:.35,ease:'power3.out'},${t+.2});tl.to('#g_${k}',{opacity:0,duration:.25},10.35);`).join('\n')}
tl.fromTo('#cityin',{clipPath:'ellipse(1100px 1500px at 540px 1035px)'},{clipPath:'ellipse(528px 336px at 540px 1035px)',duration:.42,ease:'power2.inOut'},10.55);tl.fromTo('#cityin',{scale:1,x:0,y:0},{scale:.07,x:${BX}-540,y:${BY}-1035,duration:.6,ease:'power3.inOut',transformOrigin:'540px 1035px'},10.85);tl.to('#cityin',{opacity:0,duration:.15},11.25);
tl.fromTo('.riv',{opacity:0},{opacity:1,duration:.1},11.05);tl.fromTo('.riv',{strokeDasharray:'1.02',strokeDashoffset:1.02},{strokeDashoffset:0,duration:1.3,ease:'power1.inOut'},11.0);
tl.fromTo('#hub',{opacity:0},{opacity:1,duration:.2},11.2);tl.fromTo('#l_hub',{opacity:0},{opacity:1,duration:.3},11.5);
up('#m1 .w',11.7);out('#m1',15.55);
${roads.map(([n,b,k,t])=>`tl.to('#r_${n}',{strokeDashoffset:0,duration:.7,ease:'power2.inOut'},${t});tl.fromTo('#p_${n}',{opacity:0},{opacity:1,duration:.15},${(t+.55).toFixed(2)});tl.fromTo('#l_${n}',{opacity:0,y:18},{opacity:1,y:0,duration:.35,ease:'power3.out'},${(t+.55).toFixed(2)});`).join('\n')}
tl.fromTo('#backw',{clipPath:'circle(0px at ${BX}px ${BY}px)'},{clipPath:'circle(1250px at ${BX}px ${BY}px)',duration:.4,ease:'power2.in'},16);
up('#e1 .w',16.9);out('#e1',19.0);tl.fromTo('#fire2',{opacity:0},{opacity:1,duration:.45,ease:'none'},18.75);
up('#q1 .w',19.6,{stagger:.07});tl.to('#q1',{color:'#ffe9c4',duration:.9,ease:'none'},19.4);tl.to('#q1',{opacity:0,duration:.2},21.75);
window.__timelines=window.__timelines||{};window.__timelines.main=tl;</script></body></html>`;
fs.writeFileSync('reel/index.html',html); console.log('ok',(html.length/1e3|0)+'KB','rivers',inview.map(f=>f.properties.name).join(),JSON.stringify(C));
