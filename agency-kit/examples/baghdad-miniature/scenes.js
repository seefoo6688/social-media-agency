const LAPIS='#1b2c6e';
// ---- bodies (local units, face centre = 0,0 ; feet about y=560)
function robe(o){const {col,pat,h=505,wd=1,belt}=o;const B=[[-24,50],[-62,64],[-92,92],[-88,190],[-92*wd,300],[-108*wd,420],[-118*wd,h],[-60*wd,h+14],[0,h+6],[58*wd,h+14],[112*wd,h],[102*wd,410],[86*wd,300],[80,190],[86,92],[58,64],[22,52],[0,70]];
  paint(B,col,{line:3.6,pat:mix(pat||(()=>{}),()=>{const f=shade(col,.42);for(let i=0;i<9;i++){const x=lerp(-78,76,i/8);ink([[x*.62,150+14*n1(i,4)],[x*.95,280],[x*1.25*wd,h-14]],{w:2.6,col:f})}for(const s of[-1,1])ink([[s*30,80],[s*44,120],[s*34,170],[s*52,240]],{w:2.2,col:f})})});
  // gold hem and front opening
  paint([[-119*wd,h-34],[-60*wd,h-20],[0,h-28],[58*wd,h-20],[113*wd,h-34],[113*wd,h+2],[58*wd,h+15],[0,h+7],[-60*wd,h+15],[-119*wd,h+2]],'#c99a3e',{gold:true,line:2.4,pat:b=>{knots('#3a1c0c',20,2)({x:b.x,y:h-26,w:b.w,h:34})}});
  paint([[-30,48],[-12,76],[2,108],[14,78],[28,48],[38,58],[22,96],[8,140],[-6,140],[-22,96],[-42,58]],'#c99a3e',{gold:true,line:2.2,pat:knots('#3a1c0c',14,1.6)});
  if(belt)paint([[-86,186],[0,200],[80,186],[80,212],[0,226],[-88,212]],belt,{line:2.4,pat:()=>{ink([[-84,199],[0,213],[78,199]],{w:1.8,col:shade(belt,.5)})}})}
function oldCloak(col,h){paint([[-30,52],[-78,66],[-116,120],[-132,260],[-150,h-20],[-128,h+22],[-70,h+10],[0,h+14],[70,h+10],[130,h+22],[150,h-20],[130,260],[112,120],[76,66],[28,52]],col,{line:3.4})}
function cloakFront(col,h){for(const s of[-1,1]){paint([[s*24,50],[s*62,62],[s*98,92],[s*122,250],[s*142,h],[s*104,h+16],[s*66,h+4],[s*60,300],[s*52,180],[s*38,96]],col,{line:3,pat:mix(scroll('#8a6428',34,1.8),()=>{for(let i=0;i<4;i++)ink([[s*(60+i*8),90],[s*(74+i*12),280],[s*(84+i*16),h]],{w:2.2,col:'#050406'})})});
  paint([[s*22,48],[s*40,96],[s*54,180],[s*62,300],[s*68,h+4],[s*80,h+8],[s*75,300],[s*66,178],[s*50,92],[s*34,48]],'#c99a3e',{gold:true,line:2,pat:()=>{for(let y=60;y<h;y+=15)ink([[s*(28+y*.09),y],[s*(48+y*.08),y+7]],{w:1.8,col:'#3a1c0c',taper:0})}})}}
function boots(h,y,sp=40){for(const s of[-1,1])paint([[s*sp-18,h],[s*sp+16,h],[s*sp+20,y-14],[s*sp+58,y-6],[s*sp+62,y+4],[s*sp-20,y+4]],'#1a120e',{line:2.4,wear:.4})}
function flame(x,y,h,s){const k=h/60,n=n1(s*3.7,2)*10*k;const T=(w,t,col,l)=>paint([[x-w*k,y+3],[x-w*1.25*k,y-14*k],[x-w*.55*k,y-30*k*t],[x+n*.5-w*.35*k,y-46*k*t],[x+n,y-66*k*t],[x+w*.55*k+n*.35,y-42*k*t],[x+w*.75*k,y-28*k*t],[x+w*1.2*k,y-12*k],[x+w*k,y+3]],col,{line:l,lcol:'#5c1408',wear:0,mott:.25,rim:.15,seg:6});
  T(17,1,'#d8431c',1.7);T(11,.72,'#f28a1e',0);T(6,.46,'#ffe08a',0)}
function star8(x,y,r,col='#e9c25e'){c.fillStyle=col;c.beginPath();for(let i=0;i<16;i++){const a=i/16*6.283,q=i%2?r*.42:r;c.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q)}c.closePath();c.fill()}
function plant(x,y,h,col,tip,n=5){for(let i=0;i<n;i++){const a=lerp(-.75,.75,n>1?i/(n-1):.5)+n1(i+x,3)*.12,L=h*(1-.35*Math.abs(a))*rnd(.85,1.1),ex=x+Math.sin(a)*L,ey=y-Math.cos(a)*L;const p=[[x,y],[x+Math.sin(a*.4)*L*.5,y-L*.52],[ex,ey]];ink(p,{w:2.6,col,taper:.3});
   for(let k=1;k<5;k++){const t=k/5.2,q=cr(p,false,10)[Math.round(t*20)];if(!q)continue;for(const s of[-1,1]){c.fillStyle=col;c.beginPath();c.ellipse(q[0]+s*6,q[1]-3,7.5,2.7,s*-.6,0,7);c.fill()}}if(tip){c.fillStyle=tip;for(let k=0;k<3;k++){c.beginPath();c.ellipse(ex+(k-1)*4.5,ey-4,3.2,6.5,(k-1)*.5,0,7);c.fill()}}}}
