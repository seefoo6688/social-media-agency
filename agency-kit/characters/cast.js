// The cast. A character is data: change a colour, a hat or a face number and it is a new person on the same skeleton.
const collar=(col,gold)=>(J,up,nk,b)=>paint([up([-20,nk-4]),up([-11,nk+20*b]),up([1,nk+46*b]),up([13,nk+20*b]),up([20,nk-4]),up([31,nk+4]),up([17,nk+36*b]),up([1,nk+66*b]),up([-15,nk+36*b]),up([-31,nk+4])],col,{gold,line:2.1,wear:.2,pat:gold?knots('#3a1c0c',14,1.5):null});
const shirtFront=(col,btn='#f3ead4')=>(J,up,nk,b)=>{paint([up([-15,nk-6]),up([1,nk+22*b]),up([16,nk-6])],WHO.skin,{smooth:false,line:0,wear:0});for(const s of[-1,1])paint([up([s*1,nk+24*b]),up([s*18,nk-7]),up([s*35,nk+6*b]),up([s*27,nk+31*b]),up([s*13,nk+38*b])],shade2(col,1.18),{smooth:false,line:2.3,wear:0});ink([up([1,nk+30*b]),up([2,nk+130*b]),up([1,nk+250*b])],{w:2.3,col:shade(col,.42)});for(let i=0;i<4;i++){const p=up([7,nk+(58+i*48)*b]);c.fillStyle=btn;c.beginPath();c.arc(p[0],p[1],3.6*b,0,7);c.fill()}};
const tee=(col)=>(J,up,nk,b)=>{ink([up([-20,nk-5]),up([-10,nk+11*b]),up([1,nk+16*b]),up([12,nk+11*b]),up([21,nk-5])],{w:7,col,taper:0});ink([up([-21,nk+4*b]),up([-12,nk+16*b]),up([1,nk+21*b]),up([14,nk+16*b]),up([22,nk+4*b])],{w:1.8,taper:.3})};
const CAST={
  caliph:{name:'الخليفة',halo:1,kind:'robe',top:{col:'#a32a22',pat:scroll('#6d1512',34,2),seed:11},cloak:{col:'#17131a',pat:scroll('#8a6428',34,1.7),seed:12},sleeve:{col:'#17131a',pat:scroll('#8a6428',34,1.7),seed:12},trim:1,belt:'#e6d9b8',cuff:'gold',band:1,front:collar('#c99a3e',true),face:{hat:'turban',col:'#f0e8d4',cap:'#2f4a35',beard:'full',long:1.05}},
  vizier:{name:'الوزير',kind:'robe',body:{belly:9,sh:1.04},top:{col:'#6f93b5',pat:marble('#3b5f86',10),seed:21},trim:1,cuff:'gold',band:1,front:collar('#c99a3e',true),face:{hat:'turban',col:'#c07a28',beard:'full',long:.75,fw:1.08,jaw:1.12}},
  scholar:{name:'العالِم',kind:'robe',body:{sh:.92},top:{col:'#7b4a44',pat:scroll('#4f2a28',32,1.9),seed:31},trim:1,cuff:'gold',band:1,front:collar('#c99a3e',true),face:{hat:'turban',col:'#ece4d0',beard:'full',beardCol:'grey',hairCol:'grey',age:1,long:1.15,fw:.95,jaw:.9,hook:1.6,nl:1.12}},
  mason:{name:'البنّاء',kind:'tunic',top:{col:'#c8412a',seed:41},wide:0,w2:16,belt:'#ece4d0',front:collar('#e9c98a',false),face:{hat:'wrap',col:'#5f8fb8',beard:'short',long:1,skin:'#c98f5e'}},
  porter:{name:'العامل',kind:'tunic',body:{sh:1.06},top:{col:'#38502f',pat:dots('#c9c07a',26,2),seed:51},wide:0,w2:16,belt:'#ece4d0',front:collar('#c9c07a',false),face:{hat:'wrap',col:'#ece4d0',beard:'none',must:true,skin:'#b57a4c',jaw:1.08}},
  lady:{name:'سيدة بغدادية',kind:'robe',body:{sh:.86,b:.95},top:{col:'#3f7b78',pat:scroll('#1f4d4c',30,1.9),seed:61},trim:1,cuff:'gold',lining:'#e6d9b8',front:collar('#c99a3e',true),face:{hat:'hijab',col:'#a32a22',brow:3,arch:1.4,bi:-4.5,lip:1.25,lash:1,jaw:.86,es:1.06,nw:.85,hook:0,nl:.9}},
  grandpa:{name:'الجد',kind:'robe',body:{sh:.96},top:{col:'#efe6d2',seed:71},cloak:{col:'#5a3a26',pat:scroll('#8a6428',34,1.5),seed:72},sleeve:{col:'#5a3a26',pat:scroll('#8a6428',34,1.5),seed:72},cuff:'gold',lining:'#efe6d2',shoe:'#4a2c18',front:collar('#efe6d2',false),face:{hat:'shemagh',col:'#f0e8d4',beard:'full',beardCol:'white',hairCol:'white',long:.7,age:1,hook:1.5}},
  father:{name:'الأب',kind:'shirt',top:{col:'#5f8fb8',seed:81},legs:{col:'#2b2f45',seed:82,wear:.2},wide:0,w2:17,cuff:'#dfe8ee',shoe:'#3a2418',front:shirtFront('#5f8fb8'),face:{hair:'short',beard:'stub',must:true,brow:4.6}},
  mother:{name:'الأم',kind:'robe',body:{sh:.86,b:.95},top:{col:'#7b3f58',seed:91},wide:0,w2:20,cuff:'#d9a9a0',front:collar('#d9a9a0',false),face:{hat:'hijab',col:'#d8b98c',brow:3,arch:1.4,bi:-4.5,lip:1.2,lash:1,jaw:.86,es:1.06,nw:.85,hook:0,nl:.9}},
  boy:{name:'الطفل',kind:'shirt',body:{b:.62,sh:.98,head:.93},top:{col:'#2f8a50',seed:101},legs:{col:'#e9dfc8',seed:102,wear:.1},wide:0,w2:17,short:1,shoe:'#c8412a',sole:'#f3ead4',front:tee('#f3ead4'),face:{kid:1,hair:'kid',es:1.22,ey:-1,chin:.86,jaw:.92,fw:1.04,nl:.62,hook:-1.5,nw:.85,brow:2.8,bi:-4,mw:.86,blush:.5,gap:1}},
  girl:{name:'الطفلة',kind:'tunic',body:{b:.60,sh:.92,head:.93},top:{col:'#d8a23a',pat:dots('#fff0c8',24,2),seed:111},wide:0,w2:16,hem:70,shoe:'#a32a22',front:tee('#f3ead4'),face:{kid:1,hair:'long',hairCol:'brown',es:1.24,ey:-1,chin:.84,jaw:.88,fw:1.03,nl:.6,hook:-1.5,nw:.8,brow:2.6,arch:1,bi:-4,mw:.86,lash:1,blush:.5,gap:1}},
  youth:{name:'الشاب',kind:'shirt',body:{sh:1.02},top:{col:'#e9e2d2',seed:121},legs:{col:'#3b5677',seed:122,wear:.2},wide:0,w2:17,short:1,shoe:'#f3ead4',sole:'#c8412a',front:tee('#c8412a'),face:{hair:'curly',beard:'short',long:1,skin:'#d6a273'}},
};
// poses are data too: any character can take any pose, and two poses can be blended for motion
const POSES={
  stand:{},
  point:{n:{a:112,r:.9},f:{a:-12,r:.97,hand:'point'},head:{look:[.6,0]}},
  pointUp:{n:{a:104,r:.93},f:{a:-52,r:.95,hand:'point'},head:{yaw:30,pitch:17,look:[.5,-.8],ex:'smile'}},
  welcome:{n:{a:172,r:.86,hand:'open',turn:-20},f:{a:12,r:.86,hand:'open',turn:-16},head:{yaw:8,ex:'smile'}},
  heart:{n:{xy:[2,140],hand:'rest',turn:-6},f:{a:84,r:.98},head:{yaw:22,ex:'smile',pitch:-4}},
  amazed:{n:{a:200,r:.62,hand:'open',turn:-50},f:{a:-34,r:.62,hand:'open',turn:-34},lean:-5,head:{ex:'amazed',look:[.6,.2]}},
  think:{n:{xy:[34,214],len:.92,hand:'rest',front:true},f:{xy:[0,114],len:.84,hand:'relax',turn:34,front:true},head:{ex:'think',look:[.5,-.7],roll:4}},
  walk:{n:{a:110,r:.975},f:{a:70,r:.955,bend:1},stance:[62,-58],lift:[0,16],roll:[-6,30],hip:[0,5],lean:3,head:{}},
  carry:{item:'basket',n:{xy:[-66,-66],hand:'open',turn:-18},f:{xy:[72,-66],hand:'open',turn:18},stance:[56,-54],lift:[0,16],roll:[-6,30],hip:[0,6],head:{yaw:30}},
  talk:{n:{a:96,r:.95},f:{a:14,r:.68,hand:'open',turn:-24,front:true},head:{ex:'talk',yaw:26}},
};
