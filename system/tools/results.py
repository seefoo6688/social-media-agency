"""What the numbers say: readings, strength against our own usual, luck, advice, lessons."""
import random
from collections import Counter
from datetime import datetime
from statistics import mean, median

import core
import formulas as F
from core import LOOK, Stop, brand_dir, now, one, put

POINTS = {'24h': (24, 16, 48), '7d': (168, 120, 264)}


def final_point(kind):
    """When a piece is judged: a story is gone after a day."""
    return '24h' if kind == 'story' else '7d'


NUM = ['views', 'viewers', 'likes', 'comments', 'shares', 'saves', 'skip_rate', 'avg_watch_s', 'follows', 'messages', 'orders', 'replies', 'last_views']


def reading(con, post_id, point='7d'):
    """The reading nearest to the checkpoint, so posts are compared at the same age.
    What it does not hold (orders, messages) is taken from the next nearest: Instagram and the owner report separately."""
    p = one(con, 'SELECT kind FROM posts WHERE id=?', post_id)
    target, low, high = POINTS['24h' if p and final_point(p['kind']) == '24h' else point]
    # a reading taken before the ad started is still organic, so it is preferred
    ms = con.execute('SELECT m.*, COALESCE(m.read_at>=p.paid_at, 0) AS bought FROM metrics m JOIN posts p ON p.id=m.post_id WHERE m.post_id=? AND m.age_h BETWEEN ? AND ? ORDER BY m.views IS NULL, bought, ABS(m.age_h-?)', (post_id, low, high, target)).fetchall()
    if not ms:
        return None
    m = dict(ms[0])
    for x in ms[1:]:
        if x['bought'] == m['bought']:
            m.update({k: x[k] for k in NUM if m[k] is None and x[k] is not None})
    m.pop('bought')
    return m


def save_reading(con, p, vals, read_at=None, source='يدوي'):
    if not p['posted_at']:
        raise Stop(f"«{p['slug']}» لم يُنشر بعد.")
    t = read_at or now()
    age = (datetime.fromisoformat(t) - datetime.fromisoformat(p['posted_at'])).total_seconds() / 3600
    if age < 0:
        raise Stop('وقت القراءة قبل وقت النشر.')
    vals = {k: v for k, v in vals.items() if k in NUM and v not in (None, '')}
    if any(float(v) < 0 for v in vals.values()):
        raise Stop('الرقم لا يكون سالباً.')
    if vals.get('skip_rate', 0) >= 1:   # the phone shows 35%, we keep 0.35
        vals['skip_rate'] /= 100
    return put(con, 'metrics', brand=p['brand'], post_id=p['id'], read_at=t, age_h=round(age, 1), source=source, saved_at=datetime.now().isoformat(), **vals)


SIGNS = {'views': 'المشاهدة', 'open': 'البقاء بعد أول 3 ثوانٍ', 'stay': 'كم شاهدوا منه', 'send': 'الإرسال', 'save': 'الحفظ', 'reply': 'الردود على الستوري', 'message': 'الرسائل', 'order': 'الطلبات'}


def sign(r, by):
    """One sign of a post, for each person who saw it. None means we do not know, which is not zero."""
    people = r['viewers'] or r['views']
    over = lambda x: None if x is None or not people or not 0 <= x <= people else x / people   # an impossible number teaches nothing
    return {'views': lambda: r['views'], 'open': lambda: None if r['skip_rate'] is None else 1 - r['skip_rate'], 'send': lambda: over(r['shares']), 'save': lambda: over(r['saves']), 'reply': lambda: over(r['replies']),
            'stay': lambda: (r['last_views'] / r['views'] if r['last_views'] is not None and r['views'] else None) if r['kind'] == 'story' else r['avg_watch_s'] / r['length_s'] if r['avg_watch_s'] and r['length_s'] else None, 'message': lambda: over(r['messages']), 'order': lambda: over(r['orders'])}[by]()


