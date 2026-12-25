#!/usr/bin/env python3
"""Official Instagram link: read numbers, publish an approved piece.

Written from Meta's documentation as read on 2026-12-24 (API v27.0) and tested against a pretend server only.
NOT yet tried on a real account. First real use: `whoami`, then `numbers`, then one approved post with the owner present.

The owner writes data/secrets.env by hand, one block per brand:
  [brand name]
  IG_USER_ID=...
  IG_TOKEN=...
  IG_HOST=https://graph.facebook.com      (or https://graph.instagram.com for Instagram Login)
"""
import argparse, configparser, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import core, gates, results

V = 'v27.0'
REEL = ['views', 'viewers', 'reach', 'likes', 'comments', 'shares', 'saved', 'ig_reels_avg_watch_time', 'reels_skip_rate']
FEED = ['views', 'viewers', 'reach', 'likes', 'comments', 'shares', 'saved', 'follows']


class Link:
    def __init__(self, brand):
        c = configparser.ConfigParser(interpolation=None)
        c.optionxform = str
        c.read(core.HOME / 'data' / 'secrets.env', encoding='utf-8')
        if brand not in c or not c[brand].get('IG_TOKEN'):
            raise core.Stop(f'حساب «{brand}» غير مربوط بعد. صاحب الوكالة يكتب المفتاح بنفسه في data/secrets.env.')
        s = c[brand]
        self.user, self.token = s['IG_USER_ID'], s['IG_TOKEN']
        self.host = s.get('IG_HOST', 'https://graph.facebook.com').rstrip('/')
        self.upload = s.get('IG_UPLOAD_HOST', 'https://rupload.facebook.com').rstrip('/')

    def call(self, method, path, **q):
        url = f'{self.host}/{V}/{path}'
        data = urllib.parse.urlencode({k: json.dumps(v) if isinstance(v, (dict, bool)) else v for k, v in q.items() if v is not None})
        if method == 'GET' and data:
            url += '?' + data
        return self.send(urllib.request.Request(url, data.encode() if method == 'POST' else None, {'Authorization': f'Bearer {self.token}'}, method=method))

    def send(self, req):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            try:
                m = json.load(e).get('error', {}).get('message', '')
            except ValueError:
                m = ''
            no = core.Stop(f'إنستغرام رفض الطلب ({e.code}): {m.replace(self.token, "***")}')
            no.refused = 400 <= e.code < 500
            raise no
        except urllib.error.URLError as e:
            raise core.Stop(f'لا يوجد اتصال مع إنستغرام: {e.reason}')

    def wait(self, box, every=60, tries=5):
        for i in range(tries):
            s = self.call('GET', box, fields='status_code').get('status_code')
            if s == 'FINISHED':
                return
            if s in ('ERROR', 'EXPIRED'):
                raise core.Stop(f'إنستغرام لم يقبل الملف: {s}. لم يُنشر شيء.')
            if i < tries - 1:
                time.sleep(every)
        raise core.Stop('الملف ما زال يُعالج عند إنستغرام. لم يُنشر شيء. جرّب بعد دقائق.')


