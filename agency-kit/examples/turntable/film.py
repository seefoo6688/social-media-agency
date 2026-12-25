import sys,time,os
from playwright.sync_api import sync_playwright as P
from PIL import Image
S=sys.argv[1]; open(S+'/built.html','w',encoding='utf-8').write(open(S+'/view.html',encoding='utf-8').read().replace('__D__',open(S+'/d.json').read()))
os.makedirs(S+'/fr',exist_ok=True)
with P() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--ignore-gpu-blocklist','--enable-gpu']); g=b.new_page(viewport={'width':1080,'height':1920}); g.on('pageerror',lambda e:print('ERR',e)); g.goto('file:///'+S+'/built.html'); g.wait_for_function('window.done',timeout=45000)
    w=Image.new('RGB',(540*4,960))
    for i,t in enumerate((0,.11,.27,.62)):
        g.evaluate(f'draw({t})'); g.screenshot(path=S+'/s.png'); w.paste(Image.open(S+'/s.png').convert('RGB').resize((540,960)),(540*i,0))
    w.save(S+'/look.jpg',quality=90)
    if len(sys.argv)>2:
        t0=time.time(); n=150
        for i in range(n): g.evaluate(f'draw({i/n})'); g.screenshot(path=f'{S}/fr/{i:04}.jpg',type='jpeg',quality=95)
        print('150 frames',round(time.time()-t0,1),'s')
    b.close()