def scored(con, brand, point='7d'):
    """Every published post with how many times the usual it reached."""
    rows = []
    for p in con.execute('SELECT * FROM posts WHERE brand=? AND posted_at IS NOT NULL ORDER BY posted_at', (brand,)):
        m = reading(con, p['id'], point)
        if m and m['views'] is not None:
            rows.append({**dict(p), **{k: m[k] for k in m.keys() if k not in ('id', 'brand', 'post_id')}})
            rows[-1]['paid'] = int(m['read_at'] >= p['paid_at']) if p['paid_at'] else p['paid']   # numbers bought with an ad are not organic
    for i, r in enumerate(rows):
        same = lambda x: x is not r and x['kind'] == r['kind'] and x['trial'] == r['trial'] and not x['paid']
        before = [x['views'] for x in rows[:i] if same(x)]
        pool = before if len(before) >= 5 else [x['views'] for x in rows if same(x)]
        r['strength'], r['compared'] = F.strength(r['views'], pool) if len(pool) >= 4 else None, min(len(pool), 20)   # fewer than 5 posts have no usual
        r |= {k: sign(r, k) for k in ('send', 'save', 'stay', 'reply')}
        t = datetime.fromisoformat(r['posted_at'])
        r['hour'] = f'{t.hour // 3 * 3:02d}-{t.hour // 3 * 3 + 3:02d}'
        r['length'] = None if not r['length_s'] else '0-15' if r['length_s'] <= 15 else '16-45' if r['length_s'] <= 45 else '46-90' if r['length_s'] <= 90 else '91+'
    return rows


def rescore(rows, by):
    """The same posts, with `strength` meaning times the usual in another sign than views."""
    vals, out = [(r, sign(r, by)) for r in rows], []
    like = lambda r: (r['kind'], r['trial'], bool(r['viewers']))   # divided by people or by views: two different numbers
    for r, v in vals:
        pool = [x for o, x in vals if x is not None and like(o) == like(r)]
        # few posts sell, so their middle is zero and the usual is the average of all, this one included: the only seller must not vanish
        base = None if len(pool) < 5 else mean(pool) if by in ('message', 'order') else median(pool)
        if v is not None and base:
            out.append({**r, 'strength': v / base})
    return out


def luck(rows, out, tries=600, mid=median):
    """How often does chance alone make a winner this big? Deal the same results to the posts at random, and keep the best value each time."""
    val, groups = [r['strength'] for r in rows], {}
    for v in out:
        if v['posts'] >= 3:
            groups[(v['what'], v['value'])] = [i for i, r in enumerate(rows) if r[v['what']] == v['value']]
    if not groups:
        return
    rnd, best = random.Random(1), []
    for _ in range(tries):
        x = rnd.sample(val, len(val))
        best.append(max(F.fair(mid([x[i] for i in g]), len(g)) for g in groups.values()))
    for v in out:
        if v['posts'] >= 3:
            v['luck'] = round(100 * sum(b >= v['fair'] for b in best) / tries)
            if v['fair'] > 1 and v['luck'] > 20:
                v['trust'] = 'ضعيفة'
            elif v['fair'] > 1 and v['luck'] > 5 and v['trust'] == 'جيدة':
                v['trust'] = 'متوسطة'


