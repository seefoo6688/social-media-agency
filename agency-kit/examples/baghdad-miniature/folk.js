// People of the page: big turbans, almond eyes, speaking hands. Local units: face about 100 tall, facing +x.
const SK='#e3b489';
function eye(x,y,s,look=[1,0]){ // almond, heavy upper lid
  const u=[[-13*s,1.5],[-6*s,-5.2*s],[3*s,-5.8*s],[11*s,-.5]],d=[[11*s,-.5],[3*s,4.4*s],[-6*s,4.2*s],[-13*s,1.5]];
  at(x,y,1,()=>{const q=cr(u,false,8).concat(cr(d,false,8));c.save();path(q);c.clip();c.fillStyle='#f6ecd6';c.fillRect(-20,-12,40,24);c.fillStyle='#120a07';c.beginPath();c.arc(look[0]*4.2*s,-1+look[1]*2.4,5*s,0,7);c.fill();c.fillStyle='#fff7e0';c.beginPath();c.arc(look[0]*4.2*s-1.4,-2.6+look[1]*2.4,1.1*s,0,7);c.fill();c.restore();
  ink(u,{w:3.4,taper:.4});ink([[-14*s,2],[-19*s,3.4]],{w:2.2});ink(d,{w:1.5,col:'#5a2a1a'})})}
