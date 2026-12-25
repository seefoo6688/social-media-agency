// A head that turns. Every feature is a point on a 3D head, projected for any yaw / pitch, so the face stays correct from every side.
// identity (who) is separate from expression (what they feel) and from pose (where they look).
const D2R=Math.PI/180, EYE='#1c120d';
const EX={calm:{},smile:{c:-4.2,w:1.16,lid:.9,b:-2,bi:-2.5,bo:1.5,ck:1},laugh:{c:-4,w:1.12,o:8,lid:.6,b:-3,ck:1,teeth:1},amazed:{b:-7,lid:1.22,o:10,w:.74},sad:{c:3.4,bi:-6,bo:4,lid:.84,w:.92},angry:{bi:7,bo:-3,c:2,lid:.84},think:{c:.8,ba:-6,w:.82,lid:.92},talk:{o:5.5,w:.95},proud:{lid:.8,c:-2,b:-1.5}};
const WHO={fw:1,jaw:1,chin:1,es:1,ey:-6,gap:0,tilt:1.5,bi:0,nl:1,nw:1,hook:1,lip:1,mw:1,brow:4.2,arch:0,age:0,skin:'#e3b489',lash:0,kid:0};
function hull(p){p=p.slice().sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const x=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]),h=q=>{const s=[];for(const v of q){while(s.length>1&&x(s[s.length-2],s[s.length-1],v)<=0)s.pop();s.push(v)}s.pop();return s};return h(p).concat(h(p.reverse()))}
function resample(q,n,closed=true){const z=closed?q.concat([q[0]]):q,L=[0];for(let i=1;i<z.length;i++)L.push(L[i-1]+Math.hypot(z[i][0]-z[i-1][0],z[i][1]-z[i-1][1]));const T=L[L.length-1],o=[];let k=1;for(let i=0;i<(closed?n:n+1);i++){const t=i/n*T;while(k<z.length-1&&L[k]<t)k++;const u=(t-L[k-1])/((L[k]-L[k-1])||1);o.push([lerp(z[k-1][0],z[k][0],u),lerp(z[k-1][1],z[k][1],u)])}return o}
function drawHead(who={},pose={}){
  const f={...WHO,...who},e={c:0,w:1,lid:1,b:0,bi:0,bo:0,ba:0,o:0,ck:0,...(EX[pose.ex||'calm'])},yaw=(pose.yaw??32)*D2R,pit=(pose.pitch??0)*D2R,look=pose.look||[0,0];
  const cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pit),sp=Math.sin(pit),P=(x,y,z)=>{const X=x*cy+z*sy,Z=-x*sy+z*cy;return[X,y*cp-Z*sp,y*sp+Z*cp]},sd=yaw>=0?1:-1,mir=(...a)=>a.flatMap(v=>[v,[-v[0],v[1],v[2]]]);
  const skin=f.skin,BC={black:'#20130e',brown:'#4a2a18',red:'#8c3a1c',grey:'#8d8274',white:'#dcd5c4',blond:'#b98a4a'},hc=BC[f.hairCol||'black'],bc=BC[f.beardCol||f.hairCol||'black'],pale=c=>c===BC.white||c===BC.grey;
  // ---- outline of the face = silhouette of the turned head
  const pts=[];for(let i=0;i<14;i++)for(let j=0;j<18;j++){const a=i/13*Math.PI,b=j/18*Math.PI*2;pts.push(P(41*f.fw*Math.sin(a)*Math.cos(b),-14-47*Math.cos(a),-6+44*Math.sin(a)*Math.sin(b)))}
  for(const v of mir([37*f.fw,8,16],[34*f.fw*(.5+.5*f.jaw),24,17],[28*f.jaw,36*(.4+.6*f.chin),18],[12*f.jaw,49*f.chin,31]))pts.push(P(...v));pts.push(P(0,51*f.chin,37.5));
  const F=cr(resample(hull(pts),26),true,6),sil=(y,s)=>{let m=0;for(const q of F)if(Math.abs(q[1]-y)<4&&q[0]*s>m)m=q[0]*s;return m*s};
  const ring=(yf,yb,rx,rz,z0=-4,n=16,sp0=88)=>Array.from({length:n+1},(_,i)=>{const b=lerp(-sp0,sp0,i/n)*D2R,a=b-yaw,q=P(rx*Math.sin(a),lerp(yb,yf,(1+Math.cos(a))/2),z0+rz*Math.cos(a));return[q[0],q[1]]});
  const capShape=(C,rx,ry,a0,a1,brim)=>{if(a0===null)brim=brim.map(q=>[C[0]+clamp(q[0]-C[0],-rx*.985,rx*.985),q[1]]);const o=[],an=q=>Math.atan2((q[1]-C[1])/ry,(q[0]-C[0])/rx)/D2R;if(a0===null){a0=an(brim[0]);a1=an(brim[brim.length-1]);if(a0<0)a0+=360;if(a1<a0)a1+=360;a0+=5;a1-=5}for(let i=0;i<=44;i++){const a=lerp(a0,a1,i/44)*D2R;o.push([C[0]+Math.cos(a)*rx,C[1]+Math.sin(a)*ry])}return o.concat(cr(brim,false,3).reverse())};
  const LM=f.light?0:1;
  // ---- behind the face
  const hat=f.hat||'none',hs=f.hair||'short';
  if(hat==='none'&&hs==='long'&&pose.neck!==0){paint([[-44,-30],[-52,10],[-58,60],[-50,104],[-14,112],[20,108],[44,92],[50,40],[44,-24],[0,-50]],hc,{line:2.6,wear:.12,pat:()=>{for(let i=0;i<14;i++)ink([[lerp(-46,44,i/13),-20],[lerp(-54,48,i/13),40],[lerp(-48,40,i/13),108]],{w:1.5,col:shade(hc,1.25),a:.7})}})}
  if(pose.neck!==0)paint([[-21,28],[19,30],[25,70],[-29,70]],shade(skin,.93),{line:0,wear:0,mott:.4,rim:0});
  if(pose.part==='back')return;
  if(hat==='shemagh')paint([[sd*30,-24],[sd*43,12],[sd*46,50],[sd*36,74],[sd*8,72],[sd*10,30]],shade(f.col,.82),{line:2.4,mott:.4});
  if(hat==='hijab'){const H=[...Array.from({length:15},(_,i)=>{const a=lerp(172,368,i/14)*D2R;return[Math.cos(a)*50+2*sd,-18+Math.sin(a)*56]}),[54,40],[62,84],[44,116],[6,130],[-36,122],[-66,92],[-60,44]];paint(H,f.col,{seg:6,line:3,mott:.45,pat:()=>{for(let i=0;i<7;i++)ink([[lerp(-50,46,i/6),34],[lerp(-44,30,i/6),74+8*Math.sin(i)],[lerp(-58,52,i/6),118]],{w:2,col:shade(f.col,.6)});ink([[-40,44],[0,72],[42,40]],{w:2.4,col:shade(f.col,.55)});ink([[-46,58],[-2,92],[50,58]],{w:2.2,col:shade(f.col,.55)});if(f.pat)f.pat({x:-70,y:-80,w:140,h:220})}})}
  if(hat==='none'&&hs!=='bald'){const C=P(0,-15,-8),k=hs==='kid'?6.5:hs==='curly'?7:4;c.save();c.beginPath();c.rect(-90,-120,180,hs==='long'?138:112);c.clip();c.fillStyle=hc;c.beginPath();c.ellipse(C[0],C[1],(41+Math.min(k,4))*f.fw,47+k,0,0,7);c.fill();c.restore()}
  // ---- face
  const open=hat==='hijab'?cr(Array.from({length:18},(_,i)=>{const t=i/18*Math.PI*2,q=P(33*f.fw*Math.cos(t),-3+(Math.sin(t)<0?33:50)*Math.sin(t),36-12*Math.abs(Math.cos(t)));return[q[0],q[1]]}),true,6):null;
  c.save();if(open){path(open);c.clip()}
  paint(F,skin,{smooth:false,line:open?0:2.6,lcol:SKININK,wear:.08,rim:.26,mott:.42});
  c.save();path(F);c.clip();
  const mul_=(q,r,col)=>{const g=c.createRadialGradient(q[0],q[1],0,q[0],q[1],r);g.addColorStop(0,col);g.addColorStop(1,col.replace(/[\d.]+\)$/,'0)'));c.fillStyle=g;c.fillRect(q[0]-r,q[1]-r,2*r,2*r)};
  c.save();c.globalCompositeOperation='multiply';for(const s of[-1,1])mul_(P(s*23,14,34),16,`rgba(214,84,62,${f.blush??.40})`);
  // soft plane shadow on the side turned away from the light
  {const g=c.createLinearGradient(-44,0,44,0);g.addColorStop(sd>0?0:1,'rgba(150,80,50,.30)');g.addColorStop(.42,'rgba(150,80,50,0)');c.fillStyle=g;c.fillRect(-60,-80,120,150)}c.restore();
  const ey=f.ey,by=ey-13.5+e.b;
  for(const s of[-1,1]){ // eyes
    const X=x=>s*(18+f.gap+(x-18)*f.es),h=f.es*e.lid,U=[[X(7.6),ey+2,38],[X(12),ey-4.8*h,41],[X(18.5),ey-7.4*h,39],[X(25),ey-4.6*h-f.tilt*.5,33],[X(29),ey-f.tilt,27]].map(v=>P(...v)),L=[[X(29),ey-f.tilt,27],[X(22),ey+4.3*f.es,36],[X(14),ey+4.4*f.es,40],[X(7.6),ey+2,38]].map(v=>P(...v));
    if(P(X(18),ey,40)[2]<8)continue;
    const u=cr(U,false,7),q=u.concat(cr(L,false,7));c.save();path(q);c.clip();c.fillStyle='#f8efdc';c.fillRect(-70,-60,140,110);
    const I=P(X(18)+look[0]*5.4,ey-1+look[1]*3.6,40),r=6*f.es,k=Math.max(.45,Math.abs(P(X(18)+5,ey,37)[0]-P(X(18)-5,ey,39)[0])/10);c.fillStyle=f.iris||'#3a1f10';c.beginPath();c.ellipse(I[0],I[1],r*k,r,0,0,7);c.fill();c.fillStyle='#0c0605';c.beginPath();c.ellipse(I[0],I[1],r*k*.62,r*.62,0,0,7);c.fill();c.fillStyle='#fff8e6';c.beginPath();c.arc(I[0]-1.7,I[1]-2.2,1.35*f.es,0,7);c.fill();
    c.fillStyle='rgba(90,40,20,.30)';c.fillRect(-70,Math.min(...u.map(a=>a[1]))-1,140,3.2);c.restore();
    ink(u,{col:EYE,w:f.kid?2.9:3.6,taper:.35,smooth:false});ink(L,{w:1.5,col:'#6a3220',taper:.6});const o=U[4],o2=U[3];ink([o2,o,[o[0]+(o[0]-o2[0])*.8,o[1]+(o[1]-o2[1])*.5+.6]],{w:2.6,taper:.9,col:EYE});
    if(f.lash)for(const j of[2,3])ink([U[j],[U[j][0]+s*3,U[j][1]-5]],{w:2,col:EYE});
    if(!f.kid)ink([[X(10),ey-7.5*h,42],[X(18),ey-10.6*h,40],[X(26),ey-7.6*h,32]].map(v=>P(...v)),{w:1.2,col:SKININK,a:.55});
    const bi=e.bi+f.bi+(s===-sd?e.ba:0),B=[[s*(6.2+f.gap),by+1+bi,43],[s*(16+f.gap),by-4.6-f.arch+bi*.4+e.bo*.2,42],[s*(24+f.gap),by-3.4-f.arch*.6+e.bo*.6,36],[s*(31+f.gap),by+2.6+e.bo,26]].map(v=>P(...v));
    ink(B,{w:f.brow,col:pale(hc)?'#7d7364':hc,taper:.8});if(f.brow>3)ink(B.map(v=>[v[0],v[1]+1.3]),{w:f.brow*.7,col:pale(hc)?'#7d7364':hc,taper:.9})}
  // nose
  const tip=ey+7+13.5*f.nl,fr=Math.abs(yaw)<.2;
  if(!fr)ink([[4*sd,ey-6,40],[1.6*sd,ey+2,45],[sd*.6,tip-6,50+2.6*f.hook],[0,tip,55],[0,tip+4.4,50],[-sd*3,tip+5.2,46]].map(v=>P(...v)),{w:2.4,col:SKININK,taper:.55});else{ink([[-3,ey-2,43],[-3.4,ey+5,45]].map(v=>P(...v)),{w:1.3,col:SKININK,a:.6});ink([[-4.5,tip+3,46],[0,tip+5.5,50],[4.5,tip+3,46]].map(v=>P(...v)),{w:2.2,col:SKININK})}
  for(const s of fr?[-1,1]:[-sd])ink([[s*6*f.nw,tip-3.5,42],[s*9*f.nw,tip+.6,39],[s*7.2*f.nw,tip+4.4,42],[s*4.4*f.nw,tip+4,45]].map(v=>P(...v)),{w:1.9,col:SKININK});
  if(f.age){const a=f.age;for(const l of[[[-25,ey+7,33],[-19,ey+10.5,37],[-12,ey+9,40]],[[25,ey+7,33],[19,ey+10.5,37],[12,ey+9,40]],[[-20,-36,34],[0,-38,42],[20,-36,34]],[[-16,-42,34],[0,-44,40],[16,-42,34]],[[-31,ey-1,24],[-37,ey-4,16]],[[-31,ey+2,24],[-37,ey+4,16]],[[-10*f.nw,tip+2,40],[-15,tip+9,38],[-17,tip+16,35]],[[10*f.nw,tip+2,40],[15,tip+9,38],[17,tip+16,35]]])ink(l.map(v=>P(...v)),{w:1.5,col:SKININK,a:.62*a})}
  c.restore();
  if(Math.abs(yaw)>.62&&!open){const pr=[[0,ey-7,41],[0,ey+1,44.5],[0,tip-6,49.6+2.4*f.hook],[0,tip,54.6],[0,tip+4.6,50.5],[0,tip+6.4,45]].map(v=>P(...v)),bk=[[-sd*6*f.nw,tip+4,40],[-sd*5,ey+4,36]].map(v=>P(...v));paint(pr.concat(bk),skin,{line:0,wear:0,rim:0,mott:.42,seg:6});ink(pr,{w:2.5,col:SKININK,taper:.35});ink([[-sd*6*f.nw,tip-3.5,42],[-sd*9*f.nw,tip+.6,39],[-sd*7.2*f.nw,tip+4.4,42],[-sd*4.4*f.nw,tip+4,45]].map(v=>P(...v)),{w:1.9,col:SKININK})}
  // ---- beard follows the jaw
  const my=tip+13.5*(.55+.45*f.chin),mw=10.6*f.mw*e.w,bd=f.beard||'none';
  if(bd==='full'||bd==='short'){const Lg=(f.long??1)*(bd==='short'?.25:1),dr=e.o*.7;
    const low=[[-40.5*f.fw,-15,2],[-41.5*f.fw,6,6],[-37*f.fw,28,12],[-27,46+10*Lg+dr,20],[-12,56+20*Lg+dr,28],[0,59+23*Lg+dr,31],[12,56+20*Lg+dr,28],[27,46+10*Lg+dr,20],[37*f.fw,28,12],[41.5*f.fw,6,6],[40.5*f.fw,-15,2]],up=[[35*f.fw,-13,18],[31*f.fw,4,27],[25,15,34],[14,tip+3,42],[5,tip+5.6,46],[-5,tip+5.6,46],[-14,tip+3,42],[-25,15,34],[-31*f.fw,4,27],[-35*f.fw,-13,18]];
    const UB=up.map(v=>{const q=P(...v),z=sil(q[1],sd);return Math.sign(v[0])===sd&&(q[2]<8||q[0]*sd>z*sd)?[z+1.5*sd,q[1]]:[q[0],q[1]]});
    const cl=[];for(const v of low){cl.push(P(...v));cl.push(P(v[0]*.8,v[1],v[2]+7))}for(const q of F)if(q[1]>-2)cl.push([q[0]*1.03,q[1]]);
    let H=resample(hull(cl),60);const near=(p)=>H.reduce((b,q,i)=>{const d=Math.hypot(q[0]-p[0],(q[1]-p[1]));return d<b[1]?[i,d]:b},[0,1e9])[0],i0=near(UB[9]),i1=near(UB[0]),walk=(a,b,d)=>{const o=[];for(let i=a;;i=(i+d+60)%60){o.push(H[i]);if(i===b)break}return o},w1=walk(i0,i1,1),w2=walk(i0,i1,-1),lowY=w=>Math.max(...w.map(q=>q[1]));
    const B=(lowY(w1)>lowY(w2)?w1:w2).filter((_,i)=>i%3===0).concat(UB);
    paint(B,bc,{line:2.3,wear:.1,rim:.2,mott:.35,pat:()=>{const hi=pale(bc)?(bc===BC.grey?'#5a5145':'#857b69'):shade(bc,1.32);for(let i=0;i<34;i++){const t=i/33,a=lerp(-1,1,t),y0=lerp(tip+6,-10,Math.pow(Math.abs(a),2.2)),p0=P(a*36*f.fw,y0,lerp(46,14,a*a)),p2=P(a*18,57+22*Lg*(1-a*a*.7)+dr,28);ink([p0,[lerp(p0[0],p2[0],.35)+2*n1(i,2),lerp(p0[1],p2[1],.55)],[p2[0]+2*n1(i,5),p2[1]]],{w:1.5,col:hi,a:.75,seg:5})}}})}
  if(bd==='stub'){c.save();c.filter=`blur(${4*K}px)`;const q=cr([[-39*f.fw,14,8],[-36*f.fw,28,12],[-26,42,20],[0,56,33],[26,42,20],[36*f.fw,28,12],[39*f.fw,14,8],[27,20,32],[14,tip+4,42],[0,tip+6,46],[-14,tip+4,42],[-27,20,32]].map(v=>P(...v)),true,6);path(F);c.clip();path(q);c.fillStyle=pale(bc)?'rgba(130,122,108,.35)':'rgba(48,28,22,.30)';c.fill();c.restore()}
  // ---- mouth
  const M=(x,y,z)=>P(x,y,z);
  if(bd==='full'||bd==='short'){c.save();path(cr([[-mw-1.5,my+e.c,37],[-5,my-5,43],[5,my-5,43],[mw+1.5,my+e.c,37],[6,my+7.6+e.o,41],[-6,my+7.6+e.o,41]].map(v=>P(...v)),true,6));c.fillStyle=skin;c.fill();c.restore()}
  const li=f.lipCol||(f.kid?'#c96a55':'#b4493a'),lU=[M(-mw,my+e.c,36),M(-5,my-3.8*f.lip,43),M(0,my-2.6*f.lip,45),M(5,my-3.8*f.lip,43),M(mw,my+e.c,36)],lM=[M(mw,my+e.c,36),M(4,my+.6,43.5),M(0,my+1,44.5),M(-4,my+.6,43.5),M(-mw,my+e.c,36)];
  c.save();if(!open){path(F.map(q=>[q[0]*1.0,q[1]]));}else path(open);c.clip();
  if(e.o){const O=[M(-mw*.92,my+e.c*.8,37),M(-4,my-.6,43),M(4,my-.6,43),M(mw*.92,my+e.c*.8,37),M(mw*.55,my+e.o*.8,41),M(0,my+e.o,42),M(-mw*.55,my+e.o*.8,41)];paint(O,'#4a120e',{line:0,wear:0,mott:0,rim:.2});c.save();path(cr(O,true,6));c.clip();c.fillStyle='#f4ead6';const a=M(-mw,my-1,42),b=M(mw,my-1,42);c.fillRect(Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.abs(b[0]-a[0]),e.teeth?4.4:2.8);c.fillStyle='#c0564a';const t=M(0,my+e.o,42);c.beginPath();c.ellipse(t[0],t[1]+1,mw*.6,e.o*.35,0,0,7);c.fill();c.restore();
    paint([M(-mw*.8,my+e.o*.62+e.c*.3,38),M(0,my+e.o,43.5),M(mw*.8,my+e.o*.62+e.c*.3,38),M(5,my+e.o+4.4*f.lip,42),M(-5,my+e.o+4.4*f.lip,42)],li,{line:0,wear:0,mott:.2,rim:.2});ink(O,{closed:true,w:1.9,col:'#5a1a12'})}
  else paint([lM[0],lM[1],lM[2],lM[3],lM[4],M(-5,my+5.4*f.lip,42.5),M(0,my+6.2*f.lip,43),M(5,my+5.4*f.lip,42.5)],li,{line:0,wear:0,mott:.2,rim:.15});
  paint(lU.concat(lM.slice(1,4)),shade(li,.82),{line:0,wear:0,mott:.2,rim:.1});ink(lM,{w:f.kid?1.9:2.5,col:f.kid?'#7a2e22':'#5a1a12',taper:.5});
  if(!e.o)ink([M(-5,my+10.4*f.lip,41),M(0,my+11.4*f.lip,42),M(5,my+10.4*f.lip,41)],{w:1.4,col:SKININK,a:.5});
  if(e.ck&&!f.kid)for(const s of[-1,1])ink([M(s*(mw+3),my+e.c-5,34),M(s*(mw+5),my+e.c,32),M(s*(mw+3),my+e.c+4,33)],{w:1.5,col:SKININK,a:.7});
  c.restore();
  if(bd!=='none'&&bd!=='stub'||f.must===true){const m=[0,1].map(k=>{const s=k?1:-1;return[[s*.6,tip+6.4,46.5],[s*6,tip+5.6,45],[s*13,tip+9,40],[s*(mw+6),my+e.c+2,33],[s*(mw+3),my+e.c-1,35],[s*7,my-3.6,43],[s*.6,my-4,45]].map(v=>P(...v))});c.save();path(F.map(q=>[q[0]*1.035,q[1]*1.02]));c.clip();for(const q of m)paint(q,bc,{line:pale(bc)?1.4:0,lcol:'#857b69',wear:0,mott:.2,rim:.2});c.restore()}
  if(bd==='stub'&&!f.must||f.must==='thin'){for(const s of[-1,1])ink([[s*1.5,tip+7,46],[s*8,tip+7.4,43],[s*(mw+3),my-1,36]].map(v=>P(...v)),{w:3,col:shade(bc,1.15),a:.85})}
  if(open){ // shade under the scarf edge
    c.save();c.globalCompositeOperation='multiply';c.strokeStyle='rgba(120,60,40,.35)';c.lineWidth=7;path(open);c.stroke();c.restore();c.restore();ink(open,{w:2.8,closed:true,smooth:false});ink(cr(open.filter((_,i)=>i%6===0).map(q=>[q[0]*1.13+(q[0]>0?0:-1),(q[1]+2)*1.09-2]),true,6),{w:1.8,closed:true,smooth:false,col:shade(f.col,.5)});return}
  c.restore();
  // hair that shows between a turban and the ear
  if((hat==='turban'||hat==='wrap'||hat==='kufi')&&hs!=='bald'){c.save();path(F);c.clip();for(const s of fr?[-1,1]:[-sd])paint([[37,-44,14],[36.5*f.fw,-22,19],[38*f.fw,-6,15],[39*f.fw,8,9],[40.5*f.fw,7,3],[41*f.fw,2,-4],[40*f.fw,14,-14],[34,20,-26],[30,-44,-34]].map(v=>P(s*v[0],v[1],v[2])),hc,{line:1.6,wear:.05,mott:.3,rim:.1});c.restore()}
  const ears=()=>{if(hat!=='shemagh'&&hs!=='long'||hat==='turban')for(const s of fr?[-1,1]:[-sd]){const q=P(s*41*f.fw,ey+7,-3);if(q[2]<-30)continue;const k=fr?.55:1;paint([[q[0]+s*1*k,q[1]-12],[q[0]+s*8*k,q[1]-11],[q[0]+s*10*k,q[1]-2],[q[0]+s*6*k,q[1]+8],[q[0]+s*1,q[1]+12],[q[0]-s*3,q[1]+2]],skin,{line:2.2,lcol:SKININK,wear:0,mott:.35});ink([[q[0]+s*2*k,q[1]-6],[q[0]+s*6*k,q[1]-5],[q[0]+s*3*k,q[1]+4]],{w:1.4,col:SKININK})}};if(hat!=='none')ears();
  // ---- hair
  const LL=cr([[0,-1],[14,1.5],[32,6],[48,15],[62,29],[74,47],[86,70],[100,94],[114,110],[126,117],[180,118]],false,5),HL=[[0,0],[18,-1.5],[34,-4],[46,-1],[55,10],[61,24],[64,36],[67,47],[73,47],[77,28],[86,24],[97,30],[104,52],[125,62],[180,64]],hairline=(yf,dip,n=44)=>Array.from({length:n+1},(_,i)=>{const b=lerp(-90,90,i/n)*D2R,a=b-yaw,A=Math.min(180,Math.abs(((a/D2R+540)%360)-180));let y;if(hs==='long'){let k=1;while(k<LL.length-1&&LL[k][0]<A)k++;y=yf+lerp(LL[k-1][1],LL[k][1],clamp((A-LL[k-1][0])/((LL[k][0]-LL[k-1][0])||1)))}else{let k=1;while(HL[k][0]<A)k++;const u=(A-HL[k-1][0])/(HL[k][0]-HL[k-1][0]);y=yf+lerp(HL[k-1][1],HL[k][1],u)*((dip-yf)/46)}const k=hs==='long'?1.02:Math.max(y>6?.62:.5,Math.sqrt(Math.max(0,1-Math.pow((y+14)/50,2))))*1.035,q=P(41*f.fw*k*Math.sin(a),y,-6+44*k*Math.cos(a));return[q[0],q[1]]});
  if(hat==='none'&&hs!=='bald'){const C=P(0,-15,-7),kid=hs==='kid',puff=kid?7:hs==='curly'?9:3.5,hl=hairline(kid?-28:hs==='long'?-38:-39,hs==='long'?30:4);
    const nh=hl.length-1;if(kid)hl.forEach((q,i)=>{const t=i/nh;if(t>.16&&t<.86)q[1]+=5*Math.abs(((t*9)%1)-.5)*2-3});if(hs==='short')hl.forEach((q,i)=>{const t=(i/nh-.5)*2*sd;if(t>-.75&&t<.8)q[1]+=5*Math.exp(-Math.pow((t+.12)/.3,2))-5*Math.exp(-Math.pow((t-.45)/.18,2))});
    let sh=capShape([C[0],C[1]],(41+puff)*f.fw,48+puff+(hs==='short'?5:0),hs==='long'?150:null,hs==='long'?390:0,hl);if(hs==='curly')sh=sh.map((q,i)=>i<45?[q[0]+2.2*Math.sin(i*1.9),q[1]+2.2*Math.cos(i*1.9)]:q);
    paint(sh,hc,{line:2.4,smooth:false,wear:.08,mott:.3,pat:()=>{const hi=pale(hc)?'#8a806e':shade(hc,1.4),pt=P(-sd*13,-58,20);if(hs==='curly'){for(let y=-72,j=0;y<20;y+=8,j++)for(let x=-54+(j%2)*4.5;x<56;x+=9)ink(Array.from({length:6},(_,k)=>[C[0]+x+3.6*Math.cos(k*.85+j),C[1]+15+y+3.6*Math.sin(k*.85+j)]),{w:1.5,col:hi,a:.75})}for(let i=0;i<26;i++){const q=hl[Math.round(i/25*(hl.length-1))],s=i<13?-1:1;if(hs==='curly'){}else ink([[pt[0]+s*1.5,pt[1]+1],[lerp(pt[0],q[0],.62)+s*4,Math.min(pt[1],q[1])-5+i%3],[q[0],q[1]-1]],{w:1.6,col:hi,a:.8,seg:6})}}})}
  if(hat==='none')ears();
  if(hat==='turban'||hat==='wrap'||hat==='shemagh'||hat==='kufi'){ // a little shadow under the brim
    const cfg={turban:[[0,-68,-5],55,41,null,0,-33,-13,43.5,47],wrap:[[0,-50,-6],46.5,37,null,0,-33,-10,42.5,46.5],shemagh:[[0,-52,-6],48,39,null,0,-35,-14,43,47],kufi:[[0,-50,-6],42.5,30,null,0,-35,-24,42,46]}[hat],C=P(...cfg[0]),br=ring(cfg[5],cfg[6],cfg[7]*f.fw,cfg[8]);
    c.save();path(F);c.clip();c.globalCompositeOperation='multiply';c.strokeStyle='rgba(120,60,40,.30)';c.lineWidth=9;path(cr(br.map(q=>[q[0],q[1]+3]),false,5),false);c.stroke();c.restore();
    const top=capShape(C,cfg[1]*(.5+.5*f.fw),cfg[2],cfg[3],cfg[4],br),dk=shade(f.col,.5),hi=shade(f.col,1.28);
    if(hat==='turban'){
      if(f.tail!==0){const b=br[1];paint([[b[0]-2,b[1]-4],[b[0]-12,b[1]+22],[b[0]-19,b[1]+62],[b[0]-27,b[1]+104],[b[0]-6,b[1]+110],[b[0]+3,b[1]+66],[b[0]+8,b[1]+22]],f.col,{line:2.6,pat:()=>{for(let i=0;i<4;i++)ink([[b[0]-4+i*3,b[1]],[b[0]-14+i*5,b[1]+56],[b[0]-24+i*5,b[1]+106]],{w:1.6,col:dk})}})}
      const T=P(0,-108,-6);paint([[T[0]-12,T[1]+12],[T[0]-13,T[1]-10],[T[0],T[1]-24],[T[0]+13,T[1]-10],[T[0]+12,T[1]+12]],f.cap||'#c8412a',{line:2.4});
      paint(top,f.col,{smooth:false,line:3,pat:()=>{const n=br.length-1;for(let i=0;i<11;i++){const t=i/10,q=br[Math.round(lerp(0,n*.86,t))],a=lerp(215,352,t)*D2R,z=[C[0]+Math.cos(a)*53,C[1]+Math.sin(a)*39],m=[lerp(q[0],z[0],.42)-10*sd*(1-t),lerp(q[1],z[1],.62)];ink([q,m,z],{w:2.2,col:dk});ink([[q[0]+4,q[1]],[m[0]+4,m[1]],[z[0]+3,z[1]+2]],{w:1.7,col:hi,a:.7})}
        const q=br[n-1];ink([[q[0],q[1]-4],[C[0]+22*sd,C[1]-2],[C[0]-14*sd,C[1]-24],[C[0]-50*sd,C[1]-16]],{w:3.2,col:dk})}});
      const g0=ring(-33,-13,44.5*f.fw,48),g1=ring(-46,-26,47*f.fw,50.5);paint(g0.concat(g1.reverse()),'#c99a3e',{gold:true,smooth:false,line:2.2,pat:b=>{for(let i=0;i<16;i++){const a=g0[i],d=g1[16-i-1]||g1[0],e2=g0[i+1],h=g1[16-i]||g1[0];if(!e2)continue;ink([a,d],{w:1.8,col:'#4a2410',smooth:false,taper:0});ink([h,e2],{w:1.8,col:'#4a2410',smooth:false,taper:0})}}})}
    if(hat==='wrap'){paint(top,f.col,{smooth:false,line:2.7,pat:()=>{for(let k=1;k<6;k++)ink(br.map(q=>[lerp(q[0],C[0],k*.07),q[1]-k*11+Math.abs(q[0]-C[0])*.04*k]),{w:1.9,col:dk})}});const b=br[1];paint([[b[0]+4,b[1]-6],[b[0]-14,b[1]-2],[b[0]-22,b[1]+20],[b[0]-9,b[1]+16],[b[0]+2,b[1]+7]],f.col,{line:2.3})}
    if(hat==='kufi')paint(top,f.col,{smooth:false,line:2.7,mott:.4,pat:()=>{for(let k=1;k<5;k++)ink(br.map(q=>[q[0],q[1]-k*9]),{w:1.7,col:dk});for(let i=1;i<16;i++)ink([br[i],[lerp(br[i][0],C[0],.3),br[i][1]-40]],{w:1.4,col:dk})}});
    if(hat==='shemagh'){const n0=sd>0?br[0]:br[16],n1_=sd>0?br[2]:br[14],s=-sd;
      const dr=[[n1_[0],n1_[1]-6],[n1_[0]-s*2,n1_[1]+24],[n1_[0]+s*2,n1_[1]+70],[n1_[0]+s*8,n1_[1]+116],[n0[0]+s*24,n0[1]+124],[n0[0]+s*42,n0[1]+104],[n0[0]+s*26,n0[1]+50],[n0[0]+s*7,n0[1]+8],[n0[0]+s*3,n0[1]-20]];
      const chk=()=>{c.save();c.globalAlpha=.8;for(let i=-26;i<26;i++){ink([[i*8,-110],[i*8+90,110]],{w:1.4,col:'#a32a22',taper:0,smooth:false});ink([[i*8+90,-110],[i*8,110]],{w:1.4,col:'#a32a22',taper:0,smooth:false})}c.restore()};
      paint(dr,f.col,{line:2.8,mott:.4,pat:()=>{chk();for(const k of[.3,.65])ink([[lerp(n1_[0],n0[0],k),n0[1]],[lerp(n1_[0],n0[0]+s*20,k),n0[1]+50],[lerp(n1_[0],n0[0]+s*34,k),n0[1]+112]],{w:3,col:'#7a4a30'})}});
      paint(top,f.col,{smooth:false,line:2.8,mott:.4,pat:chk});for(const y of[-45,-54])ink(ring(y,y+17,46*f.fw,50),{w:8,col:'#17100c',taper:0});for(const y of[-45,-54])ink(ring(y-1.5,y+15.5,46*f.fw,50),{w:1.6,col:'#6a5a4a',taper:.6})}}
}