function page(night){useTile(T_P,{x:0,y:0,w:1080,h:1920},'source-over',1);const x0=40,y0=40,x1=1040,y1=1880,b=22;
  paint([[x0,y0],[x1,y0],[x1,y1],[x0,y1]],'#c99a3e',{gold:true,smooth:false,line:3});
  const kn=(x,y,w,h,v)=>{const g=30,n=Math.round((v?h:w)/g);for(let i=0;i<n;i++){const t=i*g+15,cx=v?x+w/2:x+t,cy=v?y+t:y+h/2;c.save();c.translate(cx,cy);if(v)c.rotate(Math.PI/2);ink([[-15,-6],[0,6],[15,-6]],{w:2.6,col:'#3a1c0c',taper:0});ink([[-15,6],[0,-6],[15,6]],{w:2.6,col:'#3a1c0c',taper:0});c.fillStyle='#a32a22';c.beginPath();c.arc(15,0,2.6,0,7);c.fill();c.restore()}};
  kn(x0+b,y0,x1-x0-2*b,b);kn(x0+b,y1-b,x1-x0-2*b,b);kn(x0,y0+b,b,y1-y0-2*b,1);kn(x1-b,y0+b,b,y1-y0-2*b,1);
  const P=[[x0+b,y0+b],[x1-b,y0+b],[x1-b,y1-b],[x0+b,y1-b]];
  if(night){paint(P,LAPIS,{smooth:false,line:3,mott:.95,wear:.42,rim:.6});}
  else{c.save();path(P);c.clip();useTile(T_P,{x:0,y:0,w:1080,h:1920},'source-over',1);c.restore();ink(P,{closed:true,smooth:false,w:3.4})}
  return P}
function words(lines,y,size,col,{font='Amiri',lh=1.6,shadow=null,weight=700}={}){c.save();c.direction='rtl';c.textAlign='center';c.textBaseline='alphabetic';c.font=`${weight} ${size}px ${font}`;if(shadow){c.shadowColor=shadow;c.shadowBlur=26*2}c.fillStyle=col;lines.forEach((t,i)=>c.fillText(t,540,y+i*size*lh));c.restore()}
function finish(edge=.5){c.save();c.globalCompositeOperation='multiply';const g=c.createRadialGradient(540,900,620,540,960,1250);g.addColorStop(0,'rgba(90,50,20,0)');g.addColorStop(1,`rgba(70,38,14,${edge})`);c.fillStyle=g;c.fillRect(0,0,1080,1920);c.restore()}
// ================= 1 : the man who sets the ground on fire
function scene1(){
  const P=page(true);
  c.save();path(P);c.clip();
  for(let i=0;i<150;i++){const x=rnd(70,1010),y=rnd(75,1130),big=R()>.86;if(y>250&&y<560&&x>130&&x<950&&big)continue;if(big)star8(x,y,rnd(6,10));else{c.fillStyle=R()>.4?'rgba(238,205,120,.85)':'rgba(240,232,214,.75)';c.beginPath();c.arc(x,y,rnd(1.2,2.6),0,7);c.fill()}}
  // ground: one dark plain
  const G=[[40,1180],[200,1150],[430,1128],[680,1140],[880,1160],[1060,1190],[1060,1900],[40,1900]];
  paint(G,'#1c3538',{line:3.4,mott:.9,wear:.3,pat:b=>{for(let i=0;i<70;i++){const x=rnd(60,1020),y=rnd(1180,1850);ink([[x,y],[x+rnd(14,34),y-3],[x+rnd(40,70),y+2]],{w:1.8,col:'#0f2024'})}}});
  const cx=540,cy=1522,rx=424,ry=252,pt=(a,k=1)=>[cx+Math.cos(a)*rx*k,cy+Math.sin(a)*ry*k],ring=k=>Array.from({length:72},(_,i)=>pt(i/72*6.2832,k));
  glow(cx,cy,640,'rgba(255,120,30,.55)');
  // the plan in ash
  const ash=(p,w,cl)=>{ink(p,{w,closed:cl,smooth:cl,col:'#cfc6b2',taper:0,seg:4,a:.95});const q=cl?cr(p,cl,8):p.flatMap((a,i)=>i?Array.from({length:14},(_,k)=>[lerp(p[i-1][0],a[0],k/14),lerp(p[i-1][1],a[1],k/14)]):[]);for(const a of q)if(R()>.35){c.fillStyle=`rgba(226,218,198,${rnd(.25,.8)})`;c.beginPath();c.arc(a[0]+rnd(-6,6),a[1]+rnd(-5,5),rnd(.8,2.6),0,7);c.fill()}};
  ash(ring(1),9,true);ash(ring(.83),6,true);ash(ring(.52),5,true);
  for(let i=0;i<4;i++){const a=Math.PI/4+i*Math.PI/2;for(const d of[-.055,.055])ash([pt(a+d,1.0),pt(a+d*2.0,.52)],5,false)}
  for(let i=0;i<28;i++){const a=i/28*6.2832;if(Math.abs(Math.sin(2*a))>.93)continue;ash([pt(a,.62),pt(a,.76)],3.2,false)}
  ash([[cx-58,cy-34],[cx+58,cy-34],[cx+58,cy+34],[cx-58,cy+34],[cx-58,cy-34]],5,false);
  // people
  const near=()=>{ // right group, astonished
    at(950,742,.80,()=>{boots(490,540);robe({col:'#7b4a44',pat:scroll('#4f2a28',34),h:480});sleeve([58,96],[96,170],[30,196],{col:'#7b4a44',flip:1,w:[28,30,36]});at(24,200,1,()=>hand('open'),1,-1.2);head({col:'#ece4d0',beard:'grey',age:1,look:[.7,1.6],mouth:'open'})},-1);
    at(838,770,.84,()=>{boots(470,520);robe({col:'#6f93b5',pat:marble('#3b5f86'),h:462});head({col:'#c07a28',beard:'black',look:[.8,1.7],mouth:'open',long:.8});sleeve([56,98],[120,140],[128,40],{col:'#6f93b5',pat:marble('#3b5f86'),w:[28,30,36],flip:1});at(130,30,1.05,()=>hand('open'),1,-1.35)},-1)};
  near();
  const HX=318,HY=652,HS=1.03;
  at(HX,HY,HS,()=>{halo(108,-40);cloak('#17131a',500);boots(500,548,44);
    robe({col:'#a32a22',pat:scroll('#6d1512',36,2.2),h:498,wd:.94,belt:'#e6d9b8'});cloakFront('#17131a',500);
    head({col:'#f0e8d4',cap:'#2f4a35',beard:'black',look:[.7,1.8],long:1.05});
    sleeve([-66,108],[-132,212],[-34,236],{col:'#17131a',pat:scroll('#8a6428',34,1.8),w:[36,40,44]});at(-30,232,1.12,()=>hand('open'),1,-.55)});
  const Tp=pt(-2.02,1),HD=[528,962];
  ink([[HD[0]+30,HD[1]-92],[HD[0],HD[1]],[Tp[0]+4,Tp[1]-30]],{w:16,col:'#3a2012',taper:0,smooth:false});ink([[HD[0]+27,HD[1]-88],[HD[0]-3,HD[1]],[Tp[0],Tp[1]-36]],{w:4,col:'#a8763e',taper:.2,smooth:false});
  at(HX,HY,HS,()=>{sleeve([66,108],[150,190],[196,274],{col:'#17131a',pat:scroll('#8a6428',34,1.8),w:[36,40,46],flip:1})});
  at(HD[0]-6,HD[1]-8,1.2,()=>hand('grip'),1,1.0);
  // the fire runs from the torch both ways
  const F=[];const a0=-2.02;for(let i=0;i<=62;i++){const t=i/62;F.push([a0-t*2.15,1-t*.62,i]);F.push([a0+t*2.55,1-t*.62,i+200])}
  F.map(([a,h,s])=>[...pt(a,1),h,s]).sort((p,q)=>p[1]-q[1]).forEach(([x,y,h,s])=>{flame(x+n1(s*1.3,6)*5,y+5,(34+46*h)*(.72+.5*h1(s,8)),s)});
  flame(Tp[0],Tp[1]+4,120,3);
  for(const[a,h]of F.filter((_,i)=>i%7===0)){const[x,y]=pt(a,1);glow(x,y-20,150*h+40,'rgba(255,150,50,.30)')}
  glow(Tp[0],Tp[1]-40,330,'rgba(255,170,70,.50)');
  for(let i=0;i<90;i++){const a=a0+rnd(-1.8,1.8),[x,y]=pt(a,1),k=rnd(40,420);c.fillStyle=`rgba(255,${rnd(150,220)|0},90,${rnd(.4,.95)})`;c.beginPath();c.arc(x+n1(k*.02,i)*50,y-k,rnd(1.2,3.2),0,7);c.fill()}
  for(const[x,y,h]of[[110,1790,90],[190,1840,70],[930,1800,95],[1000,1770,70],[840,1850,60]])plant(x,y,h,'#7f9a5a','#d8582c');
  c.restore();
  words(['هذا الرجل سيُشعل الأرض','ليرى مدينة لم تُبنَ بعد'],270,80,'#f7ebcd',{shadow:'rgba(8,12,40,.9)'});
  finish(.45)}

