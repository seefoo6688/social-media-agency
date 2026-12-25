"""What may begin, and what may not yet: the owner's approvals, the plan, and claims nobody proved."""
import hashlib, json, re

import core
from core import Stop, expired, going_out, need_brand, need_post, now, one, read_json, read_rows, text, version, work_dir


def last_approval(con, p, what):
    return one(con, 'SELECT * FROM approvals WHERE brand=? AND post_id=? AND what=? ORDER BY id DESC LIMIT 1', p['brand'], p['id'], what)


def trusted_template(con, p, level, home=None):
    """Working alone is allowed only inside a look the owner approved: naming a template while changing its look is not that."""
    b = need_brand(con, p['brand'])
    t = p['template'] and one(con, 'SELECT look FROM templates WHERE brand=? AND name=?', p['brand'], p['template'])
    if not t or b['autonomy'] < level:
        return False
    look = read_json(work_dir(p, home) / 'look.json')
    return all(look.get(k, v) == v for k, v in json.loads(t['look']).items())


def plan_version(con, p):
    """What the owner says yes to in a week's plan: this idea. Its hour and its form may still move."""
    i = one(con, "SELECT id, text FROM ideas WHERE post_id=? AND state='taken' ORDER BY id DESC LIMIT 1", p['id'])
    t = i['text'] if i else (p['topic'] or '').strip()
    return 'plan:' + hashlib.sha256(re.sub(r'\s+', ' ', t).encode()).hexdigest()[:16] if t else None


def plan_state(con, p):
    """-> (draft, approved, refused or changed; the owner's last word on this work's place in the plan)"""
    a = last_approval(con, p, 'plan')
    return ('draft' if not a else 'refused' if a['answer'] == 'no' else 'approved' if a['version'] == plan_version(con, p) else 'changed'), a


def look_known(con, brand):
    """The owner has chosen a look for this brand with their own eyes at least once."""
    return bool(one(con, "SELECT 1 FROM approvals WHERE brand=? AND what='look' AND answer='yes'", brand))


def planned(con, p):
    """A yes to the week's plan is a yes to make its works: the team picks their look from what the owner already chose for the brand."""
    state, a = plan_state(con, p)
    return a if state == 'approved' and look_known(con, p['brand']) else None


ASK_PUBLISH = 'صاحب الوكالة لم يوافق على النشر.'
HEAVY = re.compile(r'طب|صيدل|دواء|عياد|أسنان|تجميل|علاج|مكمل|صح[ةي]|استثمار|تمويل|بنك|مصرف|قانون|محام|أخبار|معرفة')
ROUNDS = 3   # the first version and two corrections. After that the owner decides, not another polish
NOTHING = re.compile(r'حقائق للتدقيق\s*:[\s*]*لا شيء')   # the writer says it out loud: nothing here can be true or false
CLAIMY = re.compile(r'[0-9٠-٩]|(?<!\w)(?:ال|و|وال|ب|بال)?(?:أول|أقدم|أفضل|أحسن|أكبر|أسرع|أرخص|أقوى|وحيد|وحيدة|أكثر|أصلي|أصلية|طبيعي|طبيعية|مضمون|مضمونة|ضمان|يعالج|تعالج|يشفي|تشفي|علاج|دراسة|دراسات|بحث|أبحاث|علمياً|أطباء|طبيب|خبراء|مجاناً|مجاني|خصم|تخفيض|رسمي|معتمد|معتمدة|مرخص|مرخصة|دائماً|أبداً|جميع)(?!\w)')


def uncovered(d):
    """Lines of the work that look like a claim and have no row. A witness, not a judge: many are innocent."""
    norm = lambda s: re.sub(r'[^\w%]+', ' ', s).strip()
    have, post, lines = ' | '.join(norm(r.get('claim') or '') for r in read_rows(d / 'facts.csv')), core.read_json(d / 'post.json'), []
    cells = lambda l: [c.strip() for c in l.strip().strip('|').split('|')][1:] if l.lstrip().startswith('|') else [l]   # the first cell is the time or the image number
    for l in text(d / 'script.md').split('\n'):
        if not re.match(r'\s*(#|الطول|حقائق للتدقيق|البداية البديلة:\s*$|\|[\s|:-]+\|?\s*$)', l):
            lines += cells(l)
    for l in lines + re.split(r'[\n.!؟]', str(post.get('caption') or '')) + str(post.get('on_phone') or '').split('\n'):
        hits = {m[0] for m in CLAIMY.finditer(l)}
        if hits and not (len(norm(l)) > 3 and norm(l) in have) and not all(re.search(r'(?<!\w)\S*' + re.escape(h), have) for h in re.findall(r'[0-9٠-٩][0-9٠-٩.,٬٫]*', l) + [h for h in hits if not re.match(r'[0-9٠-٩]', h)]):
            yield l.strip()