function head(o={}){
  const {skin=SK,beard='black',hat='turban',col='#a32a22',col2='#c99a3e',look=[1,0],brow=0,age=0,lit=null,mouth='calm'}=o;
  const BC=beard==='white'?'#d9d2c0':beard==='red'?'#8c3a1c':beard==='grey'?'#8d8274':'#20130e';
  // neck
  paint([[-22,30],[20,34],[24,66],[-28,66]],skin,{line:0,wear:0});
  const F=[[-34,-34],[-10,-50],[20,-48],[35,-32],[37,-14],[39,2],[35,20],[27,38],[12,50],[-6,49],[-24,38],[-35,16],[-38,-10]];
  if(hat==='hair'||hat==='cap')paint([[-44,-6],[-50,-34],[-36,-62],[-4,-74],[26,-66],[40,-44],[38,-26],[10,-36],[-20,-26],[-30,4],[-38,14]],o.hair||'#20130e',{line:2.2,wear:.25});
  paint(F,skin,{line:2.6,lcol:SKININK,wear:.12,rim:.28,mott:.45});
  c.save();c.globalCompositeOperation='multiply';for(const[x,y,r]of[[-14,14,17],[31,13,9]]){const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,'rgba(214,86,62,.42)');g.addColorStop(1,'rgba(214,86,62,0)');c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)}c.restore();
  eye(-9,-8,1.02,look);eye(24.5,-9,.72,look);
  const bw=beard==='white'?'#8b8172':'#1b100b';
  ink([[-25,-17+brow],[-10,-25],[6,-19-brow]],{w:4.2,col:bw,taper:.8});ink([[17,-19-brow],[27,-25],[36,-18+brow]],{w:3.6,col:bw,taper:.8});
  ink([[13,-15],[17,-4],[23,8],[25,13],[20,17],[14,15]],{w:2.3,col:SKININK,taper:.5});ink([[11,11],[8.5,15],[12,17.5]],{w:1.8,col:SKININK});
  if(age){for(const p of[[[-24,-2],[-31,2]],[[-23,2],[-29,8]],[[-6,10],[-14,16]],[[-18,-34],[8,-36]],[[-12,-40],[14,-41]]])ink(p,{w:1.4,col:SKININK,a:.7})}
  const lip=()=>{if(mouth==='open'){paint([[8,26],[16,23],[24,26],[20,33],[12,33]],'#6b1a14',{line:1.8,lcol:SKININK,wear:0});}else{ink([[7,27],[15,29],[24,25.5]],{w:2.6,col:'#8e2a20'});c.fillStyle='rgba(176,58,44,.75)';c.beginPath();c.ellipse(16,30.5,6,2.7,-.05,0,7);c.fill()}};
  if(beard!=='none'&&beard!=='stub'){
    const long=o.long??1,B=[[-40,-14],[-39,10],[-34,34],[-24,54*long],[-4,72*long],[13,79*long],[25,68*long],[35,46],[38,22],[37,10],[32,19],[25,20],[16,20],[7,21],[-2,26],[-12,24],[-22,10],[-29,-6],[-33,-16]];
    paint(B,BC,{line:2.2,wear:.18,rim:.2,mott:.4,pat:()=>{const hi=beard==='white'||beard==='grey'?'#6f6656':'#5d3a28';for(let i=0;i<30;i++){const t=i/29,x=lerp(-36,36,t),y0=t<.25?lerp(-8,24,t*4):t>.85?lerp(26,12,(t-.85)/.15):26;ink([[x,y0],[x+2*n1(i,2),y0+16],[lerp(x,8,.35)+3*n1(i,5),y0+46*long]],{w:1.5,col:hi,a:.8,seg:5})}}});
    c.save();c.globalAlpha=1;paint([[5,25],[15,23],[26,24.5],[21,34],[11,35]],skin,{line:0,wear:0,rim:.1});c.restore();lip();
    ink([[14,21],[2,22],[-7,27]],{w:4.4,col:BC});ink([[17,21],[26,20],[33,24]],{w:4,col:BC});
  }else{if(beard==='stub'){c.save();path(cr([[-36,8],[-26,38],[-6,50],[12,51],[28,38],[37,16],[26,22],[12,21],[-4,22],[-20,20]],true));c.fillStyle='rgba(50,30,24,.34)';c.fill();c.restore();ink([[15,20],[4,21],[-3,24]],{w:3,col:'#3a231a'});ink([[17,20],[25,19.5],[30,22]],{w:2.8,col:'#3a231a'})}lip()}
  if(hat==='turban'){
    if(o.tail!==0)paint([[-46,-34],[-60,-10],[-66,30],[-74,74],[-54,80],[-44,38],[-36,-4]],col,{line:2.6,pat:b=>{for(let i=0;i<4;i++)ink([[-50+i*5,-30],[-58+i*5,20],[-68+i*6,76]],{w:1.6,col:shade(col,.5)})}});
    paint([[-6,-96],[-10,-122],[4,-134],[18,-122],[16,-96]],o.cap||'#c8412a',{line:2.4});
    const U=[[-47,-20],[-62,-48],[-56,-82],[-28,-104],[6,-110],[40,-100],[58,-72],[52,-42],[41,-22],[22,-34],[-4,-38],[-28,-31]];
    paint(U,col,{line:3,pat:()=>{const f=shade(col,.48),h=shade(col,1.28);for(let i=0;i<9;i++){const t=i/8,x0=lerp(-56,22,t),y0=lerp(-26,-34,t);ink([[x0,y0+4],[lerp(-52,30,t),-62-8*Math.sin(t*3)],[lerp(-20,58,t),-106+18*t*t]],{w:2.2,col:f});ink([[x0+5,y0+2],[lerp(-46,36,t),-62-8*Math.sin(t*3)],[lerp(-14,62,t),-104+18*t*t]],{w:1.7,col:h,a:.7})}
      ink([[42,-20],[34,-58],[-6,-88],[-50,-88]],{w:3.4,col:f})}});
    paint([[-40,-30],[-4,-42],[24,-37],[43,-25],[38,-40],[16,-54],[-10,-57],[-46,-46]],col2,{gold:true,line:2.2,pat:knots('#4a2410',15,1.8)});
  }
  if(hat==='shemagh'){ // checked cloth with a black cord
    const cl=col;paint([[-36,-24],[-52,-44],[-40,-76],[-6,-88],[28,-78],[42,-52],[40,-30],[14,-40],[-14,-36],[-28,-18],[-30,18],[-26,52],[-20,92],[-50,98],[-78,84],[-66,40],[-56,4]],cl,{line:2.8,pat:b=>{for(let i=-20;i<30;i++){ink([[b.x+i*9,b.y],[b.x+i*9+70,b.y+b.h]],{w:1.5,col:'#a32a22',taper:0,a:.75,smooth:false});ink([[b.x+i*9+70,b.y],[b.x+i*9,b.y+b.h]],{w:1.5,col:'#a32a22',taper:0,a:.75,smooth:false})}ink([[-44,-36],[-50,10],[-60,80]],{w:3,col:'#7a4a30'});ink([[-34,-20],[-42,20],[-40,88]],{w:3,col:'#7a4a30'})}});
    for(const y of[0,9]){ink([[-51,-46-y],[-20,-58-y],[14,-59-y],[42,-49-y]],{w:8.5,col:'#17100c',taper:.1})}
  }
  if(hat==='wrap'){paint([[-42,-18],[-50,-46],[-34,-74],[0,-82],[32,-72],[43,-46],[38,-26],[10,-36],[-20,-30]],col,{line:2.6,pat:()=>{for(let i=0;i<5;i++)ink([[-46+i*4,-24-i*10],[0,-46-i*9],[42-i*2,-30-i*10]],{w:1.9,col:shade(col,.5)})}});paint([[-40,-26],[-58,-22],[-66,-2],[-52,-6],[-42,-14]],col,{line:2.3})}
  if(hat==='kufi')paint([[-40,-28],[-38,-58],[-6,-70],[26,-62],[37,-34],[8,-42],[-20,-38]],col,{line:2.6,pat:knots(shade(col,.45),14,1.8)});
}
function hand(kind,{skin=SK,s=1}={}){ // wrist at 0,0, fingers along +x
  const O={open:[[-8,-9],[8,-12],[17,-23],[26,-27],[27,-20],[21,-9],[34,-13],[50,-15],[53,-10],[38,-5],[56,-4],[57,1],[39,3],[53,8],[51,13],[36,10],[43,18],[39,22],[25,16],[8,13],[-8,9]],
   point:[[-8,-9],[8,-13],[17,-21],[27,-18],[26,-10],[36,-11],[58,-13],[62,-9],[58,-5],[37,-2],[38,4],[34,8],[33,13],[25,16],[8,13],[-8,9]],
   grip:[[-10,-9],[4,-14],[18,-16],[28,-10],[31,0],[28,12],[18,17],[4,14],[-10,9]]}[kind];
  at(0,0,s,()=>{paint(O,skin,{line:2.3,lcol:SKININK,wear:0,rim:.25,mott:.4,seg:7});
   const l=(...p)=>ink(p,{w:1.5,col:SKININK});if(kind==='grip'){l([12,-15],[20,-6],[16,2]);l([19,2],[30,3]);l([17,9],[28,9]);l([20,-5],[30,-4])}else if(kind==='point'){l([22,3],[36,3]);l([20,9],[33,9]);l([24,-9],[14,-4])}else{l([21,-8],[13,0]);l([38,-5],[28,-3]);l([39,3],[29,3]);l([36,10],[27,8])}})}