// ---- buildings
function dome(x,y,w,h,col,rib=1){paint([[x-w*.44,y+3],[x-w*.52,y-h*.34],[x-w*.36,y-h*.74],[x,y-h],[x+w*.36,y-h*.74],[x+w*.52,y-h*.34],[x+w*.44,y+3]],col,{line:2.8,pat:()=>{if(rib)for(let i=-3;i<=3;i++)ink([[x+i*w*.125,y+2],[x+i*w*.15,y-h*.45],[x,y-h]],{w:1.8,col:shade(col,.5)})}});
  ink([[x,y-h],[x,y-h-h*.26-8]],{w:3,col:'#7a4a1c',taper:0});c.fillStyle='#d8a540';for(const[k,r]of[[4,4.6],[12,3.2]]){c.beginPath();c.arc(x,y-h-k,r,0,7);c.fill();}ink([[x-1,y-h-4],[x+1,y-h-4]],{w:1})}
function arch(x,y,w,h,{fill='#17100e',trim='#c8412a',inside=null,lit=0}={}){const q=(k,m=0)=>[[x-w/2-k,y],[x-w/2-k,y-h*.55],[x-w*.42-k*.8,y-h*.80-k*.4],[x,y-h-k*1.2-m],[x+w*.42+k*.8,y-h*.80-k*.4],[x+w/2+k,y-h*.55],[x+w/2+k,y]];
  const f=a=>[a[0],a[1],...cr([a[1],a[2],a[3],a[4],a[5]],false,6),a[5],a[6]];paint(f(q(w*.13)),trim,{smooth:false,line:2,wear:.3});c.save();path(f(q(0)));c.clip();c.fillStyle=fill;c.fillRect(x-w,y-h-9,2*w,h+18);if(lit)glow(x,y-h*.35,w*1.2,'rgba(255,190,90,.9)');if(inside)inside();c.restore();ink(f(q(0)),{closed:true,smooth:false,w:2})}
