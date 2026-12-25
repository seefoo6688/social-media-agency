import urllib.request,json,hashlib,sys,concurrent.futures as c
def J(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'kit/1.0'}),timeout=20).read())
def one(l):
    n,r=l.split(); a=next(y for x in J(f'https://api.github.com/repos/{r}/releases?per_page=30') for y in x['assets'] if y['name']==n)
    h=hashlib.sha256(); s=0
    with urllib.request.urlopen(urllib.request.Request(a['browser_download_url'],headers={'User-Agent':'kit/1.0'}),timeout=30) as q,open(n,'wb') as f:
        while b:=q.read(1<<20): f.write(b); h.update(b); s+=len(b)
    d=(a.get('digest') or '').replace('sha256:',''); return n,s==a['size'],'sha ok' if d==h.hexdigest() else ('no published sha' if not d else 'SHA MISMATCH'),h.hexdigest(),a['browser_download_url']
with c.ThreadPoolExecutor(5) as p, open('manifest.txt','a',encoding='utf-8') as m:
    for r in p.map(one,open('urls.txt').read().split('\n')[:-1]): print(*r[:3]); m.write('\t'.join(map(str,r))+'\n')
