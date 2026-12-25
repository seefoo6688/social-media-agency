"""What enters each expert's head, in one place.   python tools/agency.py pack <expert> <brand> [work]

Each expert gets one bag: only what changes their decision, already gathered, with a size limit per part.
The manager holds the ring: status says whose turn it is, his brief carries only what the bag lacks, and what only the owner knows waits in questions --to owner.
What one expert leaves behind is what the next one's bag picks up, so the agency is one loop:
any expert -> question -> researcher -> answers, studies/. researcher, creative -> claims -> fact-checker -> what is proven returns to every writer's bag, and what was refused warns the next one.
ads -> brief.md of a promotion, 'ما تعلمناه للمحتوى' -> creative. researcher -> studies, facts.csv -> creative -> ideas, direction cards -> producer draws them -> owner's choice
  -> creative -> script.md, look.json, caption, claims -> fact-checker -> producer -> out
-> fact-checker, reviewer -> verdicts -> owner's yes -> numbers -> analyst -> lessons, and one part of reports/ for each expert -> back into every bag.
Some things are kept out on purpose: a reviewer who knows our reasons judges the reasons, not the work.
The reviewer gets two bags: first the pictures alone (COLD), and the words only after writing down what a stranger saw.
"""
import json, re
from datetime import datetime
from pathlib import Path
from statistics import median

import core, gates, results, find
from core import read_rows, text
from gates import uncovered
from turns import (
    FRESH, SHOWN, ad_files, after, alive, analysis_due, back_to_words, brand_steps, campaign_lines, direction_state, faults, filled,
    published_error, refused_at, refused_file, report_files, signs, turn, unknown)

BAGS = {
    'manager': (['next', 'for_owner', 'campaigns', 'open_ideas', 'asks', 'answers', 'for_manager', 'studies', 'brand', 'direction', 'taste', 'numbers', 'forms', 'recent', 'account', 'lessons'], 'نصوص الأعمال كاملة. افتحها عندما تحتاجها'),
    'researcher': (['question', 'asks', 'owner_said', 'task', 'for_researcher', 'brand', 'channels', 'known', 'kept', 'proven', 'refused', 'rivals', 'lessons'], 'أرقام الحساب، والاتجاهات، وآراؤنا: حتى لا يبحث عما يثبت رأينا'),
    'creative': (['stage', 'question', 'back_to_words', 'unproven', 'brief', 'picked', 'own', 'brand', 'direction', 'answers', 'people', 'cliches', 'facts', 'taste', 'templates', 'materials', 'for_creative', 'ad_lessons', 'numbers', 'forms', 'proven', 'ideas', 'recent', 'lessons'],
                 'جداول المنافسين، والأدوات التقنية، وأفكار المبدعين الآخرين التي لم نقرر فيها بعد: حتى لا يدور حولها'),
    'fact-checker': (['pass_', 'claims', 'words', 'uncovered', 'final', 'licences', 'brand', 'proven', 'refused'], 'من كتب النص، ولماذا اخترناه، وتوقعنا، ورأي أي شخص'),
    'producer': (['gate', 'returned', 'picked', 'owner_said', 'promotion', 'look', 'words', 'facts', 'brand', 'files', 'taste', 'last_looks', 'for_producer', 'craft', 'lessons'], 'البحث والمنافسون والأرقام'),
    'reviewer': (['saw', 'asked', 'final', 'form', 'audience', 'words', 'picked', 'claims', 'licences', 'brand', 'taste', 'last_looks', 'openings', 'misses', 'for_reviewer'], 'من صنع العمل، وأسباب اختيارنا، وتوقعنا، ومحاولاته السابقة'),
    'analyst': (['question', 'brand', 'direction', 'answers', 'outside', 'gaps', 'account', 'report', 'numbers', 'bets', 'campaigns', 'last_report', 'lessons'], 'دفاع أي شخص عن عمله بعد النشر، وأرقام الحملات الممولة من الداخل'),
    'ads': (['question', 'brand', 'direction', 'answers', 'campaigns', 'money', 'candidates', 'for_ads', 'people', 'proven', 'refused', 'ad_lessons', 'lessons'], 'جداول المنافسين، وأدوات الإنتاج، ومسودات الاتجاهات'),
}
COLD, STILLS = ['cold'], ['stills', 'audience', 'form', 'brand', 'taste', 'last_looks']   # the reviewer before looking, and when nothing is final yet
CLIP = {'people': 3200, 'channels': 5000, 'claims': 9000, 'known': 2200, 'report': 7500, 'brand': 1800, 'picked': 2500, 'candidates': 4000, 'own': 9000, 'brief': 9000, 'promotion': 9000, 'proven': 3500, 'refused': 2000}


def skill(name, file='SKILL'):
    return (core.ENGINE / 'skills' / name / f'{file}.md').as_posix()


