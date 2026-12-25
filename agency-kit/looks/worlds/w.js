// shared by every world: canvas, chance, noise, fonts, grain. Nothing about style lives here on purpose.
const W=1080,H=1920,cv=document.createElement('canvas');cv.width=W;cv.height=H;document.body.style.margin=0;document.body.append(cv);cv.style.display='block';
let c=cv.getContext('2d');
const mul=a=>()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
let R=mul(11);const rnd=(a,b)=>a+(b-a)*R(),lerp=(a,b,t)=>a+(b-a)*t,cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t)},TAU=Math.PI*2;
const hh=(x,y)=>{let n=Math.imul(x,374761393)+Math.imul(y,668265263)|0;n=Math.imul(n^n>>>13,1274126177);return((n^n>>>16)>>>0)/4294967296};
const noise=(x,y)=>{const i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j,a=u*u*(3-2*u),b=v*v*(3-2*v);return lerp(lerp(hh(i,j),hh(i+1,j),a),lerp(hh(i,j+1),hh(i+1,j+1),a),b)};
const fbm=(x,y,o=5)=>{let s=0,a=.5,t=0;for(let k=0;k<o;k++){s+=a*noise(x,y);t+=a;a*=.5;x=x*2.03+17.1;y=y*2.03+9.7}return s/t};
const off=(w,h)=>{const v=document.createElement('canvas');v.width=w;v.height=h;return v};
const font=async(n,f)=>{const F=new FontFace(n,`url("../../fonts/${f}")`,{weight:'100 900'});document.fonts.add(await F.load())};
const T=(s,x,y,f,col,al='center')=>{c.save();c.direction='rtl';c.textAlign=al;c.font=f;c.fillStyle=col;c.fillText(s,x,y);c.restore()};
function grain(k=14,seed=5){const r=mul(seed),d=c.getImageData(0,0,W,H),p=d.data;for(let i=0;i<p.length;i+=4){const n=(r()+r()-1)*k;p[i]+=n;p[i+1]+=n;p[i+2]+=n}c.putImageData(d,0,0)}
const glow=(x,y,r,rgb,a)=>{const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${rgb},${a})`);g.addColorStop(.3,`rgba(${rgb},${a*.35})`);g.addColorStop(1,`rgba(${rgb},0)`);c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)};
const done=()=>document.title='ok';