function merlons(x0,x1,y,s,col){const n=Math.max(2,Math.round((x1-x0)/s)),g=(x1-x0)/n;for(let i=0;i<n;i++){const x=x0+i*g+g/2;paint([[x-g*.42,y+1],[x-g*.42,y-g*.38],[x-g*.2,y-g*.38],[x-g*.2,y-g*.72],[x+g*.2,y-g*.72],[x+g*.2,y-g*.38],[x+g*.42,y-g*.38],[x+g*.42,y+1]],col,{smooth:false,line:1.7,wear:.2,mott:.4})}}
function house(x,y,w,h,o={}){const{col='#c9913f',m='#6a3212',n=1,top='merlon',dc='#5f8fb8',inside,lit=0,trim}=o;paint([[x-w/2,y],[x-w/2,y-h],[x+w/2,y-h],[x+w/2,y]],col,{smooth:false,line:2.6,pat:brick(m,w>150?26:17,w>150?12:8.5)});
  if(o.frieze){paint([[x-w/2,y-h],[x+w/2,y-h],[x+w/2,y-h+o.frieze],[x-w/2,y-h+o.frieze]],'#c99a3e',{gold:true,smooth:false,line:2,pat:knots('#3a1c0c',o.frieze*.9,2)})}
  if(top==='merlon')merlons(x-w/2,x+w/2,y-h,Math.max(13,w/7),col);if(top==='dome'){dome(x,y-h,w*.72,w*.62,dc)}
  const aw=w/n*.52;for(let i=0;i<n;i++)arch(x-w/2+(i+.5)*w/n,y-1,aw,h*(o.ah||.62),{inside:inside&&inside[i],lit,trim})}
function minaret(x,y,h,col='#c9913f',s=1){const w=30*s;paint([[x-w*.62,y],[x-w*.5,y-h*.62],[x+w*.5,y-h*.62],[x+w*.62,y]],col,{smooth:false,line:2.6,pat:brick('#6a3212',14,8)});paint([[x-w*.85,y-h*.62],[x-w*.95,y-h*.68],[x+w*.95,y-h*.68],[x+w*.85,y-h*.62]],'#c99a3e',{gold:true,smooth:false,line:2});paint([[x-w*.36,y-h*.68],[x-w*.34,y-h*.86],[x+w*.34,y-h*.86],[x+w*.36,y-h*.68]],col,{smooth:false,line:2.2,pat:brick('#6a3212',10,8)});dome(x,y-h*.86,w*.86,h*.11,'#5f8fb8')}
function palm(x,y,h,col='#3f6236'){const t=x+n1(x,3)*14;paint([[x-7,y],[lerp(x,t,.5)-5,y-h*.5],[t-4,y-h],[t+4,y-h],[lerp(x,t,.5)+5,y-h*.5],[x+7,y]],'#7a4a2a',{line:2,pat:()=>{for(let i=0;i<14;i++){const k=i/14,X=lerp(x,t,k);ink([[X-8,y-h*k],[X,y-h*k-5],[X+8,y-h*k]],{w:1.6,col:'#3a1c0c'})}}});
  for(let i=0;i<9;i++){const a=lerp(-1.75,1.75,i/8),L=h*.42,ex=t+Math.sin(a)*L,ey=y-h-Math.cos(a)*L*.62+Math.abs(a)*12;const p=[[t,y-h],[t+Math.sin(a)*L*.55,y-h-Math.cos(a)*L*.55-10],[ex,ey+10]];const q=cr(p,false,9);for(let k=3;k<q.length;k++)for(const s of[-1,1])ink([q[k],[q[k][0]+s*7+Math.sin(a)*5,q[k][1]+13]],{w:2,col,smooth:false});ink(p,{w:3,col:shade(col,.6)})}
  for(const s of[-1,1]){c.fillStyle='#b5531f';for(let i=0;i<6;i++){c.beginPath();c.ellipse(t+s*(7+i%3*3),y-h+6+i*3,2.6,3.6,0,0,7);c.fill()}}}
