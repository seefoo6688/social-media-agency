"""python joints.py <page.html> <joints.json out>   records every joint 240x a second and says where movement is not smooth"""
import sys,json,numpy as np
from playwright.sync_api import sync_playwright as P
with P() as p:
    b=p.chromium.launch();g=b.new_page();g.on('pageerror',lambda e:print('ERR',e));d,n=sys.argv[1].rsplit('/',1);g.route('http://film.test/**',lambda r:r.fulfill(path=d+'/'+r.request.url.split('film.test/')[1]));g.goto('http://film.test/'+n);g.wait_for_function('window.done',timeout=12000)
    r=g.evaluate("""()=>{const o={};for(const k in J)o[k]=[];o.tipx=[];o.tipy=[];o.hand=[];for(let i=0;i<2880;i++){step();for(const k in J)o[k].push(J[k].x);o.tipx.push(tip[0]);o.tipy.push(tip[1])}return o}""");b.close()
json.dump(r,open(sys.argv[2],'w'))
print('joint      range  peak speed  reversals/s by second 0..9')
for k,v in r.items():
    if not v: continue
    a=np.array(v);v1=np.gradient(a)*240;rng=np.ptp(a);sg=np.sign(np.where(abs(v1)<.03*abs(v1).max(),0,v1));t=[i for i in range(1,len(sg)) if sg[i] and sg[i]!=next((s for s in sg[i-1::-1] if s),sg[i])]
    print(f'{k:7} {rng:8.1f} {abs(v1).max():9.0f}   ',np.histogram(np.array(t)/240,range(13))[0])