def advise(con, brand, point='7d', by='views'):
    """What the numbers say about each choice we made, and what might be fooling us."""
    rows, mid = [r for r in scored(con, brand, point) if not r['paid'] and r['strength'] is not None], mean if by in ('message', 'order') else median
    known = sum(sign(r, by) is not None for r in rows)
    if by != 'views':
        rows = rescore(rows, by)
    dims, out = ['style'] + LOOK + ['length', 'hour'], []
    sends = lambda g: [r['send'] for r in g if r['send'] is not None]
    usual_send = median(sends(rows)) if sends(rows) else 0
    for d in dims:
        for val in sorted({r[d] for r in rows if r[d]}):
            g, rest = [r for r in rows if r[d] == val], [r for r in rows if r[d] != val]
            if not rest:
                continue
            s, n = mid([r['strength'] for r in g]), len(g)
            mixed = []
            for o in dims:
                if o == d:
                    continue
                top = Counter(r[o] for r in g if r[o]).most_common(1)
                if top and n > 1 and top[0][1] / n >= .6 and sum(r[o] == top[0][0] for r in rest) / len(rest) < .4:
                    # the same comparison with that other thing taken away: does the effect stay?
                    a, b = [r['strength'] for r in g if r[o] != top[0][0]], [r['strength'] for r in rest if r[o] != top[0][0]]
                    mixed.append({'what': o, 'value': top[0][0], 'in': f'{top[0][1]}/{n}', 'without_it': round(mid(a), 2) if a else None,
                                  'without_it_posts': len(a), 'others_without_it': round(mid(b), 2) if b else None})
            above = sum(r['strength'] > 1 for r in g)
            out.append({'what': d, 'value': val, 'posts': n, 'times_usual': round(s, 2), 'fair': round(F.fair(s, n), 2), 'above_usual': f'{above}/{n}',
                        'sends_vs_usual': round(median(sends(g)) / usual_send, 2) if usual_send and sends(g) else None,
                        'orders': sum(r['orders'] or 0 for r in g) if any(r['orders'] is not None for r in g) else None, 'might_be': mixed,
                        'trust': 'إحساس فقط' if n < 3 else 'ضعيفة' if n < 6 or mixed else 'متوسطة' if n < 12 or above / n < .7 else 'جيدة'})
    luck(rows, out, mid=mid)
    out.sort(key=lambda x: (x['posts'] < 3, -x['fair']))
    return {'brand': brand, 'known': known, 'posts': len(rows), 'read_at': point, 'compared_values': len(out), 'values': out}


def gaps(con, brand):
    """What is missing or impossible in the numbers, said before anyone explains them."""
    out, ps = [], con.execute('SELECT * FROM posts WHERE brand=? AND posted_at IS NOT NULL ORDER BY posted_at', (brand,)).fetchall()
    names = lambda x: '، '.join(x[:6]) + (f' و{len(x) - 6} غيرها' if len(x) > 6 else '')
    age = lambda p: (datetime.fromisoformat(now()) - datetime.fromisoformat(p['posted_at'])).total_seconds() / 3600
    say = lambda t, x: x and out.append(f'- {t}: {names(x)}')
    seen = [(p, reading(con, p['id'])) for p in ps]
    for point, t in (('7d', 'قراءة 7 أيام'), ('24h', 'قراءة الستوري، وهي تختفي بعد يوم')):
        mine = [p for p, m in seen if not m and final_point(p['kind']) == point]
        say(f'حان وقت {t}', [p['slug'] for p in mine if POINTS[point][0 if point == '7d' else 1] <= age(p) <= POINTS[point][2]])
        say(f'فاتت {t}، فلا يدخل في المقارنة', [p['slug'] for p in mine if age(p) > POINTS[point][2]])
    say('له قراءة بلا مشاهدات، فلا يدخل في المقارنة', [p['slug'] for p, m in seen if m and m['views'] is None])
    for k, t in (('orders', 'الطلبات غير مسجلة (لا نعرف، وليست صفراً)'), ('messages', 'الرسائل غير مسجلة (لا نعرف، وليست صفراً)')):
        say(t, [p['slug'] for p, m in seen if m and m[k] is None])
    say('بلا وصف للموضوع أو البداية أو الشكل، فلا نتعلم منه (work look)', [p['slug'] for p in ps if not (p['topic'] and p['opening'] and p['visual_language'])])
    say('بلا طريقة حكي مسجلة، فلا نعرف أي نوع ينجح (work form)', [p['slug'] for p in ps if not p['style']])
    say('بلا توقع مكتوب قبل النشر', [p['slug'] for p in ps if not one(con, 'SELECT 1 FROM predictions WHERE post_id=?', p['id'])])
    say('ممول بلا تاريخ بداية، فتُستبعد كل أرقامه', [p['slug'] for p in ps if p['paid'] and not p['paid_at']])
    for p, m in seen:
        if m:
            big = [k for k in ('viewers', 'likes', 'comments', 'shares', 'saves', 'replies', 'last_views') if m[k] and m['views'] is not None and m[k] > m['views']]
            if big or any((m[k] or 0) < 0 for k in NUM) or (m['avg_watch_s'] and p['length_s'] and m['avg_watch_s'] > 3 * p['length_s']):
                out.append(f"- رقم غير معقول في {p['slug']}، راجعه قبل أن تفسره: " + ('، '.join(big) + ' أكبر من المشاهدات' if big else 'قيمة سالبة أو وقت مشاهدة أطول بكثير من الفيديو'))
    return out