function limb(a,b,d,w,col,l=SKININK){const N=(p,q)=>{const z=Math.hypot(q[0]-p[0],q[1]-p[1]);return[-(q[1]-p[1])/z,(q[0]-p[0])/z]},m=N(a,b),n=N(b,d),k=[(m[0]+n[0])/2,(m[1]+n[1])/2];paint([[a[0]-m[0]*w,a[1]-m[1]*w],[b[0]-k[0]*w*.8,b[1]-k[1]*w*.8],[d[0]-n[0]*w*.55,d[1]-n[1]*w*.55],[d[0]+n[0]*w*.55,d[1]+n[1]*w*.55],[b[0]+k[0]*w*.8,b[1]+k[1]*w*.8],[a[0]+m[0]*w,a[1]+m[1]*w]],col,{line:2.5,lcol:l,wear:0,mott:.4})}
function foot(x,y,r=0){at(x,y,1,()=>paint([[-10,-16],[8,-14],[20,-3],[42,2],[44,9],[-12,9]],'#1a120e',{line:2,wear:.3}),1,r)}
function bricks(x,y,w,n){for(let j=0;j<n;j++){const k=Math.max(2,4-j);for(let i=0;i<k;i++){const W=w/4,X=x+(i-k/2)*W,Y=y-j*15;paint([[X,Y],[X,Y-14],[X+W-2,Y-14],[X+W-2,Y]],pick(['#b8622e','#c9803c','#a9512a']),{smooth:false,line:1.9,mott:.5,wear:.2})}}}
function worker(o){const{col='#c8412a',pat,step=1,load='head',skin=SK,h={}}=o;const f=[lerp(20,74,step),536],b=[lerp(-20,-66,step),528];
  limb([-14,290],[lerp(-14,-20,step),400],b,24,skin);foot(b[0],b[1]+8,.22*step);limb([14,290],[lerp(16,58,step),404],f,24,skin);foot(f[0],f[1]+8);
  if(load==='head')sleeve([-56,100],[-104,34],[-62,-74],{col,pat,w:[25,26,27],band:0,cuff:0});if(load==='head')at(-60,-74,1,()=>hand('open',{skin}),1,-1.3);
  paint([[-22,50],[-60,64],[-84,94],[-78,190],[-92,300],[-104,372],[-40,386],[10,376],[60,388],[98,368],[82,290],[72,190],[80,94],[56,64],[22,52],[0,70]],col,{line:3.4,pat:mix(pat||(()=>{}),()=>{for(let i=0;i<7;i++){const x=lerp(-62,60,i/6);ink([[x*.8,206],[x*1.1,290],[x*1.35,374]],{w:2.5,col:shade(col,.42)})}ink([[-40,86],[-10,130],[30,88]],{w:2,col:shade(col,.42)});ink([[-50,120],[-20,170],[40,150]],{w:2,col:shade(col,.42)})})});
  paint([[-80,186],[0,200],[74,186],[75,208],[0,222],[-81,208]],o.belt||'#ece4d0',{line:2.3});
  head({hat:'wrap',beard:'stub',skin,...h});
  if(load==='head'){at(0,-84,1,()=>{bricks(0,-26,132,o.n||3);paint([[-78,-34],[-62,2],[0,10],[62,2],[78,-34],[0,-24]],'#b98a4a',{line:2.6,pat:b=>{for(let i=-9;i<10;i++){ink([[i*9-9,-36],[i*9+9,12]],{w:1.8,col:'#6a4018',taper:0,smooth:false});ink([[i*9+9,-36],[i*9-9,12]],{w:1.8,col:'#6a4018',taper:0,smooth:false})}}})});
    sleeve([56,100],[108,36],[66,-72],{col,pat,w:[26,27,28],band:1,cuff:0,flip:1});at(64,-74,1.05,()=>hand('open',{skin}),-1,1.35)}
  if(load==='pole'){sleeve([54,100],[92,170],[150,120],{col,pat,w:[26,27,28],cuff:0});at(152,118,1.05,()=>hand('grip',{skin}),1,-.4)}}
function camel(o={}){const cl=o.col||'#c08a55',L=(p,w)=>limb(...p,w,shade(cl,.86),'#4a2410');
  L([[-120,170],[-108,300],[-134,430]],26);L([[118,170],[152,300],[128,430]],28);
  paint([[-150,60],[-120,10],[-60,-10],[-20,-70],[40,-66],[80,-8],[140,14],[172,70],[160,150],[90,186],[-20,196],[-110,190],[-160,150],[-196,150],[-232,104],[-240,20],[-246,-60],[-262,-96],[-300,-104],[-330,-90],[-338,-104],[-318,-128],[-274,-148],[-238,-140],[-216,-108],[-206,-40],[-196,30]],cl,{line:3.6,pat:()=>{for(let i=0;i<26;i++){const x=-140+i*12;ink([[x,150+14*n1(i,3)],[x+6,176+10*n1(i,5)],[x+2,196]],{w:2.2,col:shade(cl,.5)})}for(let i=0;i<9;i++)ink([[-232+i*3,-90+i*22],[-214+i*3,-80+i*22]],{w:2,col:shade(cl,.5)})}});
  L([[-140,170],[-168,300],[-150,436]],28);L([[150,150],[116,296],[164,434]],30);for(const x of[-134,-150,128,164])paint([[x-24,428],[x-6,420],[x+16,428],[x+18,444],[x-28,444]],'#3a2012',{line:2});
  at(-274,-122,.62,()=>eye(0,0,1.1,[-1,0]),-1);ink([[-334,-98],[-316,-100],[-300,-108]],{w:2.4});c.fillStyle=INK;c.beginPath();c.ellipse(-322,-116,4,2.4,.4,0,7);c.fill();paint([[-240,-140],[-236,-166],[-224,-160],[-222,-136]],cl,{line:2.4});ink([[172,70],[190,130],[182,190]],{w:7,col:shade(cl,.5)});
  ink([[-316,-86],[-300,-128],[-262,-146]],{w:5,col:'#a32a22',taper:0});ink([[-300,-128],[-262,-96]],{w:5,col:'#a32a22',taper:0});
  paint([[-84,-20],[90,-20],[112,110],[86,134],[-84,134],[-106,110]],'#a32a22',{line:3.2,pat:scroll('#f0c060',30,2)});paint([[-106,104],[112,104],[106,136],[-100,136]],'#c99a3e',{gold:true,smooth:false,line:2.4,pat:knots('#3a1c0c',24,2.2)});
  bricks(0,-14,190,6)}