def no_claims(con, p, home=None):
    """Nothing here can be true or false, the writer said so, and nothing looks like it. In a sensitive trade a second pair of eyes looks anyway."""
    d = work_dir(p, home)
    return bool(not HEAVY.search(need_brand(con, p['brand'])['kind'] or '') and not read_rows(d / 'facts.csv') and NOTHING.search(text(d / 'script.md')) and not any(uncovered(d)))


def worn(con, p, v):
    """The reviewer refused this version, and it is at least the third they refused."""
    r = one(con, "SELECT * FROM verdicts WHERE post_id=? AND kind='review' ORDER BY id DESC LIMIT 1", p['id'])
    n = one(con, "SELECT COUNT(DISTINCT version) FROM verdicts WHERE post_id=? AND kind='review' AND passed=0", p['id'])[0]
    return r['why'] if r and not r['passed'] and r['version'] == v and n >= ROUNDS else None


def gate(con, p, step, home=None):
    """Reasons that stop this step. An empty list means go."""
    a, plan, why = last_approval(con, p, 'look'), planned(con, p), []
    if a and a['answer'] == 'no' and not (plan and plan['id'] > a['id']):
        why.append(f"صاحب الوكالة رفض شكل هذا العمل: «{a['words']}». اعرض عليه غيره.")
    elif not a and not plan and not trusted_template(con, p, 3, home):
        why.append('صاحب الوكالة لم يختر شكل هذا العمل بعد. اعرض الاتجاهات، ثم سجّل اختياره بالأمر approve look.')
    if step == 'produce':
        return why
    v = version(p, home)
    if not v:
        return why + ['لا يوجد ملف نهائي في مجلد out.']
    for kind, label in [('check', 'الفحص الآلي'), ('facts', 'المدقق'), ('review', 'المراجع')]:
        r = one(con, 'SELECT * FROM verdicts WHERE post_id=? AND kind=? ORDER BY id DESC LIMIT 1', p['id'], kind)
        if kind == 'review' and worn(con, p, v) or kind == 'facts' and (not r or r['passed']) and no_claims(con, p, home):
            continue
        if not r:
            why.append(f'{label} لم يفحص هذا العمل بعد.')
        elif r['version'] != v:
            why.append(f'تغيّر العمل بعد أن فحصه {label}. يحتاج فحصاً جديداً.')
        elif not r['passed']:
            why.append(f'{label} أعاد العمل: {r["why"]}')
    d = work_dir(p, home)
    if old := [r['claim'] for r in read_rows(d / 'facts.csv') if expired(r, max(p['due'][:10], now()[:10]) if p['due'] else going_out(d))]:
        why.append('انتهى وقت صحة هذه المعلومة، فليؤكدها المدقق من جديد: ' + '، '.join(old))
    if not one(con, 'SELECT 1 FROM predictions WHERE post_id=?', p['id']):
        why.append('لم نكتب توقعنا لهذا العمل قبل النشر.')
    a = last_approval(con, p, 'publish')
    if a and a['answer'] == 'no' and a['version'] == v:
        why.append(f"صاحب الوكالة رفض هذه النسخة: «{a['words']}».")
    elif not trusted_template(con, p, 2, home):
        if not (a and a['answer'] == 'yes'):
            why.append(ASK_PUBLISH)
        elif a['version'] != v:
            why.append('تغيّر العمل بعد موافقة صاحب الوكالة على النشر. اعرضه عليه مرة أخرى.')
    return why


def spend_allowed(con, brand, amount, slug=None):
    p = need_post(con, brand, slug)['id'] if slug else None
    a = one(con, "SELECT * FROM approvals WHERE brand=? AND what='spend' AND post_id IS ? ORDER BY id DESC LIMIT 1", brand, p)
    return bool(a and a['answer'] == 'yes' and a['amount'] and amount <= a['amount'])


def find_words(con, words, since):
    """The owner's own words, typed or clicked, said after we showed the thing."""
    squash = lambda s: re.sub(r'\s+', ' ', s or '').strip()
    w = squash(words)
    if len(w) < 2:
        raise Stop('اكتب كلمات صاحب الوكالة كما قالها.')
    for r in con.execute('SELECT * FROM owner_words WHERE at>=? ORDER BY id DESC', (since,)):
        if w in squash(r['text']):
            return r
    raise Stop(f'لم أجد هذه الكلمات عند صاحب الوكالة منذ {since}: «{w}».\nلا نسجّل موافقة لم يقلها. اسأله ببطاقة، ثم انسخ جوابه كما هو.')


STATES = {'draft': 'ينتظر جوابه', 'approved': 'وافق', 'refused': 'رفض', 'changed': 'تغيّرت الفكرة بعد جوابه'}


def planned_works(con, brand):
    return con.execute('SELECT * FROM posts WHERE brand=? AND due IS NOT NULL AND posted_at IS NULL ORDER BY due', (brand,)).fetchall()
