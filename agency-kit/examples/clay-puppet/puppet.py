"""python puppet.py <folder> [seconds] [frame,frame,...]   film in four parts at once, or a few stills"""
import sys,subprocess,json,time
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright as P
S=sys.argv[1];n=int(float(sys.argv[2] if len(sys.argv)>2 else 10)*30);only=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
def run(k):
    a,z=(0,n) if only else (n*k//4,n*(k+1)//4)
    with P() as p:
        b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1350});g.on('pageerror',lambda e:print('ERR',e));g.goto('file:///'+S+'/puppet.html');g.wait_for_function('window.done',timeout=30000)
        f=None if only else subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',f'{S}/part{k}.mp4'],stdin=subprocess.PIPE)
        g.evaluate(f'for(let i=0;i<{a};i++)skip()')
        for i in range(a,z):
            if only and i not in only: g.evaluate('skip()');continue
            g.evaluate('next()');j=g.screenshot(type='jpeg',quality=95)
            if only: open(f'{S}/s{i:03}.jpg','wb').write(j)
            else: f.stdin.write(j)
        if f: f.stdin.close();f.wait()
        r=g.evaluate('info()');b.close();return r
t=time.time()
if only: r=run(0)
else:
    with ThreadPoolExecutor(4) as e: r=list(e.map(run,range(4)))[-1]
    open(S+'/parts.txt','w').write(''.join(f"file 'part{k}.mp4'\n" for k in range(4)));subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',S+'/parts.txt','-c','copy',S+'/puppet.mp4'],check=True)
json.dump(r,open(S+'/cues.json','w'));print(round(time.time()-t,1),'s',r['tip'],r['fish'],[c for c in r['cues'] if c[0]!='drop'],len(r['cues']))
