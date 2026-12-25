
from base import Base
import core, gates


class Approval(Base):
    def test_no_production_before_the_owner_chooses(self):
        d = self.work()
        f = str(d / 'project' / 'index.html')
        self.assertIn('لا يبدأ الإنتاج', self.judge('Write', file_path=f) or '')
        self.assertIn('لا يبدأ الإنتاج', self.judge('Bash', command=f'cp a.mp4 "{(d / "out").as_posix()}/a.mp4"') or '')
        self.assertIn('لا يبدأ الإنتاج', self.judge('Bash', command=f'cp a.mp4 "brands/قهوة نهر/content/{d.name}/out/a.mp4"') or '')
        self.assertIsNone(self.judge('Write', file_path=str(d / 'directions' / 'a.html')))
        self.assertIsNone(self.judge('Write', file_path=str(d / 'brief.md')))
        self.look()
        self.assertIsNone(self.judge('Write', file_path=f))

    def test_unregistered_work_is_stopped(self):
        self.assertIn('غير مسجّل', self.judge('Write', file_path=str(self.h / 'brands/قهوة نهر/content/x/out/a.mp4')))

    def test_approval_needs_the_owners_own_words(self):
        self.work()
        self.says('نعم موافق', at='2020-01-01T00:00:00')
        self.assertIn('لم نعرض', self.run_('approve', 'look', 'قهوة نهر', '--work', 'w', '--words', 'نعم موافق', ok=False))
        self.run_('choose', 'قهوة نهر', 'w', '--shown', 'أ|ب', '--suggest', 'أ', '--why', 'س', '--basis', 'إحساس', '--sure', 40)
        self.assertIn('لم أجد', self.run_('approve', 'look', 'قهوة نهر', '--work', 'w', '--words', 'نعم موافق', ok=False))

    def test_other_words_do_not_count_as_a_yes(self):
        self.work()
        self.run_('choose', 'قهوة نهر', 'w', '--shown', 'أ|ب', '--suggest', 'أ', '--why', 'س', '--basis', 'إحساس', '--sure', 40)
        self.says('خلّيني أفكر')
        self.assertIn('لم أجد', self.run_('approve', 'look', 'قهوة نهر', '--work', 'w', '--words', 'نعم موافق', ok=False))
        self.run_('gate', 'قهوة نهر', 'w', 'produce', ok=False)

    def test_a_no_after_a_yes_stops_again(self):
        self.work(); self.look()
        self.says('لا، غيّره')
        self.run_('approve', 'look', 'قهوة نهر', '--work', 'w', '--words', 'لا، غيّره', '--answer', 'no')
        self.run_('gate', 'قهوة نهر', 'w', 'produce', ok=False)

    def test_reason_comes_before_not_after(self):
        d = self.work(); self.look()
        con = core.db(); con.execute("UPDATE posts SET posted_at='2026-12-01T10:00:00'"); con.commit()
        self.assertIn('قبل النشر', self.run_('choose', 'قهوة نهر', 'w', '--shown', 'أ', '--suggest', 'أ', '--why', 'س', '--basis', 'إحساس', '--sure', 40, ok=False))
        self.assertIn('قبل النشر', self.run_('predict', 'قهوة نهر', 'w', '--at-least', 2, '--chance', 30, '--why', 'س', ok=False))

    def test_money_needs_a_figure_the_owner_said(self):
        self.says('ادفع لا مشكلة')
        self.run_('approve', 'spend', 'قهوة نهر', '--words', 'ادفع لا مشكلة', ok=False)
        self.assertIn('المبلغ', self.run_('approve', 'spend', 'قهوة نهر', '--words', 'ادفع لا مشكلة', '--amount', 50000, ok=False))
        self.says('موافق على ٥٠,٠٠٠ دينار')
        self.run_('approve', 'spend', 'قهوة نهر', '--words', 'موافق على', '--amount', 50000, '--currency', 'IQD')
        con = core.db()
        self.assertTrue(gates.spend_allowed(con, 'قهوة نهر', 50000))
        self.assertFalse(gates.spend_allowed(con, 'قهوة نهر', 50001))
