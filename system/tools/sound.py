"""Real recordings from Openverse (Freesound, Wikimedia), CC0 only: free for paid work, no name needed, no key.
python tools/sound.py find "water plop" "fish splash" ...            what exists: number, seconds, title
python tools/sound.py get <id> [<id> ...] --out <work>/project/sound  saves the files and writes each one's licence in the work's media.csv
"""
import argparse, csv, json, re, sys, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

API = 'https://api.openverse.org/v1/audio/'
KINDS = {b'ID3': '.mp3', b'\xff\xfb': '.mp3', b'\xff\xf3': '.mp3', b'\xff\xf2': '.mp3', b'RIFF': '.wav', b'OggS': '.ogg', b'fLaC': '.flac'}


def ask(url, limit=60_000_000):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'media-search/1.0'}), timeout=60) as r:
        return r.read(limit)


def find(q):
    try:
        r = json.loads(ask(API + '?' + urllib.parse.urlencode({'q': q, 'license': 'cc0', 'page_size': 12})))
    except (urllib.error.URLError, OSError, ValueError) as e:
        return f'## {q}: لم يصل جواب ({e})'
    return '\n'.join([f"## {q} ({r['result_count']})"] + [f"{x['id']}  {(x.get('duration') or 0) / 1000:6.1f}s  {x['title'][:60]}" for x in r['results']])


def get(i, out):
    x = json.loads(ask(API + urllib.parse.quote(i) + '/'))
    if x['license'] != 'cc0':
        raise ValueError(f"رخصته {x['license']} وليست CC0")
    b = ask(x['url'])
    kind = next((k for m, k in KINDS.items() if b.startswith(m)), None)
    if not kind:
        raise ValueError('ليس ملف صوت')
    f = out / (re.sub(r'[^a-z0-9]+', '-', re.sub(r'\.(wav|mp3|aiff?|m4a)$', '', x['title'].lower())).strip('-')[:40] + '-' + i[:6] + kind)
    f.write_bytes(b)
    return f, x


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest='do', required=True)
    a = s.add_parser('find'); a.add_argument('q', nargs='+')
    a = s.add_parser('get'); a.add_argument('id', nargs='+'); a.add_argument('--out', required=True, type=Path)
    a = p.parse_args()
    if a.do == 'find':
        with ThreadPoolExecutor(3) as t:
            print('\n'.join(t.map(find, a.q)))
        return
    a.out.mkdir(parents=True, exist_ok=True)
    work = next((d for d in a.out.resolve().parents if (d / 'post.json').exists()), a.out)
    bad = 0
    for i in a.id:
        try:
            f, x = get(i, a.out)
        except (urllib.error.URLError, OSError, ValueError, KeyError) as e:
            print(f'{i}: لم يُحفظ ({e})'); bad = 1; continue
        m = work / 'media.csv'; new = not m.exists() or not m.stat().st_size
        with m.open('a', encoding='utf-8-sig' if new else 'utf-8', newline='') as h:
            w = csv.writer(h)
            if new:
                w.writerow(['file', 'source', 'licence', 'owner'])
            w.writerow([f.name, x.get('foreign_landing_url') or x['url'], 'CC0', x.get('creator') or ''])
        print(f'{f.as_posix()}  {f.stat().st_size // 1024} KB')
    sys.exit(bad)


if __name__ == '__main__':
    main()
