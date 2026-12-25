// Miniature-painting pen: hand-inked lines, mineral pigment fills, gold leaf, patterns. Everything is drawn from code.
let INK='#1c120d', SKININK='#7a3322'; const PAPER='#ead9b3';
let c, K=1, seedN=1;
function mul(a){return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
let R=mul(7); const rnd=(a,b)=>a+(b-a)*R(), pick=a=>a[Math.floor(R()*a.length)];
const lerp=(a,b,t)=>a+(b-a)*t, clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
function h1(i,s){let x=Math.sin(i*127.1+s*311.7)*43758.5453;return x-Math.floor(x)}
function n1(x,s=0){const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return lerp(h1(i,s),h1(i+1,s),u)*2-1}
function shade(h,k){const v=parseInt(h.slice(1),16),f=x=>clamp(Math.round(k<1?x*k:x+(255-x)*(k-1)),0,255);return `rgb(${f(v>>16)},${f(v>>8&255)},${f(v&255)})`}
function cr(p,closed,seg=12){const n=p.length,o=[],g=i=>closed?p[(i%n+n)%n]:p[clamp(i,0,n-1)];
  for(let i=0;i<(closed?n:n-1);i++){const a=g(i-1),b=g(i),d=g(i+1),e=g(i+2);
    for(let k=0;k<seg;k++){const t=k/seg,t2=t*t,t3=t2*t;o.push([0,1].map(j=>.5*((2*b[j])+(-a[j]+d[j])*t+(2*a[j]-5*b[j]+4*d[j]-e[j])*t2+(-a[j]+3*b[j]-3*d[j]+e[j])*t3)))}}
  if(!closed)o.push(p[n-1]);return o}
function path(q,closed=true){c.beginPath();q.forEach((a,i)=>i?c.lineTo(a[0],a[1]):c.moveTo(a[0],a[1]));if(closed)c.closePath()}
function bbox(q){let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(const[a,b]of q){x0=Math.min(x0,a);x1=Math.max(x1,a);y0=Math.min(y0,b);y1=Math.max(y1,b)}return{x:x0-4,y:y0-4,w:x1-x0+8,h:y1-y0+8}}
function ink(p,{w=3,col=INK,fold=false,closed=false,taper=.75,smooth=true,a=1,seg=8,vis=null}={}){
  if(STYLE.map&&col!==INK&&col!==SKININK)col=STYLE.map(col);
  if(STYLE.flat&&STYLE.body&&col===INK)a*=.22;let q=smooth?cr(p,closed,seg):p.slice();if(closed)q.push(q[0]);const s=seedN++;
  let L=[0];for(let i=1;i<q.length;i++)L.push(L[i-1]+Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]));const T=L[L.length-1]||1;
  c.save();c.globalAlpha*=a;c.strokeStyle=col;c.lineCap='round';c.lineJoin='round';
  if(q.length>9&&T>0){ // one filled outline per stroke: fast and seamless
    const A=[],B=[],m=q.length;for(let i=0;i<m;i++){const t=L[i]/T,e=closed?1:clamp(Math.min(t/.22,(1-t)/.3)),W=w/K*(.74+.34*n1(L[i]*K*.028,s))*(1-taper+taper*Math.pow(e,.7))*(vis?vis[i%vis.length]:1)/2,p=q[closed?(i-1+m-1)%(m-1):Math.max(0,i-1)],z=q[closed?(i+1)%(m-1):Math.min(m-1,i+1)],dx=z[0]-p[0],dy=z[1]-p[1],d=Math.hypot(dx,dy)||1;A.push([q[i][0]-dy/d*W,q[i][1]+dx/d*W]);B.push([q[i][0]+dy/d*W,q[i][1]-dx/d*W])}
    c.fillStyle=col;path(A.concat(B.reverse()));c.fill();c.restore();return}
  for(let i=1;i<q.length;i++){const t=(L[i]+L[i-1])/2/T,e=closed?1:clamp(Math.min(t/.22,(1-t)/.3));
    c.lineWidth=w/K*(.74+.34*n1(L[i]*K*.028,s))*(1-taper+taper*Math.pow(e,.7));c.beginPath();c.moveTo(...q[i-1]);c.lineTo(...q[i]);c.stroke()}
  c.restore()}