def publish(con, brand, slug, every=60):
    p = core.need_post(con, brand, slug)
    if p['posted_at'] or p['ig_id']:
        raise core.Stop('هذا العمل منشور من قبل.')
    if p['publishing']:
        raise core.Stop('أُرسل من قبل ولم نعرف النتيجة. انظر في الحساب أولاً، حتى لا يُنشر مرتين.')
    why = gates.gate(con, p, 'publish')
    if why:
        raise core.Stop('لا يُنشر:\n- ' + '\n- '.join(why))
    d = core.work_dir(p)
    post = core.read_json(d / 'post.json')
    if str(post.get('on_phone') or '').strip():
        raise core.Stop(f"فيه شيء لا يضاف إلا من الهاتف: {post['on_phone']}. جهّز الحقيبة (kit) وانشره من الهاتف.")
    files = sorted(f for f in (d / 'out').iterdir() if f.is_file())
    if p['kind'] in ('carousel', 'image'):   # what the phone accepts and this road does not
        from check import sh
        wrong = ['أكثر من 10 صور'] if len(files) > 10 else []
        for f in files:
            if f.suffix.lower() not in ('.jpg', '.jpeg'):
                wrong.append(f'{f.name} ليس JPEG')
            elif (m := re.match(r'(\d+) (\d+)', sh('magick', 'identify', '-format', '%w %h', f))) and not .8 <= int(m[1]) / int(m[2]) <= 1.91:
                wrong.append(f'{f.name} أطول أو أعرض من المسموح')
        if wrong:
            raise core.Stop('هذا ننشره من الهاتف بالحقيبة (kit)، لأن النشر الآلي لا يقبله: ' + '، '.join(wrong))
    link = Link(brand)
    caption = post['caption'] + ''.join(['\n\n', ' '.join('#' + t.lstrip('#') for t in post['hashtags'][:5])] if post.get('hashtags') else [])
    ai = True if post.get('ai_label') else None
    left = link.call('GET', f'{link.user}/content_publishing_limit', fields='quota_usage,config')['data'][0]
    if left['quota_usage'] >= left['config']['quota_total']:
        raise core.Stop('وصلنا إلى حد إنستغرام اليومي. ننتظر إلى الغد.')
    urls = post.get('public_urls') or []
    if p['kind'] == 'reel':
        f = next(x for x in files if x.suffix.lower() in ('.mp4', '.mov'))
        if p['trial'] and not urls:
            raise core.Stop('الريل التجريبي يحتاج رابطاً عاماً للفيديو في post.json (public_urls)، لأن الرفع المباشر لا يدعمه. أو انشره من الهاتف.')
        if urls:
            box = link.call('POST', f'{link.user}/media', media_type='REELS', video_url=urls[0], caption=caption, is_ai_generated=ai, trial_params={'graduation_strategy': 'MANUAL'} if p['trial'] else None)['id']
        else:
            box = link.call('POST', f'{link.user}/media', media_type='REELS', upload_type='resumable', caption=caption, is_ai_generated=ai)['id']
            body = f.read_bytes()
            link.send(urllib.request.Request(f'{link.upload}/ig-api-upload/{V}/{box}', body, {'Authorization': f'OAuth {link.token}', 'offset': '0', 'file_size': str(len(body)), 'Content-Type': 'application/octet-stream'}, method='POST'))
    elif p['kind'] in ('carousel', 'image'):
        if len(urls) != len(files):
            raise core.Stop('إنستغرام يسحب الصور من رابط عام، وليس من الجهاز. ضع روابط JPEG بالترتيب في post.json (public_urls)، أو انشر من الهاتف.')
        if p['kind'] == 'image':
            box = link.call('POST', f'{link.user}/media', image_url=urls[0], caption=caption, is_ai_generated=ai)['id']
        else:
            kids = [link.call('POST', f'{link.user}/media', image_url=u, is_carousel_item=True)['id'] for u in urls]
            for k in kids:
                link.wait(k, every)
            box = link.call('POST', f'{link.user}/media', media_type='CAROUSEL', children=','.join(kids), caption=caption, is_ai_generated=ai)['id']
    else:
        raise core.Stop('هذا النوع ننشره من الهاتف الآن.')
    link.wait(box, every)
    con.execute('UPDATE posts SET publishing=? WHERE id=?', (core.now(), p['id']))   # if the line breaks now, nobody sends it again without looking
    con.commit()
    try:
        mid = link.call('POST', f'{link.user}/media_publish', creation_id=box)['id']
    except core.Stop as e:
        if getattr(e, 'refused', False):
            con.execute('UPDATE posts SET publishing=NULL WHERE id=?', (p['id'],))
            con.commit()
        raise
    con.execute('UPDATE posts SET ig_id=?, posted_at=?, publishing=NULL WHERE id=?', (mid, core.now(), p['id']))   # saved before anything else can fail, so it is never posted twice
    con.commit()
    url = link.call('GET', mid, fields='permalink').get('permalink')
    con.execute('UPDATE posts SET url=? WHERE id=?', (url, p['id']))
    con.commit()
    return url


