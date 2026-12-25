import json, re
from datetime import datetime, timedelta

from base import STUDY, Base, G, ROOT
import agency, core, find


class Manager(Base):
    """The main conversation: it knows what waits, asks the owner, briefs without leading, and leaves each craft to its expert."""
    def bag(self, who='manager'):
        return self.run_('pack', who, 'قهوة نهر')

    def fill(self, name, old, new):
        f = self.h / 'brands' / 'قهوة نهر' / name
        f.write_text(f.read_text(encoding='utf-8').replace(old, new), encoding='utf-8')
        return f

    def direct(self, idea='القهوة قبل الدوام'):
        return self.fill('direction.md', '- الفكرة الواحدة:', f'- الفكرة الواحدة: {idea}')

    def call(self, who, prompt):
        return G.judge({'tool_name': 'Agent', 'tool_input': {'subagent_type': who, 'prompt': prompt}, 'session_id': 's', 'cwd': str(self.h)})

    def main(self, tool, **i):
        return G.judge({'tool_name': tool, 'tool_input': i, 'session_id': 's', 'cwd': str(self.h)})

    def test_a_new_brand_says_its_next_step(self):
        step = lambda: next((l for l in self.run_('status').split('\n') if l.startswith('- البراند نفسه')), '')
        self.assertIn('ماذا يبيع', step())
        self.fill('brand.md', '- ماذا يبيع أو يقدم، وبكم:', '- ماذا يبيع أو يقدم، وبكم: قهوة بـ3000')
        self.assertIn('الدور على researcher', step())
        (self.h / 'brands' / 'قهوة نهر' / 'studies' / 'people.md').write_text('## الخلاصة\nخوف', encoding='utf-8')
        self.assertIn('لا توجد دراسة نبني عليها', step()); self.assertIn('لم تمر من الفحص، فلا تبنِ عليها: people', self.run_('status'))
        find.keep('قهوة نهر', 'comments', 'https://www.youtube.com/watch?v=abc', '', '- (3 إعجاب) خفت تطلع مرة والله بس طلعت طيبة')
        (self.h / 'brands' / 'قهوة نهر' / 'studies' / 'people.md').write_text(STUDY, encoding='utf-8')
        self.assertIn('diagnose', step())
        self.direct()
        self.assertIn('اعرض الاتجاه', step())
        self.says('الاتجاه تمام امشوا'); self.run_('approve', 'direction', 'قهوة نهر', '--words', 'الاتجاه تمام امشوا')
        self.assertIn('مهارة week', step())
        self.work()
        self.assertEqual(step(), '')
        self.run_('question', 'add', 'قهوة نهر', '--by', 'ads', '--text', 'متى يشترون؟')
        self.assertIn('الدور على researcher. أسئلة الفريق التي تنتظره: 1', step())

    def test_a_direction_is_a_draft_until_the_owner_says_yes_to_this_text(self):
        self.says('تمام', at=(datetime.now() - timedelta(hours=1)).isoformat(timespec='seconds'))
        self.assertIn('اكتب الاتجاه', self.run_('approve', 'direction', 'قهوة نهر', '--words', 'تمام', ok=False))
        self.direct()
        for who in ('manager', 'creative', 'ads', 'analyst'):
            self.assertIn('## مسودة اتجاه لم يوافق', self.bag(who)); self.assertNotIn('## الاتجاه الموافق عليه', self.bag(who))
        self.run_('approve', 'direction', 'قهوة نهر', '--words', 'تمام', ok=False)   # said before the page was written
        self.says('موافق على هالاتجاه'); self.run_('approve', 'direction', 'قهوة نهر', '--words', 'موافق على هالاتجاه')
        self.assertIn('## الاتجاه الموافق عليه', self.bag('creative'))
        self.fill('direction.md', 'القهوة قبل الدوام', 'القهوة بعد الدوام'); self.fill('brand.md', '- ماذا يبيع أو يقدم، وبكم:', '- ماذا يبيع أو يقدم، وبكم: قهوة')
        self.assertIn('لم يوافق على هذه النسخة', self.bag('creative')); self.assertIn('تغيّر الاتجاه', self.run_('status'))

    def test_a_refused_direction_is_not_called_approved(self):
        self.direct(); self.says('لا ما يعجبني'); self.run_('approve', 'direction', 'قهوة نهر', '--answer', 'no', '--words', 'لا ما يعجبني')
        self.assertIn('## اتجاه رفضه', self.bag('ads'))

    def test_only_the_owner_answers_the_owners_question(self):
        self.run_('question', 'add', 'قهوة نهر', '--to', 'owner', '--by', 'ads', '--text', 'كم تربح من الكوب؟')
        self.assertIn('كم تربح من الكوب؟', self.bag()); self.assertIn('تنتظر صاحب الوكالة: 1', self.run_('status'))
        self.assertNotIn('كم تربح', self.bag('researcher'))
        self.assertIn('لصاحب الوكالة', self.run_('question', 'done', 'قهوة نهر', 1, '--answer', 'ألف دينار', ok=False))
        self.assertIn('لم أجد هذه الكلمات', self.run_('question', 'done', 'قهوة نهر', 1, '--words', 'ألف دينار', ok=False))
        self.says('أربح تقريباً ألف دينار'); self.run_('question', 'done', 'قهوة نهر', 1, '--words', 'أربح تقريباً ألف دينار')
        self.assertIn('قال صاحب الوكالة: «أربح تقريباً ألف دينار»', self.bag('ads'))
        self.assertNotIn('ألف دينار', self.bag('researcher')); self.assertNotIn('تنتظر صاحب الوكالة', self.run_('status'))

    def test_whoever_cannot_see_answers_still_gets_his_own(self):
        self.run_('question', 'add', 'قهوة نهر', '--to', 'owner', '--by', 'producer', '--text', 'هل تصور لنا الكوب قرب الشباك؟')
        self.says('باجر أصوره'); self.run_('question', 'done', 'قهوة نهر', 1, '--words', 'باجر أصوره')
        self.assertIn('باجر أصوره', self.bag('producer'))

    def test_he_is_not_called_and_does_not_lead(self):
        self.assertIn('لا يُستدعى', self.call('manager', 'ابدأ'))
        self.assertIn('سؤالاً مفتوحاً', self.call('researcher', 'البراند: قهوة نهر. أثبت أن الناس تحب الهيل'))
        self.assertIsNone(self.call('researcher', 'البراند: قهوة نهر. متى يشربون القهوة؟ القرار: موعد النشر'))
        for t in ('العمل w، أعجبنا كثيراً', 'العمل w. I think it looks great'):
            self.assertIn('رأي', self.call('reviewer', t))
        self.assertIn('رأي', self.call('fact-checker', 'العمل w وأنا متأكد من السعر'))
        self.assertIsNone(self.call('fact-checker', 'هل هذا صحيح: «أعتقد أن قهوتنا ممتازة»؟'))   # a quoted claim is not our opinion
        self.assertIsNone(self.call('reviewer', 'البراند: قهوة نهر، العمل: w'))
        self.assertIsNone(self.call('general-purpose', 'I think this looks great'))

    def test_two_brands_never_share_a_brief(self):
        self.run_('brand', 'new', 'قهوة', '--kind', 'مقهى'); self.run_('brand', 'new', 'متجر نور', '--kind', 'متجر')
        self.assertIn('براندان', self.call('creative', 'اكتب لـ قهوة نهر مثل متجر نور'))
        self.assertIsNone(self.call('creative', 'البراند: قهوة نهر'))   # a name inside a longer one

    def test_each_craft_stays_in_its_seat(self):
        d = self.work(); self.look()
        for f, who in ((d / 'script.md', 'creative'), (d / 'directions' / 'أ.md', 'creative'), (d / 'out' / 'a.html', 'producer'), (d.parent.parent / 'studies' / 'people.md', 'researcher'), (d.parent.parent / 'reports' / '2026-01-01.md', 'analyst')):
            self.assertIn(who, self.main('Write', file_path=str(f)) or '', f.name)
            self.assertIsNone(self.judge('Write', file_path=str(f)), f.name)
        for f in (d / 'brief.md', d.parent.parent / 'direction.md', d.parent.parent / 'brand.md'):
            self.assertIsNone(self.main('Write', file_path=str(f)), f.name)
        cmd = 'python tools/agency.py %s'
        for c, who in (('verdict "قهوة نهر" w review pass --grade 4 --why "حلو"', 'reviewer'), ('saw "قهوة نهر" w --text "كوب"', 'reviewer'), ('verdict "قهوة نهر" w facts pass --why "تمام"', 'fact-checker'), ('fact judge "قهوة نهر" w 1 --verdict صحيح', 'fact-checker')):
            self.assertIn(who, self.main('Bash', command=cmd % c) or '', c)
            as_ = lambda t: G.judge({'tool_name': 'Bash', 'tool_input': {'command': cmd % c}, 'agent_id': 'x', 'agent_type': t, 'cwd': str(self.h)})
            self.assertIsNone(as_(who), c); self.assertIn(who, as_('producer') or '', c)
        for c in ('fact list "قهوة نهر" w', 'gate "قهوة نهر" w publish', 'status'):
            self.assertIsNone(self.main('Bash', command=cmd % c), c)

    def test_the_hook_hears_when_an_expert_is_called(self):
        m = [h['matcher'] for h in json.loads((ROOT / 'hooks.json').read_text(encoding='utf-8'))['hooks']['PreToolUse']]
        self.assertTrue(any(re.fullmatch(x, 'Agent') for x in m))

    def test_what_the_manager_must_move_comes_first(self):
        self.work('قديم'); (core.work_dir(core.need_post(core.db(), 'قهوة نهر', 'قديم')) / 'brief.md').write_text('- المشكلة: س', encoding='utf-8')
        self.run_('question', 'add', 'قهوة نهر', '--by', 'ads', '--text', 'متى؟'); self.work('جديد')
        self.work('أحدث'); (core.work_dir(core.need_post(core.db(), 'قهوة نهر', 'أحدث')) / 'brief.md').write_text('- المشكلة: س', encoding='utf-8')
        b = self.bag()
        self.assertLess(b.index('- جديد'), b.index('- أحدث'))   # only he can write the brief; the others wait for creative

    def test_every_command_in_his_files_exists(self):
        known = set(next(a for a in agency.parser()._actions if a.dest == 'cmd').choices)
        t = ''.join((ROOT / f).read_text(encoding='utf-8') for f in ('agents/manager.md', 'skills/manage/SKILL.md'))
        used = set(re.findall(r'agency\.py (\w+)', t))
        self.assertTrue(used); self.assertLessEqual(used, known)
        for s in re.findall(r'(?:skill|مهارة) `(\w[\w-]*)`', t):
            self.assertTrue((ROOT / 'skills' / s / 'SKILL.md').exists(), s)