function sleeve(S,E,W,o){const {w=[30,34,40],col,pat,band=1,inner='#c8412a',cuff=1}=o;const nrm=(a,b)=>{const d=Math.hypot(b[0]-a[0],b[1]-a[1])||1;return[-(b[1]-a[1])/d,(b[0]-a[0])/d]};
  const n0=nrm(S,E),n2=nrm(E,W),n1_=[(n0[0]+n2[0])/2,(n0[1]+n2[1])/2],sg=o.flip?-1:1;const A=(p,n,k)=>[p[0]+n[0]*k,p[1]+n[1]*k];
  const M=[(E[0]+W[0])/2,(E[1]+W[1])/2],bk=[W[0]-(W[0]-E[0])*.10,W[1]-(W[1]-E[1])*.10];
  if(cuff)paint([A(W,n2,-w[2]*.42),A(W,n2,w[2]*.95*sg),A(bk,n2,w[2]*.8*sg),A(bk,n2,-w[2]*.42)],inner,{line:2,wear:.2});
  const q=[A(S,n0,-w[0]),A(E,n1_,-w[1]*(sg>0?.8:1.1)),A(M,n2,-w[2]*(sg>0?.55:.9)),A(W,n2,-w[2]*(sg>0?.45:1)),A(W,n2,w[2]*(sg>0?1:.45)),A(M,n2,w[2]*(sg>0?.9:.55)),A(E,n1_,w[1]*(sg>0?1.1:.8)),A(S,n0,w[0])];
  paint(q,col,{pat:mix(pat||(()=>{}),()=>{const f=shade(col,.42);for(let i=0;i<5;i++){const k=lerp(-.7,.8,i/4);ink([A(E,n1_,w[1]*k*.6),A(M,n2,w[2]*k*.7),A(W,n2,w[2]*k*.8)],{w:2.1,col:f})}for(let i=0;i<3;i++){const k=lerp(-.5,.8,i/2);ink([A(E,n1_,w[1]*k),A([(S[0]+E[0])/2,(S[1]+E[1])/2],n0,w[0]*k*.5)],{w:1.9,col:f})}}),line:3.2});
  if(cuff){const e=[W[0]-(W[0]-E[0])*.17,W[1]-(W[1]-E[1])*.17],a=sg>0?-.45:-1,b=sg>0?1:.45;paint([A(W,n2,w[2]*a),A(W,n2,w[2]*b),A(e,n2,w[2]*b),A(e,n2,w[2]*a)],'#c99a3e',{gold:true,smooth:false,line:2,pat:()=>{for(let k=a;k<b;k+=.18)ink([A(W,n2,w[2]*k),A(e,n2,w[2]*(k+.09))],{w:1.7,col:'#4a2410',smooth:false,taper:0})}})}
  if(band){const t0=.34,t1=.66,P=t=>[lerp(S[0],E[0],t),lerp(S[1],E[1],t)],wd=w[0]*1.06;paint([A(P(t0),n0,-wd),A(P(t0),n0,wd),A(P(t1),n0,wd*1.02),A(P(t1),n0,-wd*1.02)],'#c99a3e',{gold:true,smooth:false,line:2.4,pat:()=>{for(let i=0;i<5;i++){const k=lerp(-.82,.82,i/4);ink([A(P(t0+.07),n0,wd*k),A(P(t1-.07),n0,wd*k)],{w:2.6,col:'#2a140a',taper:0,smooth:false});ink([A(P(t0+.09+(i%2)*.12),n0,wd*(k-.18)),A(P(t0+.09+(i%2)*.12),n0,wd*(k+.18))],{w:2.4,col:'#2a140a',taper:0,smooth:false})}}})}}
