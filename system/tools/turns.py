"""Whose turn it is, for each work and for the brand."""
import hashlib, re
from datetime import datetime

import core, gates, results, find
from core import read_rows, text
from gates import NOTHING


def filled(p):
    """A brand or work file without the lines nobody has answered yet: they would enter the bag looking like facts."""
    blank = {l.strip() for f in (core.ENGINE / 'template').rglob(p.name) for l in text(f).split('\n')}
    lines = [l for l in text(p).split('\n') if l.startswith('#') or (l.strip() not in blank and not re.match(r'\s*- [^:؟]*[:؟]\s*(\([^)]*\))?\s*$', l))]
    t = '\n'.join(l for l in lines if l.strip())
    while (u := re.sub(r'^##+ [^\n]*\n?(?=#|\Z)', '', t, flags=re.M)) != t:   # headings left with nothing under them
        t = u
    return re.sub(r'^# [^\n]*\n?', '', t).strip()


def after(f, at):
    """Was this file written after that moment? Moments are kept to the second, so one second is not enough."""
    return f.exists() and f.stat().st_mtime > datetime.fromisoformat(at).timestamp() + 1


def back_to_words(con, p):
    """Why the work returns to its writer: a judge blamed the words or the idea, or the reviewer refused two versions of the same script."""
    script, post = core.work_dir(p) / 'script.md', core.work_dir(p) / 'post.json'
    for kind in ('facts',) if gates.worn(con, p, core.version(p)) else ('review', 'facts'):
        last = core.one(con, 'SELECT * FROM verdicts WHERE post_id=? AND kind=? ORDER BY id DESC LIMIT 1', p['id'], kind)
        if not last or last['passed'] or after(script, last['at']):
            continue
        if re.match(r'\s*(الكلام|الفكرة)\s*:', last['why']) and not after(post, last['at']):   # a caption alone may be the cure
            return last['why']
        if kind == 'review' and len({v['version'] for v in con.execute("SELECT * FROM verdicts WHERE post_id=? AND kind='review' AND passed=0", (p['id'],)) if not after(script, v['at'])}) >= 2:
            return last['why']
    return ''


def faults(con, p):
    """What each judge last said against the file as it is now. They judge at the same time, so one must not hide the other."""
    v = core.version(p)
    last = [core.one(con, 'SELECT * FROM verdicts WHERE post_id=? AND kind=? ORDER BY id DESC LIMIT 1', p['id'], k) for k in ('check', 'facts', 'review')]
    return [r['why'] for r in last if v and r and not r['passed'] and r['version'] == v]


def refused_at(con, p):
    """When the owner last refused a look of this work: whatever was written for that look is void."""
    a = core.one(con, "SELECT at FROM approvals WHERE post_id=? AND what='look' AND answer='no' ORDER BY id DESC LIMIT 1", p['id'])
    return a['at'] if a else None


def alive(con, p, name):
    """This file's text, unless it belongs to a look the owner refused."""
    f, no = core.work_dir(p) / name, refused_at(con, p)
    return text(f) if not no or after(f, no) else ''


def refused_file(con, p):
    """The owner's words when they refused the final file as it is now."""
    a = gates.last_approval(con, p, 'publish')
    return a if a and a['answer'] == 'no' and a['version'] == core.version(p) else None


FRESH = {'people': 30, 'competitors': 7, 'ads': 7, 'trends': 1, 'timing': 1, 'brand': 90, 'capacity': 30}   # days a study stays good (constitution, 3)
ASK = 'اسأل صاحب البراند، ثم سجّل جوابه (في brand.md إذا كان يبقى، وfact change --source "brand.md" --note "جوابه"). وإذا لا يستحق الانتظار فليحذفه creative: '
FORM = 'اختر النوع وطريقة الحكي الأنسب للفكرة، ولماذا: work form (مهارة formats)'
SHOWN = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.mp4', '.mov', '.webm'}