// the same drawing can change its skin: manuscript (default) or flat modern
// flat = no ink, cut = layered paper with shadows, map = colour palette (a function hex -> hex)
const STYLE={flat:false,cut:false,body:false,map:null};
const cutShadow=(on)=>{if(!STYLE.cut)return;c.shadowColor=on?'rgba(30,14,6,.42)':'transparent';c.shadowBlur=on?9*K*(STYLE.px||1):0;c.shadowOffsetX=on?3*K*(STYLE.px||1):0;c.shadowOffsetY=on?5*K*(STYLE.px||1):0};
// ---- textures
let T_M,T_W,T_G,T_P;
function tile(n,f){const v=document.createElement('canvas');v.width=v.height=n;const x=v.getContext('2d'),d=x.createImageData(n,n);f(d.data,n);x.putImageData(d,0,0);return v}
function fbm(n,seed,oct,base){const r=mul(seed),o=new Float32Array(n*n);let amp=1,tot=0;for(let k=0,g=base;k<oct;k++,g*=2,amp*=.55){const G=new Float32Array(g*g).map(()=>r());tot+=amp;
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){const u=x/n*g,v=y/n*g,i=u|0,j=v|0,a=u-i,b=v-j,s=a*a*(3-2*a),t=b*b*(3-2*b),q=(p,z)=>G[(z%g)*g+p%g];
    o[y*n+x]+=amp*lerp(lerp(q(i,j),q(i+1,j),s),lerp(q(i,j+1),q(i+1,j+1),s),t)}}for(let i=0;i<o.length;i++)o[i]/=tot;return o}
function textures(){const n=640,A=fbm(n,3,5,6),B=fbm(n,9,5,48),C=fbm(n,21,4,24),D=fbm(n,33,6,5),r=mul(5);
  T_M=tile(n,d=>{for(let i=0;i<n*n;i++){const v=clamp(.5+(A[i]-.5)*1.5+(B[i]-.5)*.9);const g=165+v*105;d[i*4]=g;d[i*4+1]=g*.985;d[i*4+2]=g*.96;d[i*4+3]=255}});
  T_W=tile(n,d=>{for(let i=0;i<n*n;i++){const v=B[i]*.62+C[i]*.38+(A[i]-.5)*.35;d[i*4]=232;d[i*4+1]=214;d[i*4+2]=176;d[i*4+3]=v>.70?clamp((v-.70)*16)*220:0}});
  T_P=tile(n,d=>{for(let i=0;i<n*n;i++){const v=D[i],f=B[i],k=.93+.10*(v-.5)+.10*(f-.5)+(r()-.5)*.045;d[i*4]=clamp(247*k,0,255);d[i*4+1]=clamp(229*k,0,255);d[i*4+2]=clamp(190*(k-.02+.05*(v-.5)),0,255);d[i*4+3]=255}});
  T_G=tile(n,d=>{const q=96;for(let y=0;y<n;y++)for(let x=0;x<n;x++){const i=y*n+x,o=(y/q|0)%2*40,cx=((x+o)/q|0),cy=y/q|0,h=h1(cx%8+cy*17,4),ex=Math.min((x+o)%q,q-(x+o)%q),ey=Math.min(y%q,q-y%q),e=Math.min(ex,ey);
     let k=.80+.24*h+(B[i]-.5)*.55+(A[i]-.5)*.5;if(e<1.4)k*=.80;let red=B[i]*.6+C[i]*.4>.69?1:0;d[i*4]=clamp((red?176:214)*k,0,255);d[i*4+1]=clamp((red?92:160)*k,0,255);d[i*4+2]=clamp((red?48:62)*k,0,255);d[i*4+3]=255}})}
function useTile(t,b,op,a){c.save();c.globalCompositeOperation=op;c.globalAlpha=a;const p=c.createPattern(t,'repeat');const z=(b.w*K>600&&t!==T_G?1.13:.5)/K;p.setTransform(new DOMMatrix().rotate(b.w*K>600&&t!==T_G?17:0).scale(z,z).translate((seedN*97)%700,(seedN*53)%700));c.fillStyle=p;c.fillRect(b.x,b.y,b.w,b.h);c.restore()}
function paint(p,col,{smooth=true,pat=null,rim=.4,mott=.75,line=3,lcol=INK,wear=.55,gold=false,seg=12}={}){
  const q=smooth?cr(p,true,seg):p,b=bbox(q);seedN++;if(STYLE.map&&!gold)col=STYLE.map(col);if(STYLE.flat){c.fillStyle=gold?(STYLE.gold||'#e8b04a'):col;path(q);if(b.w>26)cutShadow(1);c.fill();cutShadow(0);if(STYLE.cut&&b.w>40){c.strokeStyle='rgba(255,250,236,.55)';c.lineWidth=1.7/K;c.stroke()}return}c.save();path(q);c.clip();
  if(gold){useTile(T_G,b,'source-over',1)}else{c.fillStyle=col;c.fillRect(b.x,b.y,b.w,b.h)}
  if(pat){c.save();pat(b,q);c.restore()}
  if(!gold)useTile(T_M,b,'multiply',mott);
  c.save();c.globalCompositeOperation='multiply';c.globalAlpha=rim;c.strokeStyle=gold?'#8a5a1c':shade(col,.55);c.lineWidth=15/K;path(q);c.stroke();c.restore();
  if(wear)useTile(T_W,b,'source-over',wear*(gold?.35:1));
  c.restore();if(line)ink(q,{w:line,closed:true,smooth:false,col:lcol})}