// ================= 2 : a hundred thousand workers
function scene2(){
  const P=page(false);c.save();path(P);c.clip();
  const cx=540,cy=930,X=436,Y=282,WH=96,pt=(a,k=1)=>[cx+Math.cos(a)*X*k,cy+Math.sin(a)*Y*k];
  // plain inside the walls
  paint(Array.from({length:60},(_,i)=>pt(i/60*6.2832,1.0)),'#8d9a55',{seg:3,line:3,wear:.5,pat:b=>{for(let i=0;i<240;i++){const x=rnd(b.x,b.x+b.w),y=rnd(b.y,b.y+b.h);ink([[x-4,y],[x,y-8],[x+4,y]],{w:1.6,col:'#4f5e2c'})}}});
  for(const k of[.40,.70])paint(Array.from({length:60},(_,i)=>pt(i/60*6.2832,k+.045)).concat(Array.from({length:60},(_,i)=>pt(-i/60*6.2832,k-.045))),'#dcc08a',{smooth:false,line:0,wear:.2});
  const wall=(a0,a1,front)=>{const n=Math.round(Math.abs(a1-a0)*26),b=[],t=[];const ht=a=>front&&a>.62&&a<1.18?WH*(.30+.13*Math.floor((1.18-a)/.095)):WH;for(let i=0;i<=n;i++){const a=lerp(a0,a1,i/n),p=pt(a);b.push(p);t.push([p[0],p[1]-ht(a)])}
    const q=b.concat(t.slice().reverse());paint(q,front?'#c98f42':'#a9682f',{smooth:false,line:3,pat:()=>{for(let r=1;r<9;r++)ink(b.map(p=>[p[0],p[1]-r*12]),{w:1.8,col:'#6a3212',taper:0,smooth:false});for(let r=0;r<8;r++)for(let i=(r%2)/2;i<n;i+=1){const j=Math.floor(i),f=i-j,p=b[j],z=b[Math.min(j+1,n)],x=lerp(p[0],z[0],f),y=lerp(p[1],z[1],f)-r*12;ink([[x,y],[x,y-12]],{w:1.7,col:'#6a3212',taper:0,smooth:false});if(h1(i*3,r)>.62){c.fillStyle='rgba(255,226,150,.30)';c.fillRect(x+1,y-11,(z[0]-p[0]),10)}}}});
    for(let i=0;i<n;i++){const p=t[i],z=t[i+1];if(Math.abs(p[1]-z[1])>14||(front&&b[i][1]-p[1]<WH-4))continue;const x=(p[0]+z[0])/2,y=(p[1]+z[1])/2,g=Math.max(7,Math.abs(z[0]-p[0])*.86);paint([[x-g/2,y+4],[x-g/2,y-8],[x-g*.22,y-8],[x-g*.22,y-17],[x+g*.22,y-17],[x+g*.22,y-8],[x+g/2,y-8],[x+g/2,y+4]],front?'#d8a24e':'#b87838',{smooth:false,line:1.8,wear:.1,mott:.3})}};
  wall(Math.PI,2*Math.PI,false);
  const tiny=(col,o={})=>(x,y,s)=>at(x,y,s,()=>{robe({col,h:300});head({beard:'black',...o})},o.fl||1);
  const items=[];const add=(y,f)=>items.push([y,f]);
  const cols=['#c98f42','#b5692f','#d0a45c','#c4794a','#a9682f'],dc=['#5f8fb8','#3f7b78','#c8412a','#c99a3e'];
  for(const[k,n,s]of[[.84,22,1],[.555,13,.92]])for(let i=0;i<n;i++){const a=(i+.5)/n*6.2832+(k<.6?.12:0);const g=Math.abs(((a-Math.PI/4)%(Math.PI/2)+Math.PI/2)%(Math.PI/2));if(Math.min(g,Math.PI/2-g)<(k>.6?.15:.10))continue;const[x,y]=pt(a,k);if(k<.6&&Math.abs(x-cx)<150&&y<cy+60)continue;const w=rnd(58,76)*s,h=rnd(56,86)*s,o={col:cols[i%5],top:['merlon','dome','merlon','flat','dome'][(i*3+(k>.6?0:1))%5],dc:dc[(i*7)%4],trim:pick(['#c8412a','#3f7b78','#e6d9b8'])};
     if(i%2===0){const cc=pick(['#a32a22','#5f8fb8','#38502f','#7b4a44']),hc=pick(['#ece4d0','#a32a22','#5f8fb8']);o.inside=[()=>tiny(cc,{col:hc,fl:i%4?1:-1})(x,y-h*.34,w/300)]}
     add(y,()=>house(x,y,w,h,o))}
  for(const[a,k]of[[.35,.70],[2.8,.70],[3.5,.71],[5.9,.70],[1.57,.70],[4.72,.985],[1.1,.40],[2.1,.40]]){const[x,y]=pt(a,k);add(y,()=>palm(x,y,rnd(84,112)))}
  // palace
  add(cy+44,()=>{const y=cy+44;minaret(cx+172,y-4,252,'#c98f42',1.05);house(cx-122,y,92,112,{col:'#b5692f',top:'dome',dc:'#5f8fb8'});house(cx+104,y,78,104,{col:'#b5692f',top:'dome',dc:'#c99a3e'});
    house(cx-8,y,196,168,{col:'#d0a45c',top:'none',frieze:26,ah:.66,trim:'#c8412a',inside:[()=>{glow(cx-8,y-60,110,'rgba(255,190,90,.35)');at(cx-8,y-64,.42,()=>{halo(92,-38);robe({col:'#a32a22',pat:scroll('#6d1512',36,2.4),h:400});head({col:'#f0e8d4',cap:'#2f4a35'})})}]});
    dome(cx-8,y-168,168,150,'#3f7f5e');at(cx-8,y-168-196,.34,()=>{paint([[-70,40],[-60,0],[-86,-34],[-70,-52],[-44,-20],[30,-14],[64,6],[70,50],[48,50],[40,20],[-30,22],[-40,50],[-60,50]],'#17100e',{line:2});paint([[-20,-14],[-16,-70],[16,-70],[22,-14]],'#a32a22',{line:2});paint([[-14,-70],[-14,-96],[14,-96],[14,-70]],SK,{line:2});ink([[-90,-120],[50,20]],{w:5,taper:0,smooth:false})})});
  // gates
  const gate=(a,front)=>{const[x,y]=pt(a,1);add(front?9000+y:y-1,()=>{house(x,y+8,96,156,{col:'#d8a24e',ah:.56,frieze:18,top:'merlon',trim:'#3f7b78'});dome(x,y+8-156-10,60,58,'#5f8fb8')})};
  gate(Math.PI*1.25,false);gate(Math.PI*1.75,false);
  add(8000,()=>wall(0,Math.PI,true));gate(Math.PI*.25,true);gate(Math.PI*.75,true);
  items.sort((a,b)=>a[0]-b[0]).forEach(i=>i[1]());
  // masons on the unfinished stretch, with a ladder
  {const[x,y]=pt(.98,1);for(const d of[0,46])ink([[x+30+d,y+92],[x-14+d,y-78]],{w:8,col:'#7a4a22',taper:0,smooth:false});for(let i=0;i<8;i++){const t=i/8+.05;ink([[x+30-44*t,y+92-170*t],[x+76-44*t,y+92-170*t]],{w:6,col:'#7a4a22',taper:0,smooth:false})}
   at(x+30,y-118,.36,()=>worker({col:'#5f8fb8',step:.5,load:'head',n:3,h:{col:'#ece4d0',look:[1,-1]}}),-1)}
  // the people
  const G=1716;paint([[40,G-8],[200,G-22],[420,G-6],[640,G-20],[860,G-8],[1060,G-20],[1060,1900],[40,1900]],'#6f8246',{line:3.2,wear:.5,pat:b=>{for(let i=0;i<150;i++){const x=rnd(b.x,b.x+b.w),y=rnd(G,1880);ink([[x-6,y],[x,y-12],[x+6,y]],{w:2,col:'#3f4f24'})}}});
  for(const[x,h]of[[96,92],[356,70],[610,84],[985,96]])plant(x,G+10,h,'#3f5a2c','#c8412a');
  at(338,1450,.60,()=>camel());
  const team=[[1000,1396,.60,{col:'#7b4a44',pat:scroll('#4f2a28',30),n:4,h:{col:'#c07a28',beard:'black',long:.75}}],[846,1384,.62,{col:'#38502f',pat:dots('#c9c07a'),n:5,h:{col:'#ece4d0',beard:'none',look:[1,0]}}],[690,1392,.61,{col:'#c8412a',n:4,skin:'#b57a4c',h:{col:'#5f8fb8',beard:'grey',age:1,long:.7}}],[540,1386,.61,{col:'#5f8fb8',pat:marble('#3b5f86'),n:5,h:{col:'#a32a22',beard:'black',long:.8,look:[1,-.6]}}]];
  team.forEach(([x,y,s,o])=>at(x,y,s,()=>worker(o),-1));
  c.restore();words(['ثم بناها مئة ألف عامل','في أربع سنوات'],262,82,'#2a1710');finish(.30)}