def published_error(con, p):
    """Something already public that we now know is not true. The last word on each claim counts."""
    for c in con.execute('SELECT * FROM claims WHERE id IN (SELECT MAX(id) FROM claims WHERE post_id=? GROUP BY claim) AND at>? ORDER BY id', (p['id'], p['posted_at'])):
        if c['verdict'] != 'صحيح' and not c['fixed']:
            return c


def turn(con, p):
    """next_step for lists: one broken file must not hide the other works."""
    try:
        return next_step(con, p)
    except core.Stop as e:
        return 'manager', f'ملف يحتاج إصلاحاً. {e}'


def next_step(con, p):
    """Who moves now, and what for."""
    d = core.work_dir(p)
    if p['posted_at']:
        if e := published_error(con, p):
            return 'manager', f"في المنشور كلام غير صحيح: «{e['claim']}». الصواب: {e['note']}. اتفق مع صاحب الوكالة على التصحيح، ثم سجّله (fact fixed)"
        age = (datetime.fromisoformat(core.now()) - datetime.fromisoformat(p['posted_at'])).total_seconds() / 3600
        points = [('24h', 20, 'manager', 'اقرأ أرقام الستوري الآن قبل أن تختفي: مشاهدات أول لوحة وآخر لوحة، والردود، والرسائل، والطلبات')] if p['kind'] == 'story' else [
            ('24h', 24, 'manager', 'اقرأ أرقام أول يوم'), ('7d', 168, 'manager', 'أدخل أرقام الأسبوع، ومعها الرسائل والطلبات')]
        for point, hours, who, what in points:
            if not results.reading(con, p['id'], point) and age <= results.POINTS[point][2]:   # a missed reading must not hold back the next one
                return (who, what) if age >= hours else ('أحد', f'ننتظر الأرقام، بقي {hours - age:.0f} ساعة')
        return 'أحد', 'اكتمل'
    if p['publishing']:   # it may already be public: nothing else about it matters first
        return out_time(p)
    if not re.search(r':[ \t]*\S', text(d / 'brief.md')):
        return 'manager', 'اكتب التكليف brief.md'
    table = read_rows(d / 'facts.csv')
    facts = ['' if core.expired(r) else (r.get('verdict') or '').strip() for r in table]   # what was true until yesterday is judged again
    ask = [r['note'].split(':', 1)[-1].strip() for r in table if (r.get('verdict') or '').strip() == 'بلا دليل' and re.match(r'\s*اسأل صاحب البراند', r.get('note') or '')]
    n = len([f for f in facts if f not in ('', 'صحيح')]) - len(ask)   # these do not wait for the owner
    also = f'. ومعه {n} ادعاء رُفض، لا ينتظر الجواب: استدعِ creative' if n > 0 else ''
    also += '. وفي الملف النهائي أخطاء صنع لا تنتظر الجواب: استدعِ producer' if any(not re.match(r'\s*(الكلام|الفكرة)\s*:', w) for w in faults(con, p)) else ''
    if gates.gate(con, p, 'produce'):
        a = gates.last_approval(con, p, 'look')
        no = a['at'] if a and a['answer'] == 'no' else None
        if core.one(con, "SELECT 1 FROM choices WHERE post_id=? AND made_at>?", p['id'], no or ''):
            return 'manager', 'ينتظر اختيار صاحب الوكالة'
        if p['due'] and gates.look_known(con, p['brand']):   # the week's plan is one question, not one for each work
            state, said = gates.plan_state(con, p)
            if state != 'approved' and not (p['kind'] and p['style']):
                return 'creative', FORM
            if state != 'approved':
                return 'manager', {'draft': 'في خطة تنتظر جواب صاحب الوكالة: اعرضها كلها مرة واحدة (plan show)، ثم approve plan', 'changed': 'تغيّرت فكرته بعد الموافقة على الخطة. اعرض الجديدة، ثم approve plan --work',
                                   'refused': f"رفضه صاحب الوكالة في الخطة: «{said['words'] if said else ''}». فكرة أخرى (idea take)، أو أخرجه (plan drop)"}[state]
        new = [f for f in (d / 'directions').rglob('*') if f.is_file() and 'src' not in f.relative_to(d).parts and (not no or after(f, no))]
        cards, drawn = [f.stem for f in new if f.suffix.lower() == '.md'], [f.stem for f in new if f.suffix.lower() in SHOWN]
        if '' in facts:   # an idea must not grow on a guess, and the owner must not choose one
            return 'fact-checker', 'احكم على الحقائق قبل أن تُبنى عليها الاتجاهات أو يراها صاحب الوكالة'
        if ask:
            return 'manager', ASK + '، '.join(ask) + also
        if cards and set(facts) - {'صحيح'}:
            return 'creative', 'في الاتجاهات كلام لم يثبت: غيّره في البطاقة وفي الجدول (fact change)، أو احذفه (fact drop)'
        if not p['kind'] and (cards or drawn or p['template']):   # its size and its road depend on it
            return 'creative', FORM
        if missing := [c for c in cards if c not in drawn]:   # the owner chooses with their eyes, and sees all of them
            return 'producer', f"ارسم الصورة الأقوى لكل اتجاه مكتوب في directions/، بنفس الاسم: {'، '.join(missing)}"
        if drawn:
            return 'manager', 'اعرض الاتجاهات على صاحب الوكالة'
        if no:
            return 'creative', 'اقترح اتجاهات جديدة: رفض صاحب الوكالة السابقة'
        if p['template']:
            return 'manager', 'سجّل موافقة صاحب الوكالة على القالب: choose ثم approve look'
        if core.one(con, 'SELECT 1 FROM templates WHERE brand=?', p['brand']):
            return 'manager', 'اسأل صاحب الوكالة: القالب المحفوظ نفسه (template use) أم شكل جديد (creative)؟'
        return ('creative', 'اقترح اتجاهات' + ('' if p['kind'] else '، وسجّل النوع الأنسب للفكرة: work form (مهارة formats)')) if facts or 'معرفة' not in (core.need_brand(con, p['brand'])['kind'] or '') else ('researcher', 'اجمع الحقائق')
    if not p['kind'] or not p['style']:
        return 'creative', FORM
    if not alive(con, p, 'script.md') or not alive(con, p, 'look.json'):
        return 'creative', 'اكتب script.md و look.json ونص المنشور، ' + ('واختر الشكل بنفسك من القوالب وهوية البراند: وافق صاحب الوكالة على الخطة، وسيرى العمل جاهزاً' if gates.planned(con, p) and not gates.last_approval(con, p, 'look') else 'حسب ما اختاره صاحب الوكالة')
    if (q := re.search(r'^[\s>*-]*يوقف الإنتاج\s*:[\s*]*(?!لا شيء|\()(\S.*)', text(d / 'script.md'), re.M)):   # the story hangs on an answer we do not have
        return 'manager', f'اسأل صاحب البراند قبل الإنتاج: {q[1].strip()}'
    if not facts and not NOTHING.search(text(d / 'script.md')):
        return 'creative', 'اكتب كل رقم واسم ووعد في facts.csv. وإذا لا يوجد شيء، فاكتب في script.md: «حقائق للتدقيق: لا شيء»'
    if '' in facts:
        return 'fact-checker', 'احكم على الحقائق'
    if ask:
        return 'manager', ASK + '، '.join(ask) + also
    if set(facts) - {'صحيح'}:
        return 'creative', 'غيّر الكلام الذي لم يثبت'
    if not core.version(p):
        if facts:   # judged one by one is not yet read as a whole
            last = core.one(con, "SELECT * FROM verdicts WHERE post_id=? AND kind='facts' ORDER BY id DESC LIMIT 1", p['id'])
            if not last or last['version'] != core.words_version(p):
                return 'fact-checker', 'اقرأ النص كله بعد الأحكام، وسجّل حكمك عليه (verdict facts)'
            if not last['passed']:
                return 'creative', f"غيّر الكلام: {last['why']}"
        return 'producer', 'اصنع العمل'
    if back_to_words(con, p):
        return 'creative', 'غيّر الكلام أو الفكرة: عاد العمل بسببها'
    if no := refused_file(con, p):
        if after(d / 'script.md', no['at']):
            return 'producer', 'أعد صنع العمل حسب النص الجديد'
        return 'manager', f"رفض صاحب الوكالة الملف النهائي: «{no['words']}». الكلام أو الفكرة: استدعِ creative. الصنع: استدعِ producer"
    why = gates.gate(con, p, 'publish')
    if not why:
        return out_time(p)
    w = why[0]
    if w == gates.ASK_PUBLISH and p['due']:   # the owner sees the week together, unless one cannot wait
        rest = [x['slug'] for x in gates.planned_works(con, p['brand']) if x['id'] != p['id'] and gates.planned(con, x) and abs((datetime.fromisoformat(x['due']) - datetime.fromisoformat(p['due'])).days) < 7 and any(r != gates.ASK_PUBLISH for r in gates.gate(con, x, 'publish'))]
        if rest and hours_to(p['due']) > 48:
            return 'أحد', f"جاهز، وينتظر بقية الأسبوع ليُعرض معها: {'، '.join(rest)}"
        w = 'اعرضه على صاحب الوكالة مع كل ما جهز من الأسبوع، ثم approve publish'
    if w in (gates.ASK_PUBLISH, 'اعرضه على صاحب الوكالة مع كل ما جهز من الأسبوع، ثم approve publish') and (left := gates.worn(con, p, core.version(p))):
        w += f'. بقي بعد {gates.ROUNDS} جولات، فقله له بصراحة: {left}'
    who = 'producer' if 'أعاد العمل' in w or 'الفحص الآلي' in w else 'fact-checker' if 'المدقق' in w else 'reviewer' if 'المراجع' in w else 'manager'
    return who, w