class Bag:
    def __init__(self, con, brand, post=None, question=None):
        self.con, self.b, self.p, self.q = con, core.need_brand(con, brand), post, question
        self.home, self.d = core.brand_dir(brand), core.work_dir(post) if post else None

    def s_question(self):
        q = self.q and self.q.strip().isdigit() and core.one(self.con, 'SELECT * FROM questions WHERE brand=? AND id=?', self.b['name'], int(self.q))
        return 'المطلوب', core.question_line(q)[2:] if q else self.q or ''

    def s_asks(self):
        rs = self.con.execute('SELECT * FROM questions WHERE brand=? AND closed IS NULL AND NOT to_owner ORDER BY id LIMIT 12', (self.b['name'],)).fetchall()
        return 'أسئلة الفريق التي تنتظر الباحث', '\n'.join(core.question_line(q) for q in rs)

    def s_answers(self):
        rs = self.con.execute("SELECT * FROM questions WHERE brand=? AND closed IS NOT NULL ORDER BY closed DESC LIMIT 6", (self.b['name'],)).fetchall()
        return 'أجوبة على أسئلة الفريق', '\n'.join(f"- {q['text']} ← {q['answer']} ({q['closed'][:10]})" for q in rs)

    def s_for_owner(self):
        rs = self.con.execute('SELECT * FROM questions WHERE brand=? AND closed IS NULL AND to_owner ORDER BY id LIMIT 12', (self.b['name'],)).fetchall()
        return 'أسئلة لا يعرف جوابها إلا صاحب الوكالة: اجمعها في بطاقة، بكلام يفهمه', '\n'.join(core.question_line(q) for q in rs)

    def s_owner_said(self):   # these two do not see the other answers: a researcher must not hear our numbers
        rs = self.con.execute("SELECT * FROM questions WHERE brand=? AND closed IS NOT NULL AND to_owner AND asker IN ('researcher', 'producer') ORDER BY closed DESC LIMIT 6", (self.b['name'],)).fetchall()
        return 'جواب صاحب الوكالة على ما سألته', '\n'.join(f"- {q['text']} ← {q['answer']} ({q['closed'][:10]})" for q in rs)

    def s_task(self):   # the subject, without what we hope to find
        if not self.p:
            return 'العمل', ''
        who = [l for l in text(self.d / 'brief.md').split('\n') if re.match(r'- الشخص', l) and not re.search(r'[:؟]\s*$', l)]
        return 'العمل', '\n'.join(filter(None, [f"{self.p['slug']}، {core.form_line(self.p)}" + (f"، الموضوع: {self.p['topic']}" if self.p['topic'] else ''), *who, f'مجلده: {self.d.as_posix()}']))

    def s_for_researcher(self):
        return 'من المحلل إليك', self.from_analyst('للباحث')

    def s_rivals(self):
        rs = self.con.execute('SELECT account, COUNT(*) n, MAX(seen_at) last FROM competitors WHERE brand=? GROUP BY account ORDER BY last DESC LIMIT 10', (self.b['name'],)).fetchall()
        return 'منافسون نتابعهم من قبل', '\n'.join(f"- {r['account']}: {r['n']} منشور مسجّل، آخر نظرة {r['last'][:10]}" for r in rs)

    def study_list(self):
        for f in sorted((self.home / 'studies').glob('*.md')):
            age = (datetime.fromisoformat(core.now()) - datetime.fromtimestamp(f.stat().st_mtime)).days
            every = next((d for k, d in FRESH.items() if f.stem.startswith(k)), None)
            yield f, age, every and age > every and every

    def shaky(self, f):   # an old conclusion without its proof must not travel as knowledge
        return '' if f.stem == find.WORDS or not find.study(self.b['name'], text(f))[0] else '، **لم تمر من الفحص: ابحثها من جديد، ولا تبنِ عليها**'

    def s_kept(self):
        fs = sorted((self.home / 'studies' / 'raw').glob('*.txt'), key=lambda f: ('-keep-' not in f.name, f.name))
        line = lambda f: '، '.join(l.split(':', 1)[1].strip()[:110] for l in text(f).split('\n')[:3:2] if ':' in l and l.split(':', 1)[1].strip())
        return 'محفوظ من قبل كما هو، ومنه كلام زبائننا. اقرأه قبل أن تبحث', '\n'.join(f'- {f.name}: {line(f)}' for f in fs[:15]) + (f"\nالمجلد: {(self.home / 'studies' / 'raw').as_posix()} ({len(fs)} ملف)" if fs else '')

    def s_studies(self):
        out = []
        for f, age, late in self.study_list():
            bad = 0 if f.stem == find.WORDS else len(find.study(self.b['name'], text(f))[0])
            out.append(f"- {f.stem}، عمرها {age} يوم" + (f'، **قديمة: تتجدد كل {late}**' if late else '') + (f'، **فيها {bad} نقص: أعدها إلى researcher** (agency.py study)' if bad else ''))
        return 'الدراسات', '\n'.join(out)

    def s_outside(self):   # a number may move because of the street, not because of us
        return 'ماذا حدث خارج الحساب', '\n\n'.join(f'**{f.stem}** (عمرها {age} يوم):\n{self.digest(f)}' for f, age, _ in self.study_list() if not self.shaky(f) and re.match('timing|trends|competitors', f.stem))

    def s_next(self):
        out, works = brand_steps(self.con, self.b['name']) + analysis_due(self.con, self.b['name']), []
        for p in self.con.execute('SELECT * FROM posts WHERE brand=? ORDER BY id DESC LIMIT 12', (self.b['name'],)).fetchall():
            who, what = turn(self.con, p)
            first = 0 if p['posted_at'] and published_error(self.con, p) else 1 if who == 'manager' else 3 if who == 'أحد' else 2
            works.append((first, f"- {p['slug']} ({core.form_line(p)}): الدور على {who}. {what}"))
        works.sort(key=lambda x: x[0])   # a public error first, then what only the manager can move
        out = [l for n, l in works if n == 0] + out + [l for n, l in works if n]
        blank = unknown(self.b['name'])
        return 'أين وصل كل عمل', '\n'.join(out) + (f'\n\nلا نعرف بعد عن البراند: {"، ".join(blank)}' if blank else '')

    def s_stage(self):
        if not self.p:
            return 'المطلوب منك الآن', 'أفكار للبراند، ما لم يطلب المدير غيرها'
        who, what = turn(self.con, self.p)
        idea = core.one(self.con, 'SELECT * FROM ideas WHERE post_id=? AND state=? ORDER BY id DESC', self.p['id'], 'taken')
        return 'المطلوب منك الآن', '\n'.join(filter(None, [
            what if who == 'creative' else f'لم يصل الدور إليك في البرنامج (الدور على {who}: {what}). اتبع طلب المدير.',
            f"العمل: {self.p['slug']}، النوع: {core.form_line(self.p)}{'، ريل تجريبي' if self.p['trial'] else ''}" + (f"، الموضوع: {self.p['topic']}" if self.p['topic'] else ''),
            self.p['form_why'] and f"لماذا هذا النوع: {self.p['form_why']}",
            self.road(),
            idea and f"الفكرة التي اخترناها: {idea['text']} (جاءت من: {idea['why']})",
            f'مجلده: {self.d.as_posix()}']))

    def road(self):   # each form has its own way of working, in one file
        return self.p and self.p['kind'] and f"مسار هذا النوع، اقرأه أولاً: {skill('formats', self.p['kind'])}"

    def s_form(self):   # for a judge: what it is, not why we chose it
        return 'نوع العمل', self.p and self.p['kind'] and f"{core.form_line(self.p)}\nما يُفحص في هذا النوع (الجزء Check): {skill('formats', self.p['kind'])}\nما قاسته الآلة، ومنه الصوت: python tools/agency.py check \"{self.b['name']}\" \"{self.p['slug']}\"\nاللوغو المعتمد، للمقارنة: {'، '.join(f.as_posix() for f in sorted((self.home / 'assets').glob('logo*'))) or 'لا يوجد'}"

    def s_forms(self):
        """What each form did here, in its own signs. It helps to choose between two forms that both fit an idea."""
        s, out = [r for r in results.scored(self.con, self.b['name']) if not r['paid'] and not r['trial']], []
        for k, ar in core.KINDS.items():
            g = [r for r in s if r['kind'] == k]
            if not g:
                continue
            mid = lambda by: '؟' if not (x := [v for r in g if (v := results.sign(r, by)) is not None]) else f'{100 * median(x):.1f}%'
            total = lambda c: '؟' if all(r[c] is None for r in g) else f'{sum(r[c] or 0 for r in g):g}'
            out.append(f"- {ar}: {len(g)} بأرقام{' (قليل، لا تبنِ عليه)' if len(g) < 5 else ''}، المعتاد {median([r['views'] for r in g]):g} مشاهدة، " + (f"وصل إلى آخره {mid('stay')}، ردود {total('replies')}" if k == 'story' else f"أُرسل {mid('send')}، حُفظ {mid('save')}") + f"، رسائل {total('messages')}، طلبات {total('orders')}")
        return 'أنواعنا حتى الآن', '\n'.join(out)

    def s_back_to_words(self):
        no = refused_file(self.con, self.p) if self.p else None
        return 'لماذا عاد العمل إليك', '\n'.join(filter(None, [w := back_to_words(self.con, self.p), w and self.stranger(), no and f"صاحب الوكالة رفض الملف النهائي: «{no['words']}»"])) if self.p else ''

    def s_unproven(self):   # only once words exist: before that, a refused claim must not enter the writer's head
        bad = [r for r in read_rows(self.d / 'facts.csv') if (r.get('verdict') or '').strip() not in ('', 'صحيح')] if self.d and (alive(self.con, self.p, 'script.md') or gates.gate(self.con, self.p, 'produce') and any((self.d / 'directions').glob('*.md'))) else []
        return 'كلام لم يثبت: غيّره أو احذفه', '\n'.join(f"- [{r['verdict'].strip()}] {r['claim']}" + (f". المدقق: {r['note']}" if r.get('note') else '') for r in bad)

    def s_own(self):
        """His own earlier work here. Hidden while directions are open, so that two creatives do not walk around the same idea."""
        a = gates.last_approval(self.con, self.p, 'look') if self.p else None
        script, cards = (alive(self.con, self.p, 'script.md'), sorted((self.d / 'directions').rglob('*.md'))) if self.d else ('', [])
        if script and not (a and a['answer'] == 'no'):
            cap = core.read_json(self.d / 'post.json').get('caption')
            return 'النص الذي كتبته', script + (f'\n\nنص المنشور: {cap}' if cap else '')
        if not a:
            return 'ما كتبته لهذا العمل', ''
        if a['answer'] == 'no':
            return 'اتجاهات رفضها صاحب الوكالة، فلا تعد إليها', '\n\n'.join(text(f) for f in cards if not after(f, a['at']))
        no = refused_at(self.con, self.p)
        cards = [f for f in cards if not no or after(f, no)] or cards
        c = core.one(self.con, 'SELECT * FROM choices WHERE post_id=? AND picked IS NOT NULL ORDER BY id DESC LIMIT 1', self.p['id'])
        return 'بطاقة الاتجاه الذي اختاره', '\n\n'.join(text(f) for f in [f for f in cards if c and f.stem in c['picked']] or cards)

    def s_cliches(self):   # what the whole field repeats, so that we do not
        got = [m[1].strip() for f in sorted((self.home / 'studies').glob('*.md')) if (m := re.search(r'^## ما يكرره الجميع[^\n]*\n(.*?)(?=\n## |\Z)', text(f), re.S | re.M))]
        return 'ما يكرره الجميع في هذا المجال: ابتعد عنه', '\n'.join(filter(None, got))

    def s_materials(self):
        have = [f.relative_to(self.home).as_posix() for f in sorted((self.home / 'assets').rglob('*')) if f.is_file() and f.name != '.gitkeep']
        return 'صور ومواد حقيقية من صاحب البراند', '، '.join(have)

    def s_ideas(self):
        r = self.con.execute("SELECT * FROM ideas WHERE brand=? AND state<>'new' ORDER BY id DESC LIMIT 12", (self.b['name'],)).fetchall()
        return 'أفكار قررنا فيها من قبل، فلا تعدها', '\n'.join(f"- {'أخذناها' if i['state'] == 'taken' else 'تركناها'}: {i['text']}" + (f" (السبب: {i['reason']})" if i['reason'] else '') for i in r)

    def s_open_ideas(self):
        return 'أفكار تنتظر قرارك', '\n'.join(core.idea_line(i) for i in self.con.execute("SELECT * FROM ideas WHERE brand=? AND state='new' ORDER BY id DESC LIMIT 15", (self.b['name'],)))

    def s_brand(self):
        return 'البراند', f"{self.b['name']}، النوع: {self.b['kind'] or 'غير محدد'}\n" + re.sub(r'^النوع:.*\n?', '', filled(self.home / 'brand.md'))

    def s_direction(self):
        state, a = direction_state(self.con, self.b['name'])
        return {'approved': 'الاتجاه الموافق عليه', 'refused': 'اتجاه رفضه صاحب الوكالة', 'changed': 'الاتجاه، وتغيّر بعد جواب صاحب الوكالة: لم يوافق على هذه النسخة'}.get(state, 'مسودة اتجاه لم يوافق عليها صاحب الوكالة بعد'), filled(self.home / 'direction.md')

    def s_channels(self):
        doc = text(core.ENGINE / 'knowledge' / 'دستور الوكالة.md')
        part = lambda name: (re.search(rf'### {name}.*?(?=\n### |\n## |\Z)', doc, re.S) or [''])[0]
        lines = lambda t: [l for l in t.split('\n') if l.startswith('| **')]
        who, table = lines(part('من يعرف الجواب؟')), lines(part('أين نبحث؟'))
        if not who:
            return 'أين نبحث', ''

        def match(t):
            words = [w.removeprefix('ال') for w in re.findall(r'\w{3,}|طب', t or '') if w not in ('صفحة', 'معرفة', 'اليوم', 'منها', 'ومنها')]
            if any(w in ('تاريخ', 'قصص', 'قصة', 'تراث', 'حضارة') for w in words):
                words = ['تاريخ']   # the history of medicine is history
            names = [(l, {x.removeprefix('ال') for x in re.findall(r'\w{3,}|طب', l.split('|')[1])}) for l in table]
            return [l for l, n in names if n & set(words)]
        mine = match(self.b['kind']) or match(self.q) or match(self.p and self.p['topic'])
        no = re.search(r'\*\*رفضت البرنامج.*', doc)
        return 'من يعرف الجواب؟ نوع المعلومة يختار المصدر، لا الكلمة الموجودة في الموضوع', '\n'.join(
            ['المعلومة | من يعرفها | لا نسأل', *who, '', *(['لهذا البزنس (النوع، السؤال، نبدأ من، لا يفيد غالباً):', *mine] if mine else ['نوع البزنس غير واضح في brand.md. اسأل المدير، أو اعمل من الجدول أعلاه.']), *([no[0]] if no else [])])

    def digest(self, f):
        t = text(f)
        m = re.search(r'## الخلاصة\n(.*?)(?=\n## |\Z)', t, re.S)
        so = re.findall(r'^.*إذن علينا.*$', t, re.M)
        return '\n'.join(filter(None, [m[1].strip() if m else '', *[s for s in so[-2:] if not m or s not in m[1]]])) or t[:400]

    def s_known(self):
        out = [f"**{f.stem}** (كُتبت {datetime.fromtimestamp(f.stat().st_mtime):%Y-%m-%d}){self.shaky(f)}:\n{self.digest(f)}" for f in sorted((self.home / 'studies').glob('*.md'))]
        return 'ما نعرفه من قبل، فلا تعد بحثه إلا إذا قدم', '\n\n'.join(out)

    def s_people(self):
        parts = []
        for i, f in enumerate(sorted((self.home / 'studies').glob('*.md'), key=lambda f: (-f.stat().st_mtime, f.name))):   # newest first: what does not fit is the oldest
            said = re.sub(r'^## ما يكرره الجميع.*?(?=\n## |\Z)', '', text(f), flags=re.S | re.M)   # what rivals write is not what people say
            quotes, lost = re.findall(r'^.*(?:"[^"]{6,}"|«[^»]{6,}»).*$', said, re.M), find.orphans(self.b['name'], said)
            quotes = [q + ' (بلا أصل محفوظ: لا تنقله على لسان أحد)' if any(o in q for o in lost) else q for q in quotes]   # nobody may put words in people's mouths
            parts.append(('' if quotes and '## الخلاصة' not in text(f) else (f'({f.stem}{self.shaky(f)})\n' if self.shaky(f) else '') + self.digest(f)) + ('\n\nبكلماتهم، الأحدث أخيراً:\n' + '\n'.join(quotes[-14 if i == 0 else -7:]) if quotes else ''))
        return 'الناس كما تكلموا', '\n\n'.join(parts)

    def s_brief(self):
        return 'التكليف', filled(self.d / 'brief.md') if self.d else ''

    def s_promotion(self):   # what an ad must achieve, for whoever draws it
        m = re.search(r'^## للترويج[^\n]*\n(.*?)(?=\n## |\Z)', filled(self.d / 'brief.md'), re.S | re.M) if self.d else None
        return 'هذا العمل سيُروَّج بإعلان', m[1] if m else ''

    def s_audience(self):   # who it is for, without why we chose it
        keep = [l for l in text(self.d / 'brief.md').split('\n') if re.match(r'- (الشخص|بعده|ماذا يشعر|رسالة واحدة)', l)] if self.d else []
        return 'لمن هذا العمل', '\n'.join(l for l in keep if not re.search(r'[:؟]\s*$', l))

    def s_pass_(self):
        if not self.p:
            return 'المطلوب منك الآن', 'سؤال أو نص من المدير، بلا عمل مسجل. احكم عليه في ردك بنفس الطريقة.'
        who, what = turn(self.con, self.p)
        now_ = 'الملف النهائي: افتحه وقارنه بالجدول (الجزء 6 من المهارة).' if core.version(self.p) else 'النص، قبل أن يُصنع.' if alive(self.con, self.p, 'script.md') else 'بطاقات الاتجاهات والحقائق التي ستُبنى عليها، قبل أن يراها صاحب الوكالة.'
        if self.p['posted_at']:
            now_ = f"منشور منذ {self.p['posted_at'][:10]}. إذا وصلنا أن فيه خطأ فاقرأ الجزء 7 من المهارة."
        return 'المطلوب منك الآن', f"{what if who == 'fact-checker' else 'اتبع طلب المدير.'}\nأنت تفحص: {now_}\nالعمل: {self.p['slug']}، {core.form_line(self.p)}. يخرج للناس في: {core.going_out(self.d)}. اليوم: {core.now()[:10]}\nطريقتك: {skill('verify')}\nمجلده: {self.d.as_posix()}"

    def s_uncovered(self):
        return 'يشبه ادعاءً ولا صف له في الجدول (تخمين آلي، بعضه بريء)', '\n'.join('- ' + l[:200] for l in list(dict.fromkeys(uncovered(self.d)))[:25]) if self.d else ''

    def ledger(self, good):
        """What the fact-checker decided for this brand before, one line for each claim, the last word only."""
        rs = self.con.execute('SELECT c.*, p.slug FROM claims c LEFT JOIN posts p ON p.id=c.post_id WHERE c.id IN (SELECT MAX(id) FROM claims WHERE brand=? GROUP BY claim) AND (? IS NULL OR c.post_id<>?) ORDER BY c.id DESC', (self.b['name'], self.p and self.p['id'], self.p and self.p['id'])).fetchall()
        return [r for r in map(dict, rs) if (r['verdict'] == 'صحيح') == good and not (good and core.expired(r))]

    def s_proven(self):
        return 'أثبتناه من قبل لهذا البراند (بنفس الكلمات فقط)', '\n'.join(f"- {r['claim']} | {r['source']} | «{r['proof']}» | فُحص {r['at'][:10]}" + (f"، صحيح حتى {r['until']}" if r['until'] else '') for r in self.ledger(True))

    def s_refused(self):
        return 'رفضناه من قبل، فلا يعود بلا دليل جديد', '\n'.join(f"- [{r['verdict']}] {r['claim']}. {r['note']} ({r['at'][:10]})" for r in self.ledger(False) if not re.match(r'\s*اسأل صاحب البراند', r['note'] or ''))

    def s_facts(self):
        ok = [r for r in read_rows(self.d / 'facts.csv') if (r.get('verdict') or '').strip() in ('', 'صحيح')] if self.d else []
        return 'الحقائق المسموحة (ما ليس هنا لا يُكتب على أنه حقيقة. وما لم يُدقق بعد لا يراه أحد خارجنا)', '\n'.join(f"- [{(r.get('verdict') or '').strip() or 'لم يُدقق بعد'}] {r['claim']}" + (f" ({r['note']})" if r.get('note') else '') for r in ok)

    def s_claims(self):
        rs = sorted(enumerate(read_rows(self.d / 'facts.csv'), 1), key=lambda x: not core.expired(x[1]) and bool((x[1].get('verdict') or '').strip())) if self.d else []   # what waits comes first
        return 'جدول الادعاءات: رقمه، الحكم | الادعاء | المصدر | ملاحظة', '\n'.join(f"{i}. {(r.get('verdict') or '').strip() or 'بلا حكم'}{'، انتهى وقته' if core.expired(r) else ''} | {r['claim']} | {r.get('source') or 'بلا مصدر'} | {r.get('note') or ''}" + (f" | «{r['proof']}»" if r.get('proof') else '') + (f" | حتى {r['until']}" if r.get('until') else '') for i, r in rs)

    def s_words(self):
        if not self.d:
            return 'النص', ''
        post = core.read_json(self.d / 'post.json')
        parts = [text(self.d / 'script.md')]
        if not parts[0] and not core.version(self.p):   # before the choice, the words still live inside the directions
            parts += [text(f) for f in sorted((self.d / 'directions').glob('*.md'))]
        parts.append(f"نص المنشور: {post.get('caption') or 'لم يُكتب'}\nالهاشتاقات: {'، '.join(post.get('hashtags') or []) or 'لا'}\nالموعد: {post.get('when') or 'لم يحدد'}\nفيه شيء مصنوع بالذكاء ويبدو حقيقياً: {post.get('looks_real_and_made_by_ai')}\nوسم الذكاء: {post.get('ai_label')}" + (f"\nيضيفه صاحب الوكالة من الهاتف: {post['on_phone']}" if post.get('on_phone') else ''))
        return 'كلام العمل', '\n\n'.join(filter(None, parts))

    def s_gate(self):
        why = gates.gate(self.con, self.p, 'produce') if self.p else []
        if self.p and not self.p['kind']:
            return 'المسموح الآن', 'النوع لم يُختر بعد، ومقاس الرسم وطريقته يتوقفان عليه. لا ترسم. أخبر المدير أن الدور على creative.'
        return 'المسموح الآن', 'لم يختر صاحب الوكالة الشكل بعد: عينات في directions/ فقط.' if why else 'اختار صاحب الوكالة الشكل: اصنع الأصلي في project/ و out/.' if self.p else ''

    def s_picked(self):
        c = self.p and core.one(self.con, 'SELECT * FROM choices WHERE post_id=? AND picked IS NOT NULL ORDER BY id DESC LIMIT 1', self.p['id'])
        a = self.p and gates.last_approval(self.con, self.p, 'look')
        if not c or not a or a['answer'] != 'yes':
            return 'ما اختاره صاحب الوكالة', ''
        pics = [f.as_posix() for f in sorted((self.d / 'directions').glob('picked*'))]
        return 'ما اختاره صاحب الوكالة', f"اختار: {c['picked']}\nقال: «{a['words']}»" + ('\nصورته: ' + '، '.join(pics) if pics else '')

    def s_look(self):
        look = core.read_json(self.d / 'look.json') if self.d else {}
        t = look.get('template') and core.read_json(self.home / 'templates' / str(look['template']) / 'template.json')
        return 'الشكل', '\n'.join(f'- {k}: {v}' for k, v in look.items()) + (f"\nالقالب يحفظ: {json.dumps(t['keeps'], ensure_ascii=False)}\nوحر كل مرة: {'، '.join(t['free_every_time'])}" if t else '')

    def s_files(self):
        have = [f.relative_to(self.home).as_posix() for f in sorted((self.home / 'assets').rglob('*')) if f.is_file() and f.name != '.gitkeep']
        return 'الملفات', f"مجلد العمل: {self.d.as_posix() if self.d else ''}\nمواد البراند: {'، '.join(have) or 'لا شيء بعد'}"

    def s_last_looks(self):
        """The identity must repeat, the composition must not: the maker has to see both."""
        out = []
        for p in self.con.execute('SELECT * FROM posts WHERE brand=? AND (? IS NULL OR id<>?) ORDER BY id DESC LIMIT 9', (self.b['name'], self.p and self.p['id'], self.p and self.p['id'])):
            d = core.work_dir(p)
            pic = next((f for f in [d / 'review' / 'بحجم الهاتف.jpg', *sorted((d / 'review').glob('*-لقطات.jpg')), *sorted(x for x in (d / 'out').glob('*') if x.suffix.lower() in SHOWN)] if f.exists()), None)
            if pic and core.version(p):
                out.append('- ' + '، '.join([core.form_line(p)] + [str(p[k]) for k in ('topic', 'opening', 'visual_language', 'vibe') if p[k]]) + f': {pic.as_posix()}')
        return 'آخر ما صنعناه، افتح صوره: الهوية تبقى، والبداية والتكوين يتغيران', '\n'.join(out[:3])

    def s_for_producer(self):
        return 'من المحلل إليك', self.from_analyst('للمنتج')

    def s_craft(self):
        size = {'reel': '1080×1920، حتى 180 ثانية، mp4 مع صوت', 'story': '1080×1920، صورة أو فيديو حتى 60 ثانية لكل لوحة، بترقيم 01، 02', 'video': '1920×1080، mp4 مع صوت', 'carousel': '1080×1350، من 2 إلى 20 صورة بترقيم 01، 02، 03', 'image': '1080×1350'}.get(self.p['kind'] if self.p else '', '')
        n = len(read_rows(core.ENGINE / 'sounds' / 'licenses.csv'))
        return 'المواصفات والعتاد', f"{core.form_line(self.p) + '. ' if self.p else ''}{size}\n{self.road() or ''}\nكيف تصنع وتنظر (اقرأه مرة): {skill('studio')}\nصوّر وقِس: python tools/shoot.py <الصفحة أو الفيديو> --kind {self.p['kind'] if self.p and self.p['kind'] else 'image'} --out {(self.d / ('directions' if gates.gate(self.con, self.p, 'produce') else 'out')).as_posix() if self.d else '<مجلد>'}\nمستوى الصوت نحو ‎-14 LUFS والقمة تحت ‎-1.\nالخطوط: {(Path.home() / 'agency-kit' / 'fonts').as_posix()}\nالأصوات: {(core.ENGINE / 'sounds').as_posix()} ({n} صوتاً برخصها)\nملاحظات تقنية عند الحاجة: agency.py doc \"أين تعمل\" و doc \"عتاد الصوت\""

    def s_returned(self):
        no = refused_file(self.con, self.p) if self.p else None
        return 'لماذا عاد العمل', '\n'.join(filter(None, [*(('- ' + w for w in faults(self.con, self.p)) if self.p else []), faults(self.con, self.p) and self.stranger() if self.p else None, no and f"صاحب الوكالة: «{no['words']}»"]))

    def sheets(self):
        """The sheets of this version only: an old one would show a fault that is gone."""
        made = max((f.stat().st_mtime for f in (self.d / 'out').rglob('*') if f.is_file()), default=0)
        return [f.as_posix() for f in sorted((self.d / 'review').glob('*.jpg')) if f.stat().st_mtime >= made]

    def s_cold(self):
        cmd = f'python tools/agency.py %s "{self.b["name"]}" "{self.p["slug"]}"'
        return 'انظر أولاً. النص والفكرة يصلانك بعد أن تكتب ما رأيته', '\n'.join([
            'الملفات:', self.s_final()[1], 'صور منها بحجم الهاتف:', '\n'.join('- ' + f for f in self.sheets()) or f"- لا يوجد بعد. شغّل: {cmd % 'check'}",
            '', f'كيف تنظر: {skill("judge")}، الجزء 1. لا تفتح أي ملف آخر من مجلد العمل قبل ذلك.',
            f"ثم اكتب ما رأيته: {cmd % 'saw'} --text \"ما هذا: … ماذا يحدث: … ماذا بقي في ذهني: … ما لم أفهمه: …\"", 'ثم خذ هذه الحقيبة مرة أخرى.'])

    def s_stills(self):
        pics = [f.as_posix() for f in sorted((self.d / 'directions').glob('*')) if f.suffix.lower() in SHOWN]
        return 'لا يوجد ملف نهائي: انظر إلى هذه الصور وأجب في ردك فقط، بلا verdict', '\n'.join('- ' + f for f in pics)

    def s_saw(self):
        r = self.p and core.cold_look(self.con, self.p)
        return 'ما رأيته قبل أن تقرأ. قارنه بما أردناه', r['why'] if r else ''

    def stranger(self):
        """For whoever repairs it: what somebody who knew nothing understood."""
        r = core.one(self.con, "SELECT why FROM verdicts WHERE post_id=? AND kind='saw' AND version=? ORDER BY id DESC LIMIT 1", self.p['id'], core.version(self.p)) if self.p else None
        return r and f"شخص رآه أول مرة، قبل أن يقرأ شيئاً، قال: «{r['why']}»"

    def s_asked(self):
        """The last refusal of an earlier version: was it cured? Without it each judge would ask for something new, without end."""
        if not self.p:
            return 'ما طُلب إصلاحه في النسخة السابقة', ''
        last = lambda q: core.one(self.con, q + ' AND version<>? ORDER BY id DESC LIMIT 1', self.p['id'], core.version(self.p))
        r, no = last("SELECT * FROM verdicts WHERE post_id=? AND kind='review'"), last("SELECT * FROM approvals WHERE post_id=? AND what='publish' AND answer='no'")
        return 'ما طُلب إصلاحه في النسخة السابقة: هل صُلح؟', '\n'.join(filter(None, [r and not r['passed'] and f"- المراجع: {r['why']}", no and f"- صاحب الوكالة: «{no['words']}»"]))

    def s_misses(self):
        rs = self.con.execute("""SELECT a.words, v.why, p.slug FROM approvals a JOIN posts p ON p.id=a.post_id JOIN verdicts v ON v.id=(SELECT MAX(id) FROM verdicts WHERE post_id=a.post_id AND kind='review' AND version=a.version)
            WHERE a.brand=? AND a.what='publish' AND a.answer='no' AND v.passed=1 ORDER BY a.id DESC LIMIT 5""", (self.b['name'],))
        return 'مرّرته أنت ثم رفضه صاحب الوكالة', '\n'.join(f"- {r['slug']}: قلت «{r['why']}»، وقال «{r['words']}»" for r in rs)

    def s_for_reviewer(self):
        return 'من المحلل إليك', self.from_analyst('للمراجع')

    def s_final(self):
        files = [f.as_posix() for f in sorted((self.d / 'out').rglob('*')) if f.is_file()] if self.d and (self.d / 'out').exists() else []
        return 'الملف النهائي، افتحه أولاً', '\n'.join('- ' + f for f in files)

    def s_licences(self):
        return 'مصادر الصور والأصوات', '\n'.join(f"- {r['file']}: {r.get('source') or 'بلا مصدر'}، الرخصة: {r.get('licence') or 'غير مكتوبة'}" for r in read_rows(self.d / 'media.csv')) if self.d else ''

    def s_openings(self):
        ps = self.con.execute('SELECT * FROM posts WHERE brand=? AND posted_at IS NOT NULL ORDER BY posted_at DESC LIMIT 3', (self.b['name'],)).fetchall()
        return 'بدايات آخر ثلاثة منشورات، حتى لا نكررها', '\n'.join(f"- {p['opening'] or '؟'}" for p in ps)

    def s_recent(self):
        ps = self.con.execute('SELECT * FROM posts WHERE brand=? AND (? IS NULL OR id<>?) ORDER BY id DESC LIMIT 9', (self.b['name'], self.p and self.p['id'], self.p and self.p['id'])).fetchall()
        got = {r['id']: r['strength'] for r in results.scored(self.con, self.b['name']) if r['strength'] and not r['paid']}
        return 'آخر أعمالنا، حتى لا نكررها', '\n'.join('- ' + '، '.join([core.form_line(p)] + [str(p[k]) for k in ('topic', 'opening', 'visual_language', 'vibe') if p[k]]) + (f" ({got[p['id']]:.1f} ضعف المعتاد)" if p['id'] in got else '') for p in ps)

    def s_taste(self):
        refused = lambda c: core.one(self.con, "SELECT 1 FROM approvals WHERE post_id=? AND what='look' AND answer='no' AND at>=?", c['post_id'], c['made_at'])
        out = [f"- عرضنا {'، '.join(json.loads(c['shown']))}. " + (f"اختار: {c['picked']}" if c['picked'] else 'رفضها كلها' if refused(c) else 'لم يختر بعد') for c in self.con.execute('SELECT * FROM choices WHERE brand=? ORDER BY id DESC LIMIT 6', (self.b['name'],))]
        out += [f"- {'رفض' if a['answer'] == 'no' else 'وافق'} ({a['what']}): «{a['words']}»" for a in self.con.execute("SELECT * FROM approvals WHERE brand=? AND what IN ('look', 'publish', 'direction') ORDER BY id DESC LIMIT 6", (self.b['name'],))]
        return 'ذوق صاحب الوكالة كما قاله', '\n'.join(out)

    def s_templates(self):
        return 'القوالب المحفوظة', '\n'.join(f"- {t['name']}: {t['look']}" for t in self.con.execute('SELECT * FROM templates WHERE brand=?', (self.b['name'],)))

    def s_numbers(self):
        r = results.advise(self.con, self.b['name'])
        if r['posts'] < 5:
            return 'أرقامنا', f"{r['posts']} منشور بأرقام. لا يكفي لأي حكم، فلا تقل إن الأرقام تقول شيئاً."
        out = []
        for by, t in (('views', 'ما جذب (المشاهدة)'), ('send', 'ما أُرسل'), ('order', 'ما باع (الطلبات)')):   # three questions, three winners
            good = [v for v in results.advise(self.con, self.b['name'], by=by)['values'] if v['posts'] >= 3 and v['fair'] > 1][:3]
            out.append(f'{t}: ' + ('لا فائز واضح بعد' if not good else '\n' + '\n'.join(self.value_line(v) for v in good)))
        return f"أرقامنا، من {r['posts']} منشوراً", '\n'.join(out)

    def value_line(self, v):
        return (f"- {v['what']} = {v['value']}: {v['fair']} ضعف المعتاد (تقدير عادل)، {v['posts']} منشور، {'؟' if v['orders'] is None else v['orders']} طلب، الثقة {v['trust']}، الحظ وحده {v.get('luck', '؟')}%" + (f"، وقد يكون السبب {v['might_be'][0]['what']} = {v['might_be'][0]['value']}" if v['might_be'] else ''))

    def s_report(self):
        s = results.scored(self.con, self.b['name'])[-20:][::-1]
        look = lambda r: '، '.join(f'{t} {r[k]}' for k, t in (('ask', 'يطلب'), ('visual_language', 'الشكل'), ('vibe', 'الفايب'), ('sound', 'الصوت'), ('hour', 'الساعة')) if r[k])
        out = [f"- {'[أرقامه مدفوعة، ليست لك] ' if r['paid'] else ''}{signs(r)}، {look(r)}" + (f"، بدأ إعلانه {r['paid_at'][:10]}" if r['paid_at'] else '') + f". مجلده {core.work_dir(r).name}. {r['url'] or 'بلا رابط'}" for r in s]
        have, early = {r['id'] for r in s}, []
        for p in self.con.execute('SELECT * FROM posts WHERE brand=? AND posted_at IS NOT NULL ORDER BY posted_at DESC LIMIT 20', (self.b['name'],)).fetchall():
            m = core.one(self.con, 'SELECT * FROM metrics WHERE post_id=? ORDER BY read_at DESC LIMIT 1', p['id'])
            if p['id'] not in have:   # not comparable, but not hidden either
                early.append(f"- {p['slug']} ({p['posted_at'][:10]}): " + ('بلا أي أرقام' if not m else f"بعد {m['age_h'] / 24:.0f} يوم: " + '، '.join(f"{'؟' if m[k] is None else format(m[k], 'g')} {t}" for k, t in (('views', 'مشاهدة'), ('messages', 'رسالة'), ('orders', 'طلب')))))
        return 'المنشورات بعد 7 أيام (والستوري بعد يوم)، الأحدث أولاً', '\n'.join(([f'المجلدات في {(self.home / "content").as_posix()}'] if out else []) + (['ليست للمقارنة بعد:', *early] if early else []) + out)

    def s_gaps(self):
        return 'انتبه قبل أن تفسّر', '\n'.join(results.gaps(self.con, self.b['name']))

    def s_account(self):
        f = self.con.execute('SELECT f.*, p.slug FROM funnel f JOIN posts p ON p.id=f.post_id WHERE f.brand=? ORDER BY f.id DESC LIMIT 8', (self.b['name'],)).fetchall()
        app = [f"- {r['slug']}: " + '، '.join(f'{t} {r[k]}' for k, t in (('opened', 'فتح الصفحة'), ('installed', 'حمّل'), ('first_result', 'وصل لأول نتيجة'), ('paid', 'دفع')) if r[k] is not None) for r in f]
        return 'الحساب نفسه', '\n'.join(results.account_lines(self.con, self.b['name']) + (['رحلة التطبيق:', *app] if app else []))

    def from_analyst(self, *heads):   # each expert hears only the part written for it
        last = report_files(self.b['name'])[-1:]
        got = [(f'{h}:\n' if len(heads) > 1 else '') + m[1].strip() for h in heads if last and (m := re.search(rf'^## {h}[^\n]*\n(.*?)(?=\n## |\Z)', text(last[0]), re.S | re.M)) and m[1].strip()]
        return f'(تقرير {last[0].stem})\n' + '\n'.join(got) if got else ''

    def s_for_creative(self):
        return 'من المحلل إليك', self.from_analyst('للمبدع', 'التجربة القادمة')

    def s_for_ads(self):
        return 'من المحلل إليك', self.from_analyst('لخبير الإعلانات')

    def s_for_manager(self):
        return 'من المحلل إليك', self.from_analyst('الخلاصة', 'للمدير', 'التجربة القادمة')

    def s_last_report(self):
        return 'تقريرك السابق', self.from_analyst('الخلاصة', 'لماذا', 'التجربة القادمة')

    def s_bets(self):
        results.judge_predictions(self.con, self.b['name'])
        out = [f"- {q['slug']}: توقعنا {q['metric']} ≥ {q['at_least']:g} بنسبة {q['chance']}%، لأن: {q['reason'] or '؟'}. " + ('لم يُحسم' if q['hit'] is None else 'أصبنا' if q['hit'] else f"أخطأنا ({q['actual']:.2f})") for q in self.con.execute('SELECT q.*, p.slug FROM predictions q JOIN posts p ON p.id=q.post_id WHERE q.brand=? ORDER BY q.id DESC LIMIT 12', (self.b['name'],))]
        return 'ما كتبناه قبل النشر', '\n'.join(out)

    def s_campaigns(self):
        over = [f.stem for f in ad_files(self.b['name']) if re.search(r'^[\s>*-]*الحالة\s*:[\s*]*(انته|ملغ)', text(f), re.M)][-3:]
        return 'الحملات الممولة', '\n'.join(campaign_lines(self.b['name']) + ([f"- انتهت: {'، '.join(over)}"] if over else []))

    def s_ad_lessons(self):   # how paid results reach whoever writes the next piece
        out = [m[1].strip() for f in reversed(ad_files(self.b['name'])) if (m := re.search(r'^## ما تعلمناه للمحتوى[^\n]*\n(.*?)(?=\n## |\Z)', text(f), re.S | re.M)) and m[1].strip()]
        return 'ماذا علّمتنا الإعلانات عن المحتوى', '\n'.join(out[:4])

    def s_money(self):
        a = core.one(self.con, "SELECT * FROM approvals WHERE brand=? AND what='spend' ORDER BY id DESC LIMIT 1", self.b['name'])
        return 'المبلغ الموافق عليه', f"{a['amount']:g} {a['currency'] or ''}، بتاريخ {a['at'][:10]}، قال: «{a['words']}». قد يكون لحملة سابقة: تأكد قبل أن تحسبه." if a and a['answer'] == 'yes' else 'لا شيء بعد'

    def s_candidates(self):
        """Organic posts with every sign that matters for choosing what to promote."""
        s = sorted((r for r in results.scored(self.con, self.b['name']) if not r['paid']), key=lambda r: (-(r['orders'] or 0), -(r['strength'] or 0)))
        best = s[:6] + [r for r in sorted(s, key=lambda r: -(r['strength'] or 0))[:4] if r not in s[:6]]
        out = []
        for r in best:
            music = '، '.join(f"{m['file']}: {m.get('licence') or 'رخصة غير مكتوبة'}" for m in read_rows(core.work_dir(r) / 'media.csv')) or 'غير مسجّل'
            out.append(f"- {signs(r)}. الصوت والصور: {music}. {r['url'] or 'بلا رابط'}")
        if len(s) > len(best):
            out.append(f'- و{len(s) - len(best)} غيرها أضعف في الطلبات والمشاهدات: ' + '، '.join(r['slug'] for r in s if r not in best))
        return 'المنشورات المرشحة للترويج، بأرقامها العادية', '\n'.join(out)

    def s_lessons(self):
        q = 'SELECT * FROM lessons WHERE (brand=? OR brand IS NULL) AND dropped IS NULL ORDER BY hits DESC, id DESC LIMIT 8'
        return 'دروس تعلمناها', '\n'.join(f"- [{results.lesson_level(r)}{'' if r['brand'] else '، عام'}، رقم {r['id']}] {r['text']}" for r in self.con.execute(q, (self.b['name'],)))


def pack(con, expert, brand, post=None, question=None):
    """-> (the bag as text, [(part, characters)], [parts that are empty])"""
    names, out = BAGS[expert][0], Bag(con, brand, post, question)
    if expert == 'reviewer' and post:
        names = STILLS if not core.version(post) else names if core.cold_look(con, post) else COLD
    body, sizes, empty = [], [], []
    for n in names:
        title, t = getattr(out, 's_' + n)()
        t = (t or '').strip()
        if not t:
            empty.append(title.split('،')[0].split('(')[0].strip())
            continue
        cap = 16000 if n == 'words' else CLIP.get(n, 3000)   # whoever judges or draws the words must see all of them
        if len(t) > cap:
            t = t[:cap].rsplit('\n', 1)[0] + '\n… (قُصّ هنا، والباقي في الملف نفسه' + (f': {out.d.as_posix()}' if out.d else '') + ')'
        body.append(f'## {title}\n{t}')
        sizes.append((title, len(t)))
    return '\n\n'.join(body), sizes, empty
