import json
from datetime import datetime, timedelta

from base import Base, G
import core


class Week(Base):
    """One yes to the plan, the team works and judges alone, one yes to the finished week, and each piece goes out at its hour."""
    BR = 'قهوة نهر'

    def at(self, hours):
        return (datetime.now() + timedelta(hours=hours)).isoformat(timespec='seconds')

    def turn(self, slug):
        return next(l for l in self.run_('status', self.BR).split('\n') if l.startswith(f'- {slug}:'))

    def add(self, slug, idea, hours):
        self.run_('idea', 'add', self.BR, '--text', idea, '--why', 'سؤال زبون', '--kind', 'reel', '--style', 'قصة', '--fit', 'حركة')
        n = core.one(core.db(), 'SELECT MAX(id) FROM ideas')[0]
        self.run_('work', 'new', self.BR, slug, '--idea', n)
        d = core.work_dir(core.need_post(core.db(), self.BR, slug)); (d / 'brief.md').write_text('- الشخص: طالب', encoding='utf-8')
        self.run_('plan', 'add', self.BR, slug, '--at', self.at(hours))
        return d

    def first(self):   # the brand's first look, chosen with the eyes
        self.work('أول'); self.look('أول')
        con = core.db(); con.execute("UPDATE posts SET posted_at='2026-01-01T10:00:00'"); con.commit()

    def yes(self, words='موافق على الأسبوع'):
        self.says(words); return self.run_('approve', 'plan', self.BR, '--words', words)

    def make(self, d, script='كلام\nحقائق للتدقيق: لا شيء', **post):
        (d / 'script.md').write_text(script, encoding='utf-8'); (d / 'look.json').write_text('{"vibe": "هادئ"}', encoding='utf-8')
        (d / 'post.json').write_text(json.dumps({'caption': 'أرسله', **post}, ensure_ascii=False), encoding='utf-8')
        (d / 'out').mkdir(exist_ok=True); (d / 'out/a.mp4').write_bytes(b'film')

    def pass_(self, slug, kinds=('check', 'review'), ok=1):
        con = core.db(); p = core.need_post(con, self.BR, slug)
        for k in kinds:
            core.put(con, 'verdicts', brand=self.BR, post_id=p['id'], kind=k, passed=ok, why='الثانية 3: الحرف مقطوع', version=core.version(p), at=core.now())
        if not core.one(con, 'SELECT 1 FROM predictions WHERE post_id=?', p['id']):
            core.put(con, 'predictions', brand=self.BR, post_id=p['id'], metric='views', at_least=1, chance=50, made_at=core.now())

    def test_one_yes_covers_the_week(self):
        self.first(); self.add('ا', 'الكوب الذي يعود', 30); self.add('ب', 'رسالة لصاحب البيت', 60)
        self.assertIn('approve plan', self.turn('ا')); self.run_('gate', self.BR, 'ا', 'produce', ok=False)
        self.yes()
        for s in ('ا', 'ب'):
            self.run_('gate', self.BR, s, 'produce'); self.assertIn('creative. اكتب script.md', self.turn(s)); self.assertIn('اختر الشكل بنفسك', self.turn(s))
        self.assertEqual(self.run_('plan', 'show', self.BR).count('[وافق]'), 2)
        self.run_('plan', 'add', self.BR, 'ا', '--at', self.at(40)); self.run_('gate', self.BR, 'ا', 'produce')   # another hour is the same idea
        self.run_('idea', 'add', self.BR, '--text', 'فكرة لم يرها', '--why', 'س', '--kind', 'reel', '--style', 'قصة', '--fit', 'س')
        self.run_('idea', 'take', self.BR, core.one(core.db(), 'SELECT MAX(id) FROM ideas')[0], '--work', 'ا')
        self.assertIn('تغيّرت فكرته', self.turn('ا')); self.run_('gate', self.BR, 'ا', 'produce', ok=False)

    def test_the_first_look_is_still_chosen_with_the_eyes(self):
        self.add('ا', 'الكوب الذي يعود', 30); self.yes()
        self.run_('gate', self.BR, 'ا', 'produce', ok=False); self.assertIn('اقترح اتجاهات', self.turn('ا'))

    def test_a_no_to_one_work_leaves_the_rest(self):
        self.first(); self.add('ا', 'الكوب الذي يعود', 30); self.add('ب', 'رسالة لصاحب البيت', 60)
        self.says('الثاني لا'); self.run_('approve', 'plan', self.BR, '--work', 'ب', '--words', 'الثاني لا', '--answer', 'no'); self.yes()
        self.run_('gate', self.BR, 'ا', 'produce'); self.run_('gate', self.BR, 'ب', 'produce', ok=False); self.assertIn('الثاني لا', self.turn('ب'))

    def test_an_old_yes_is_not_for_a_new_plan(self):
        self.first(); self.says('موافق على الأسبوع', at='2020-01-01T00:00:00'); self.add('ا', 'الكوب الذي يعود', 30)
        self.assertIn('لم أجد', self.run_('approve', 'plan', self.BR, '--words', 'موافق على الأسبوع', ok=False))

    def test_an_alarm_is_not_the_owner(self):
        n = lambda: core.one(core.db(), 'SELECT COUNT(*) FROM owner_words')[0]
        for t in ('[موعد تلقائي] موافق، انشر', '<scheduled-task name="x">موافق</scheduled-task>'):
            G.remember({'hook_event_name': 'UserPromptSubmit', 'prompt': t})
        self.assertEqual(n(), 0)
        G.remember({'hook_event_name': 'UserPromptSubmit', 'prompt': 'موافق'}); self.assertEqual(n(), 1)

    def test_nothing_to_check_needs_no_fact_checker(self):
        self.first(); d = self.add('ا', 'الكوب الذي يعود', 30); self.yes(); self.make(d); self.pass_('ا')
        self.assertNotIn('المدقق', self.run_('gate', self.BR, 'ا', 'publish', ok=False))
        self.make(d, caption='أفضل قهوة في بغداد'); self.pass_('ا'); self.assertIn('المدقق', self.run_('gate', self.BR, 'ا', 'publish', ok=False))
        self.make(d); self.pass_('ا', ('facts',), 0); self.assertIn('المدقق', self.run_('gate', self.BR, 'ا', 'publish', ok=False))   # his no always counts
        con = core.db(); con.execute("DELETE FROM verdicts WHERE kind='facts'"); con.execute("UPDATE brands SET kind='عيادة أسنان'"); con.commit()
        self.assertIn('المدقق', self.run_('gate', self.BR, 'ا', 'publish', ok=False))

    def test_after_three_refusals_the_owner_decides(self):
        self.first(); d = self.add('ا', 'الكوب الذي يعود', 30); self.yes(); self.make(d)
        for n in range(3):
            (d / 'out/a.mp4').write_bytes(b'%d' % n); self.pass_('ا', ('check',)); self.pass_('ا', ('review',), 0)
            if n < 2: self.assertIn('المراجع', self.run_('gate', self.BR, 'ا', 'publish', ok=False))
        self.assertIn('manager. اعرضه', self.turn('ا')); self.assertIn('الحرف مقطوع', self.turn('ا'))
        self.run_('gate', self.BR, 'ا', 'publish', ok=False)   # his yes is still needed
        self.says('انشره كما هو'); self.run_('approve', 'publish', self.BR, '--work', 'ا', '--words', 'انشره كما هو'); self.run_('gate', self.BR, 'ا', 'publish')

    def test_the_week_is_shown_together(self):
        self.first(); a = self.add('ا', 'الكوب الذي يعود', 90); b = self.add('ب', 'رسالة لصاحب البيت', 120); self.yes()
        self.make(a); self.pass_('ا'); self.assertIn('ينتظر بقية الأسبوع', self.turn('ا'))
        self.run_('plan', 'add', self.BR, 'ا', '--at', self.at(20)); self.assertIn('اعرضه', self.turn('ا'))   # too close to wait
        self.run_('plan', 'add', self.BR, 'ا', '--at', self.at(90)); self.make(b); self.pass_('ب')
        for s in 'اب': self.assertIn('اعرضه', self.turn(s))
        self.says('كلهم تمام، انشروا'); self.run_('approve', 'publish', self.BR, '--work', 'ا', '--work', 'ب', '--words', 'كلهم تمام، انشروا')
        for s in 'اب': self.assertIn('مجدول', self.turn(s))

    def test_the_calendar_refuses_nonsense(self):
        self.first(); self.work('ا')
        for bad in ('2020-01-01T10:00', 'غداً', '2030-01-01', '2030-01-01T10:00+03:00'):
            self.run_('plan', 'add', self.BR, 'ا', '--at', bad, ok=False)
        self.run_('plan', 'add', self.BR, 'ا', '--at', self.at(30)); self.assertIn('فكرة', self.run_('approve', 'plan', self.BR, '--words', 'نعم', ok=False))
        self.run_('plan', 'drop', self.BR, 'ا'); self.assertIn('لا يوجد شيء', self.run_('plan', 'show', self.BR))