def hours_to(at):
    return (datetime.fromisoformat(at) - datetime.fromisoformat(core.now())).total_seconds() / 3600


def out_time(p):
    """Everything is approved: does it wait for its hour, go now, or did it miss it?"""
    if p['publishing']:
        return 'manager', 'أُرسل إلى إنستغرام ولم نعرف النتيجة. انظر في الحساب: نُشر، سجّله (work posted). لم يُنشر، ضع له موعداً جديداً (plan add)'
    if not p['due']:
        return 'manager', 'جاهز للنشر'
    left = hours_to(p['due'])
    if left > 0:
        return 'أحد', f"مجدول: {core.when(p['due'])}"
    if left < -core.LATE:
        return 'manager', f"فات موعده ({core.when(p['due'])}) ولم يُنشر. ضع له موعداً جديداً: plan add"
    return 'manager', 'حان موعده: instagram.py due إذا كان الحساب مربوطاً، وإلا فالحقيبة kit لصاحب الوكالة'


def direction_version(brand):
    """Fingerprint of the direction. The owner said yes to these words, not to whatever is written there later."""
    t = filled(core.brand_dir(brand) / 'direction.md')
    return 'direction:' + hashlib.sha256(re.sub(r'\s+', ' ', t).encode()).hexdigest()[:16] if t else None