function at(x,y,s,f,fl=1,rot=0){c.save();const k=K;c.translate(x,y);if(rot)c.rotate(rot);c.scale(s*fl,s);K*=s;f();K=k;c.restore()}
// ---- patterns
const scroll=(col,g=34,w=2)=>b=>{for(let y=b.y,j=0;y<b.y+b.h+g;y+=g*.86,j++)for(let x=b.x+(j%2)*g/2,i=0;x<b.x+b.w+g;x+=g,i++){const d=(i+j)%2?1:-1,p=[],r0=g*.44;for(let k=0;k<=16;k++){const a=k/16*Math.PI*3*d+(j%2),r=r0*(1-k/19);p.push([x+Math.cos(a)*r,y+Math.sin(a)*r])}
   ink(p,{w,col,taper:.4,smooth:false});for(const k of[2,6]){const q=p[k];c.fillStyle=col;c.beginPath();c.ellipse(q[0]+d*2.5,q[1]-2.5,g*.10,g*.055,d*k,0,7);c.fill()}}};
const marble=(col,g=9,w=1.8)=>b=>{for(let x=b.x-10,i=0;x<b.x+b.w+10;x+=g,i++){const p=[];for(let y=b.y;y<=b.y+b.h+8;y+=9)p.push([x+7*n1(y*.03+i*.35,3)+3.2*n1(y*.11+i*1.1,8),y]);ink(p,{w,col,taper:.2,smooth:false})}};
const dots=(col,g=26,r=2.3)=>b=>{c.fillStyle=col;for(let y=b.y,j=0;y<b.y+b.h+g;y+=g*.8,j++)for(let x=b.x+(j%2)*g/2;x<b.x+b.w+g;x+=g)for(const[a,e]of[[0,-3.4],[-3.6,2.6],[3.6,2.6]]){c.beginPath();c.arc(x+a+n1(x*.3,j),y+e,r,0,7);c.fill()}};
const brick=(m,w=26,h=12,lit='rgba(255,226,150,.28)')=>b=>{for(let y=b.y,j=0;y<b.y+b.h;y+=h,j++){ink([[b.x,y],[b.x+b.w,y+n1(j,2)]],{w:1.7,col:m,taper:0,smooth:false});for(let x=b.x-w+(j%2)*w/2+n1(j*3,5)*3;x<b.x+b.w;x+=w){ink([[x,y],[x+n1(x,j),y+h]],{w:1.6,col:m,taper:0,smooth:false});if(h1(x|0,j)>.55){c.fillStyle=h1(x|0,j)>.8?'rgba(90,30,10,.22)':lit;c.fillRect(x+1,y+1,w-2,h-2)}}}};
const knots=(col,g=22,w=2.2)=>b=>{for(let x=b.x-g;x<b.x+b.w+g;x+=g){const y=b.y+b.h/2,h=b.h*.30;ink([[x,y-h],[x+g*.5,y+h],[x+g,y-h]],{w,col,taper:0});ink([[x,y+h],[x+g*.5,y-h],[x+g,y+h]],{w,col,taper:0})}};
const mix=(...f)=>(b,q)=>f.forEach(g=>g(b,q));
function glow(x,y,r,col,a=1,op='screen'){c.save();c.globalCompositeOperation=op;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(.35,col.replace(/[\d.]+\)$/,m=>parseFloat(m)*.42+')'));g.addColorStop(1,col.replace(/[\d.]+\)$/,'0)'));c.fillStyle=g;c.globalAlpha=a;c.fillRect(x-r,y-r,2*r,2*r);c.restore()}

const shade2=(h,k)=>{const m=shade(h,k).match(/\d+/g);return'#'+m.map(v=>(+v).toString(16).padStart(2,'0')).join('')};