def due(con, brand, every=60):
    """Publish what the owner approved and whose hour has come. Instagram keeps no calendar for us, so somebody must run this."""
    out = []
    for p in gates.planned_works(con, brand):
        late = (datetime.now() - datetime.fromisoformat(p['due'])).total_seconds() / 3600
        if late < 0:
            continue
        if late > core.LATE:
            out.append(f"{p['slug']}: فات موعده ({core.when(p['due'])})، فلم أنشره. يحتاج موعداً جديداً (plan add).")
            continue
        try:
            out.append(f"{p['slug']}: نُشر. {publish(con, brand, p['slug'], every)}")
        except core.Stop as e:   # one that is stopped must not hold the others
            out.append(f"{p['slug']}: لم يُنشر. {e}")
    return out


def numbers(con, brand):
    link, n = Link(brand), 0
    for p in con.execute('SELECT * FROM posts WHERE brand=? AND posted_at IS NOT NULL', (brand,)).fetchall():
        if not p['ig_id'] and p['url']:
            code = p['url'].rstrip('/').split('/')[-1]
            hit = next((m for m in link.call('GET', f'{link.user}/media', fields='id,shortcode', limit=100)['data'] if m.get('shortcode') == code), None)
            if hit:
                con.execute('UPDATE posts SET ig_id=? WHERE id=?', (hit['id'], p['id']))
                p = core.need_post(con, brand, p['slug'])
        if not p['ig_id'] or p['kind'] not in ('reel', 'image', 'carousel'):
            continue
        want = REEL if p['kind'] == 'reel' else FEED
        try:
            r = link.call('GET', f"{p['ig_id']}/insights", metric=','.join(want))['data']
        except core.Stop:   # some logins do not offer `viewers`, and one refused name refuses them all
            r = link.call('GET', f"{p['ig_id']}/insights", metric=','.join(k for k in want if k != 'viewers'))['data']
        g = {m['name']: m['values'][0]['value'] for m in r if m.get('values')}
        watch, skip = g.get('ig_reels_avg_watch_time'), g.get('reels_skip_rate')
        if watch and watch > 4 * (p['length_s'] or 180):   # the documentation does not state the unit; seconds can never be this large
            watch /= 1000
        if skip and skip > 1:
            skip /= 100
        results.save_reading(con, p, {'views': g.get('views'), 'viewers': g.get('viewers') or g.get('reach'), 'likes': g.get('likes'), 'comments': g.get('comments'), 'shares': g.get('shares'), 'saves': g.get('saved'), 'avg_watch_s': watch, 'skip_rate': skip, 'follows': g.get('follows')}, source='إنستغرام')
        n += 1
    f = link.call('GET', link.user, fields='followers_count').get('followers_count')
    if f is not None and not core.one(con, "SELECT 1 FROM account WHERE brand=? AND source='إنستغرام' AND substr(at,1,10)=?", brand, core.now()[:10]):
        core.put(con, 'account', brand=brand, at=core.now(), followers=f, source='إنستغرام')   # one a day is enough
    return n


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='الربط الرسمي مع إنستغرام')
    ap.add_argument('do', choices=['whoami', 'numbers', 'publish', 'due'])
    ap.add_argument('brand')
    ap.add_argument('work', nargs='?')
    a, con = ap.parse_args(argv), core.db()
    try:
        core.need_brand(con, a.brand)
        if a.do == 'whoami':
            k = Link(a.brand)
            print(json.dumps(k.call('GET', k.user, fields='username,followers_count,media_count'), ensure_ascii=False))
        elif a.do == 'due':
            print('\n'.join(due(con, a.brand)) or 'لا شيء حان موعده.')
        elif a.do == 'numbers':
            print(f'حُفظت أرقام {numbers(con, a.brand)} منشور.')
        else:
            print('نُشر:', publish(con, a.brand, a.work))
    except core.Stop as e:
        print(e, file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()