def direction_state(con, brand):
    """-> (empty, draft, refused, changed or approved; the owner's last word on it)"""
    v, a = direction_version(brand), core.one(con, "SELECT * FROM approvals WHERE brand=? AND what='direction' ORDER BY id DESC LIMIT 1", brand)
    if not v:
        return 'empty', a
    if not a:
        return 'draft', a
    return ('changed' if a['version'] != v else 'approved' if a['answer'] == 'yes' else 'refused'), a


def unknown(brand):
    return re.findall(r'- ([^:؟\n(]*?)\s*(?:\([^)]*\))?\s*[:؟]\s*(?:\([^)]*\))?\s*$', text(core.brand_dir(brand) / 'brand.md'), re.M)


def brand_steps(con, brand):
    """What the brand itself needs before the next work: the first missing thing only, plus what is waiting for the owner."""
    days = lambda at: (datetime.fromisoformat(core.now()) - datetime.fromisoformat(at)).days
    state, a = direction_state(con, brand)
    studies = [f for f in sorted((core.brand_dir(brand) / 'studies').glob('*.md')) if f.stem != find.WORDS]
    weak = [f.stem for f in studies if find.study(brand, text(f))[0]]
    say = lambda who, what: f'- البراند نفسه: الدور على {who}. {what}'
    out = []
    if 'ماذا يبيع أو يقدم، وبكم' in unknown(brand):
        out.append(say('manager', 'اسأل صاحب الوكالة ماذا يبيع وبكم، وأين يريد أن يصل (مهارة manage، الجزء 1)'))
    elif state == 'empty':
        out.append(say('manager', 'شخّص الخلل واكتب direction.md (مهارة diagnose)') if len(studies) > len(weak) else say('researcher', 'لا توجد دراسة نبني عليها بعد (مهارة study)'))
    elif state == 'draft':
        out.append(say('manager', 'اعرض الاتجاه على صاحب الوكالة، ثم approve direction'))
    elif state == 'refused':
        out.append(say('manager', f"رفض صاحب الوكالة الاتجاه: «{a['words']}». عدّله ثم اعرضه"))
    elif state == 'changed':
        out.append(say('manager', 'تغيّر الاتجاه بعد جواب صاحب الوكالة. اعرض عليه ما تغيّر'))
    elif days(a['at']) >= 90:
        out.append(say('manager', f"مضى {days(a['at'])} يوماً على الاتجاه: راجعه مع صاحب الوكالة (مهارة diagnose)"))
    elif not core.one(con, 'SELECT 1 FROM posts WHERE brand=? AND posted_at IS NULL', brand):
        out.append(say('manager', 'لا يوجد عمل مفتوح: خطة الأسبوع (مهارة week)'))
    elif (end := core.one(con, 'SELECT MAX(due) FROM posts WHERE brand=?', brand)[0]) and hours_to(end) < 72:
        out.append(say('manager', f'الجدول ينتهي {core.when(end)}: جهّز خطة الأسبوع القادم (مهارة week)'))
    last = core.one(con, 'SELECT MAX(at) FROM account WHERE brand=?', brand)[0]
    new = core.one(con, 'SELECT MIN(posted_at) FROM posts WHERE brand=? AND posted_at>?', brand, last or '')[0]
    if new and days(last or new) >= 7:
        out.append(say('manager', 'اطلب أرقام الحساب لهذا الأسبوع (account)'))
    if weak:   # said here too: a waiting question that calls nobody is forgotten
        out.append(say('researcher', f"دراسات لم تمر من الفحص، فلا تبنِ عليها: {'، '.join(weak)}"))
    if n := core.one(con, 'SELECT COUNT(*) FROM questions WHERE brand=? AND to_owner=0 AND closed IS NULL', brand)[0]:
        out.append(say('researcher', f'أسئلة الفريق التي تنتظره: {n} (question list). لا تنتظر صاحب الوكالة'))
    if n := core.one(con, 'SELECT COUNT(*) FROM questions WHERE brand=? AND to_owner=1 AND closed IS NULL', brand)[0]:
        out.append(say('manager', f'أسئلة الفريق التي تنتظر صاحب الوكالة: {n} (question list)'))
    return out


