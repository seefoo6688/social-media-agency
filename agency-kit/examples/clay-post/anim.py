import sys,os,subprocess,base64
from playwright.sync_api import sync_playwright as P
from PIL import Image
S=sys.argv[1];open(S+'/anim2.html','w',encoding='utf-8').write(open(S+'/anim.html',encoding='utf-8').read().replace('__POSE__',open(S+'/pose.json').read()))
n=int(8.5*30)
with P() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1350});g.on('pageerror',lambda e:print('ERR',e));g.goto('file:///'+S+'/anim2.html');g.wait_for_function('window.done',timeout=20000)
    f=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',S+'/anim.mp4'],stdin=subprocess.PIPE)
    for i in range(n): g.evaluate(f'draw({i/30})');f.stdin.write(g.screenshot(type='jpeg',quality=94))
    f.stdin.close();f.wait();b.close()