// ================= 3 : the name that stayed
function scene3(){
  const P=page(true);c.save();path(P);c.clip();
  for(let i=0;i<120;i++){const x=rnd(70,1010),y=rnd(75,1000),d=Math.hypot(x-540,y-690);if(d<330)continue;if(R()>.86&&y>430)star8(x,y,rnd(6,10));else{c.fillStyle=R()>.4?'rgba(238,205,120,.85)':'rgba(240,232,214,.75)';c.beginPath();c.arc(x,y,rnd(1.2,2.6),0,7);c.fill()}}
  // the round city, now a golden sign in the sky
  const mx=540,my=690,C=(r,n=72)=>Array.from({length:n},(_,i)=>[mx+Math.cos(i/n*6.2832)*r,my+Math.sin(i/n*6.2832)*r]);glow(mx,my,470,'rgba(255,190,90,.42)');
  const gring=(a,b)=>{const q=cr(C(a),true,3).concat([cr(C(a),true,3)[0]]),z=cr(C(b),true,3).concat([cr(C(b),true,3)[0]]).reverse();paint(q.concat(z),'#c99a3e',{gold:true,smooth:false,line:0});ink(C(a),{closed:true,w:2.6,seg:3});ink(C(b),{closed:true,w:2.6,seg:3})};
  gring(270,244);gring(222,212);for(let i=0;i<64;i++){const a=i/64*6.2832;c.fillStyle='#3a1c0c';c.beginPath();c.arc(mx+Math.cos(a)*257,my+Math.sin(a)*257,3.2,0,7);c.fill()}
  for(let i=0;i<40;i++){const a=(i+.5)/40*6.2832;ink([[mx+Math.cos(a)*224,my+Math.sin(a)*224],[mx+Math.cos(a)*242,my+Math.sin(a)*242]],{w:3,col:'#d8a540',taper:0,smooth:false})}
  for(let i=0;i<4;i++)at(mx,my,1,()=>at(0,-257,1,()=>{house(0,26,58,58,{col:'#d8a24e',top:'dome',dc:'#c8412a',ah:.6})}),1,Math.PI/4+i*Math.PI/2);
  c.save();c.direction='rtl';c.textAlign='center';c.font='700 178px Ruqaa';c.shadowColor='rgba(255,170,60,.9)';c.shadowBlur=60;c.fillStyle='#ffe2a0';c.fillText('بغداد',mx,my+52);c.shadowBlur=0;const g=c.createLinearGradient(0,my-90,0,my+90);g.addColorStop(0,'#fff0c0');g.addColorStop(.5,'#f0bc58');g.addColorStop(1,'#d8902c');c.fillStyle=g;c.fillText('بغداد',mx,my+52);c.restore();
  // today's city, painted by the same hand
  const y=1200,win=(x,w,h,col,n,m)=>{paint([[x-w/2,y],[x-w/2,y-h],[x+w/2,y-h],[x+w/2,y]],col,{smooth:false,line:2.8,pat:brick(shade(col,.5),20,10,'rgba(255,226,150,.10)')});for(let i=0;i<n;i++)for(let j=0;j<m;j++){const X=x-w/2+(i+.5)*w/n,Y=y-h+16+(j+1)*(h-22)/m-8,on=h1(i*7+j*3,x)>.3;arch(X,Y,w/n*.46,(h-22)/m*.66,{fill:on?'#f6c25a':'#141a3a',trim:on?'#c8412a':'#4a3040',lit:0});if(on)glow(X,Y-8,26,'rgba(255,200,110,.55)')}};
  win(118,118,214,'#6d4a5e',3,5);win(228,92,150,'#94603c',2,4);minaret(306,y,250,'#b98a4a',1);dome(368,y-52,92,84,'#d8a540');win(368,104,56,'#a9682f',3,1);
  // the martyr monument: a turquoise dome split in two
  const half=(s,k)=>{paint([[540+s*8+k,y],[540+s*10+k,y-120],[540+s*20+k,y-196],[540+s*66+k,y-140],[540+s*92+k,y-62],[540+s*88+k,y]],'#2f9aa0',{line:3,pat:b=>{for(let i=0;i<9;i++)ink([[540+k+s*4,y-i*20],[540+k+s*60,y-i*20-4],[540+k+s*110,y-i*20+8]],{w:1.8,col:'#15595e'});for(let i=1;i<6;i++)ink([[540+k+s*i*16,y],[540+k+s*(14+i*10),y-190]],{w:1.6,col:'#15595e'})}})};half(-1,-10);half(1,22);glow(546,y-60,120,'rgba(120,230,230,.40)');
  win(700,86,176,'#7a5a3c',2,4);win(796,96,238,'#4f4a72',3,6);win(900,104,164,'#94603c',3,4);win(1000,86,224,'#6d4a5e',2,5);
  for(const[x,h]of[[176,112],[440,96],[655,104],[852,118],[958,100]])palm(x,y+4,h,'#5f8a56');
  // the river
  paint([[40,y],[1060,y],[1060,1400],[40,1400]],'#16305f',{smooth:false,line:3,mott:.8,wear:.25,pat:()=>{for(let j=0;j<24;j++){const p=[];for(let x=40;x<=1060;x+=17)p.push([x,y+6+j*8+4*Math.sin(x*.045+j*1.3)]);ink(p,{w:1.8,col:'#5f8fc0',taper:0,a:.65})}for(let i=0;i<70;i++){const x=rnd(70,1010),Y=y+rnd(4,60);ink([[x-9,Y],[x+9,Y+1]],{w:rnd(3,6),col:'#f6c25a',a:.75})}for(let i=0;i<44;i++){const t=R(),w=lerp(130,40,t);ink([[mx+rnd(-w,w)-24,y+8+t*150],[mx+rnd(-w,w)+24,y+8+t*150]],{w:3.4,col:'#ffd98a',a:.75})}}});
  // three generations
  paint([[40,1420],[260,1392],[560,1386],[860,1396],[1060,1424],[1060,1900],[40,1900]],'#1c3538',{line:3.4,mott:.9,pat:()=>{for(let i=0;i<120;i++){const x=rnd(60,1030),Y=rnd(1420,1870);ink([[x-7,Y],[x,Y-14],[x+7,Y]],{w:2,col:'#4c7a5a'})}}});
  at(286,1330,1.24,()=>{robe({col:'#ece4d0',h:560});cloakFront('#5a3a26',560);head({hat:'shemagh',col:'#f0e8d4',beard:'white',age:1,long:.8,look:[.6,-1.7]})});
  at(556,1296,1.28,()=>{robe({col:'#5f8fb8',pat:marble('#3b5f86',11),h:560});shirt('#5f8fb8');head({hat:'hair',beard:'stub',look:[.4,-1.8]});});
  at(286,1330,1.24,()=>{sleeve([66,108],[128,176],[196,92],{col:'#5a3a26',pat:scroll('#c99a3e',30,1.7),w:[34,38,40],band:0});at(196,90,1.1,()=>hand('open'),1,-.18)});
  at(800,1440,1.02,()=>{robe({col:'#2f7f4c',h:560});shirt('#2f7f4c',1);sleeve([-56,100],[-120,50],[-104,-78],{col:'#2f7f4c',w:[27,26,24],band:0,cuff:0,flip:1});at(-104,-80,1.1,()=>hand('point'),1,-1.95);head({hat:'hair',beard:'none',look:[.9,-1.6],mouth:'open'})},-1);
  at(556,1296,1.28,()=>{sleeve([66,106],[112,196],[150,192],{col:'#5f8fb8',pat:marble('#3b5f86',11),w:[32,34,34],band:0,cuff:0});at(152,192,1.08,()=>hand('open'),1,.12)});
  glow(540,1240,520,'rgba(255,190,100,.16)');
  for(const[x,Y,h]of[[92,1560,84],[1000,1540,92],[930,1600,70]])plant(x,Y,h,'#7f9a5a','#d8582c');
  c.restore();words(['وبقي الاسم الذي','توارثه الناس أبًا عن جد'],210,72,'#f7ebcd',{shadow:'rgba(8,12,40,.9)',lh:1.55});finish(.45)}
function shirt(col,kid){for(const s of[-1,1])paint([[s*4,74],[s*20,48],[s*40,58],[s*34,84],[s*16,96]],kid?'#f3ead4':shade(col,1.25),{smooth:false,line:2.4});paint([[-15,52],[0,72],[17,52],[10,48],[-10,48]],SK,{line:0,wear:0});if(!kid){ink([[2,92],[4,200],[2,330]],{w:2.6,col:shade(col,.4)});for(let i=0;i<4;i++){c.fillStyle='#f3ead4';c.beginPath();c.arc(8,122+i*48,4.2,0,7);c.fill()}}}