def report_files(brand):
    return [f for f in sorted((core.brand_dir(brand) / 'reports').glob('*.md')) if re.match(r'\d{4}-\d\d-\d\d', f.stem)]


def analysis_due(con, brand):
    """Numbers that arrived after the last report: somebody must explain them."""
    last = report_files(brand)
    since = datetime.fromtimestamp(last[-1].stat().st_mtime).isoformat() if last else ''
    _, low, high = results.POINTS['7d']   # by when we learned the number, not its age: orders often come later than views
    n = core.one(con, "SELECT COUNT(DISTINCT post_id) FROM metrics WHERE brand=? AND age_h BETWEEN ? AND ? AND COALESCE(saved_at, read_at)>? AND post_id NOT IN (SELECT id FROM posts WHERE kind='story')", brand, low, high, since)[0]
    n += core.one(con, "SELECT COUNT(DISTINCT m.post_id) FROM metrics m JOIN posts p ON p.id=m.post_id WHERE m.brand=? AND p.kind='story' AND m.age_h BETWEEN ? AND ? AND COALESCE(m.saved_at, m.read_at)>?", brand, *results.POINTS['24h'][1:], since)[0]
    return [f"- أرقام {n} منشور وصلت ولم تُحلل بعد: **استدعِ analyst**"] if n else []