def account_lines(con, brand, n=6):
    """The account itself, newest first, each period beside the one before it."""
    ks = {'followers': 'متابع', 'gained': 'متابع جديد', 'viewers': 'شخص رآنا', 'visits': 'زيارة للحساب', 'messages': 'رسالة', 'orders': 'طلب'}
    rs, out = con.execute('SELECT * FROM account WHERE brand=? ORDER BY at DESC, id DESC', (brand,)).fetchall(), []
    for i, r in enumerate(rs[:n]):
        old = next((x for x in rs[i + 1:] if x['days'] == r['days'] and x['at'][:10] < r['at'][:10]), None)
        rate = lambda a, b: f'{100 * r[a] / r[b]:.1f}%' if r[a] is not None and r[b] else None
        parts = [f'{r[k]:g} {t}' + (f' (كان {old[k]:g})' if old and old[k] is not None else '') for k, t in ks.items() if r[k] is not None]
        parts += [f'{t} {v}' for t, v in (('زار من الذين رأونا', rate('visits', 'viewers')), ('تابع من الذين زاروا', rate('gained', 'visits')), ('طلب من الذين راسلوا', rate('orders', 'messages'))) if v]
        out.append(f"- {r['at'][:10]}" + (f"، آخر {r['days']} أيام" if r['days'] else '') + ': ' + '، '.join(parts))
    return out


def judge_predictions(con, brand):
    s = {r['id']: r for r in scored(con, brand)}
    for q in con.execute('SELECT * FROM predictions WHERE brand=? AND hit IS NULL', (brand,)).fetchall():
        r = s.get(q['post_id'])
        if r and not r['paid'] and r.get(q['metric']) is not None:
            con.execute('UPDATE predictions SET actual=?, hit=?, judged_at=? WHERE id=?', (r[q['metric']], int(r[q['metric']] >= q['at_least']), now(), q['id']))
    con.commit()
    return con.execute('SELECT * FROM predictions WHERE brand=? AND hit IS NOT NULL ORDER BY id', (brand,)).fetchall()


def lesson_level(r):
    if r['dropped']:
        return 'سقط'
    return 'مؤكد عندنا' if r['hits'] >= 3 and r['hits'] >= 3 * r['misses'] else 'احتمال'


def write_lessons(con, brand):
    rows = con.execute('SELECT * FROM lessons WHERE brand IS ? ORDER BY dropped IS NOT NULL, hits DESC, id', (brand,)).fetchall()
    path = brand_dir(brand) / 'lessons.md' if brand else core.HOME / 'lessons' / 'general.md'
    head = f'# دروس {brand}\n' if brand else '# دروس عامة\n\nدروس تفيد أي براند، بلا أسماء ولا أسرار ولا أرقام أي براند.\n'
    body = ''.join(f"\n- **{lesson_level(r)}** ({r['hits']} مع، {r['misses']} ضد): {r['text']}  \n  من: {r['source'] or 'بلا'}، رقم {r['id']}، يُراجع {r['review_at'][:10]}" for r in rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(head + (body or '\nلا يوجد درس بعد.') + '\n\n<!-- يُكتب آلياً من قاعدة الأرقام: agency.py lesson -->\n', encoding='utf-8')
