import urllib.request,json,os,re,concurrent.futures as c
FAM='cairo tajawal almarai changa elmessiri lalezar rakkas arefruqaa marhey readexpro ibmplexsansarabic markazitext lemonada gulzar alexandria kufam scheherazadenew vazirmatn reemkufi amiri notonaskharabic notokufiarabic blaka handjet'.split()
import time
def G(u):
    for k in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'kit/1.0'}),timeout=25).read()
        except Exception:
            if k==4: raise
            time.sleep(1+k)
def ls(f):
    try: return [x for x in json.loads(G('https://api.github.com/repos/google/fonts/contents/ofl/'+f)) if re.search(r'\.ttf$|^OFL\.txt$',x['name'])]
    except Exception as e: print('no',f,repr(e)[:60]); return []
with c.ThreadPoolExecutor(6) as p: jobs=[x for l in p.map(ls,FAM) for x in l]
def get(x):
    p='fonts/'+x['path'][4:]; os.makedirs(os.path.dirname(p),exist_ok=True); b=G('https://raw.githubusercontent.com/google/fonts/main/'+urllib.request.quote(x['path'])); open(p,'wb').write(b); return len(b)==x['size'],len(b)
with c.ThreadPoolExecutor(6) as p: r=list(p.map(get,jobs))
print('files',len(r),'complete',sum(a for a,_ in r),'MB',round(sum(b for _,b in r)/1e6,1),'families',len(os.listdir('fonts')),'missing',[f for f in FAM if not os.path.isdir('fonts/'+f)],'no licence',[f for f in os.listdir('fonts') if not os.path.exists(f'fonts/{f}/OFL.txt')])