def signs(r):
    """A post with every sign we have. A question mark is unknown, never zero."""
    pct = lambda by: '؟' if (x := results.sign(r, by)) is None else f'{100 * x:.1f}%'
    num = lambda k: '؟' if r[k] is None else f'{r[k]:g}'
    if r['kind'] == 'story':
        return (f"{r['slug']} ({core.form_line(r)}، {r['posted_at'][:10]}): {'؟' if r['strength'] is None else format(r['strength'], '.2f')} ضعف المعتاد (مقارنة بـ{r['compared']})، {r['views']} شاهدوا أول لوحة، وصل إلى الأخيرة {pct('stay')}، "
                f"{num('replies')} رد، {num('messages')} رسالة، {num('orders')} طلب. الموضوع {r['topic'] or '؟'}، البداية {r['opening'] or '؟'}")
    return (f"{r['slug']} ({core.form_line(r)}{'، تجريبي' if r['trial'] else ''}، {r['posted_at'][:10]}): {'؟' if r['strength'] is None else format(r['strength'], '.2f')} ضعف المعتاد (مقارنة بـ{r['compared']})، {r['views']} مشاهدة، "
            f"بقوا بعد 3 ثوانٍ {pct('open')}، شاهدوا منه {pct('stay')}، أرسلوه {pct('send')}، حفظوه {pct('save')}، {num('comments')} تعليق، {num('messages')} رسالة، {num('orders')} طلب. الموضوع {r['topic'] or '؟'}، البداية {r['opening'] or '؟'}")


def ad_files(brand):
    return [f for f in sorted((core.brand_dir(brand) / 'ads').glob('*.md')) if f.stem != 'facts']


def campaign_lines(brand):
    """Every paid campaign that is not over, and whether someone should look at it now."""
    out = []
    for f in ad_files(brand):
        t = text(f)
        head = lambda k: (re.search(rf'^[\s>*-]*{k}\s*:[\s*]*(.+?)[\s*]*$', t, re.M) or [None, ''])[1]
        state, when = head('الحالة'), re.search(r'(\d{4}-\d\d-\d\d)[ T]*(\d\d:\d\d)?', head('القراءة القادمة'))
        if re.search('انته|ملغ', state):
            continue
        if when:
            late = not re.search('مسود|متوقف', state) and f"{when[1]}T{when[2] or '00:00'}:00" <= core.now()
            note = f"القراءة القادمة {when[0].strip()}" + ('، **حان وقتها: استدعِ ads**' if late else '')
        else:
            note = '**لا يوجد موعد قراءة: استدعِ ads**' if re.search('شغ|تعمل|يعمل', state) else ''
        out.append(f"- حملة {f.stem}: {state or '**بلا حالة مكتوبة**'}" + (f'. {note}' if note else ''))
    return out
