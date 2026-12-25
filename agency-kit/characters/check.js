// node check.js : every character in every pose, measured. No picture needed.
const fs=require('fs'),vm=require('vm');const src=['pen','face','rig','cast'].map(f=>fs.readFileSync(__dirname+'/'+f+'.js','utf8')).join('\n');
const x={Math,console,Object,Array,parseInt,Float32Array,document:{}};vm.createContext(x);vm.runInContext(src+';this.G={solve,CAST,POSES,V,mixPose}',x);const{solve,CAST,POSES,V,mixPose}=x.G;
let n=0,bad=[];const chk=(id,who,p)=>{const J=solve(who,p),b=J.b,B=J.B;n++;for(const k of['n','f']){const a=J[k],l=a.len||1,u=V.dist(a.S,a.E),w=V.dist(a.E,a.W);if(Math.abs(u-112*b*B.arm*l)>.5||Math.abs(w-100*b*B.arm*l)>.5)bad.push(id+' arm length '+k);
  const c=((a.S[0]-a.E[0])*(a.W[0]-a.E[0])+(a.S[1]-a.E[1])*(a.W[1]-a.E[1]))/(u*w),g=Math.acos(Math.max(-1,Math.min(1,c)))*57.3;if(g<29)bad.push(id+' elbow '+k+' '+g.toFixed(0));if(a.miss>16*b)bad.push(id+' hand misses target '+k+' '+a.miss.toFixed(0))}
  for(const k of['ln','lf']){const l=J[k],t=V.dist(l.H,l.K),s=V.dist(l.K,l.A);if(Math.abs(t-126*b)>.6||Math.abs(s-122*b)>.6)bad.push(id+' leg length '+k);if(l.A[1]>J.floor-13)bad.push(id+' foot under the floor '+k)}
  if([J.n.S,J.n.W,J.headAt].flat().some(v=>!isFinite(v)))bad.push(id+' not a number')};
for(const[c,w]of Object.entries(CAST)){for(const[p,q]of Object.entries(POSES))chk(c+'/'+p,w,q);const P=Object.keys(POSES);for(let i=0;i<P.length;i++)for(const t of[.25,.5,.75])chk(c+'/'+P[i]+'>'+P[(i+1)%P.length]+'@'+t,w,mixPose(w,POSES[P[i]],POSES[P[(i+1)%P.length]],t))}
console.log(n+' checks, '+bad.length+' problems');bad.slice(0,20).forEach(b=>console.log(' -',b));
