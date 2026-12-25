import os, shutil

from base import Base
import core


class Reviewer(Base):
    """A judge who knows what we meant no longer sees what we made."""
    B = ('قهوة نهر', 'w')
    TEXT = 'رأيت كوباً وظلاً، والكوب يتحرك وحده، وبقي الظل في ذهني، ولم أفهم آخره'

    def setUp(self):
        super().setUp()
        self.d = self.work(); self.look()
        (self.d / 'script.md').write_text('سر-النص', encoding='utf-8'); (self.d / 'brief.md').write_text('- الشخص: أب متعب', encoding='utf-8')
        (self.d / 'out').mkdir(exist_ok=True); self.file(b'1')
        (core.brand_dir('قهوة نهر') / 'assets').mkdir(exist_ok=True); (core.brand_dir('قهوة نهر') / 'assets/logo.png').write_bytes(b'x')

    def file(self, x):
        (self.d / 'out/a.mp4').write_bytes(x)

    def bag(self, who='reviewer'):
        return self.run_('pack', who, *self.B)

    def test_he_looks_before_he_reads(self):
        b = self.bag()
        self.assertIn('out/a.mp4', b); self.assertIn('agency.py check', b)
        for x in ('سر-النص', 'أب متعب', 'عجبني الظل'):
            self.assertNotIn(x, b)
        self.assertIn('انظر أولاً', self.run_('verdict', *self.B, 'review', 'pass', '--grade', 4, '--why', 'واضح', ok=False))
        self.assertIn('ما رأيته فعلاً', self.run_('saw', *self.B, '--text', 'جميل', ok=False))
        self.run_('saw', *self.B, '--text', self.TEXT); b = self.bag()
        for x in ('سر-النص', 'أب متعب', 'عجبني الظل', 'ولم أفهم آخره', 'assets/logo.png'):
            self.assertIn(x, b)
        self.file(b'2'); self.assertNotIn('سر-النص', self.bag())   # another file: another first look

    def test_only_sheets_of_this_version(self):
        s = self.d / 'review'; s.mkdir(exist_ok=True); (s / 'a-لقطات.jpg').write_bytes(b'x'); (s / 'قديم.jpg').write_bytes(b'x')
        os.utime(s / 'قديم.jpg', (1, 1)); b = self.bag()
        self.assertIn('a-لقطات.jpg', b); self.assertNotIn('قديم.jpg', b)

    def test_a_verdict_says_where_and_how_good(self):
        self.run_('saw', *self.B, '--text', self.TEXT)
        v = lambda *a: self.run_('verdict', *self.B, 'review', *a, ok=False)
        self.assertIn('الدرجة', v('pass', '--why', 'واضح'))
        self.assertIn('أين بالضبط', v('fail', '--grade', 2, '--why', 'التصميم ضعيف'))
        self.assertIn('لا تمر', v('pass', '--grade', 2, '--why', 'واضح'))
        self.assertIn('تعود مرة واحدة', v('pass', '--grade', 3, '--why', 'عادي'))
        self.review('fail', 'البداية: لا شيء يوقف أحداً', grade=3); self.file(b'2')
        self.review('pass', 'سليم لكنه عادي', grade=3)   # the second time it passes, and the manager hears it is ordinary

    def test_what_he_says_reaches_the_others_and_comes_back(self):
        self.review('fail', 'الثانية 3: الحرف مقطوع')
        b = self.bag('producer'); self.assertIn('الحرف مقطوع (الدرجة 2 من 5)', b); self.assertIn('ولم أفهم النهاية', b)
        self.assertNotIn('الحرف مقطوع', self.bag())   # a new judge starts clean
        self.file(b'2'); self.assertNotIn('الحرف مقطوع', self.bag())
        self.run_('saw', *self.B, '--text', self.TEXT); b = self.bag()
        self.assertIn('هل صُلح؟', b); self.assertIn('الحرف مقطوع', b)
        self.run_('verdict', *self.B, 'review', 'pass', '--grade', 5, '--why', 'مرّ-بخمسة')
        core.put(core.db(), 'verdicts', brand='قهوة نهر', post_id=1, kind='check', passed=1, why='', version=core.version(core.need_post(core.db(), *self.B)), at='2020-01-01T00:00:00')
        self.says('باردة وما تشبهنا'); self.run_('approve', 'publish', 'قهوة نهر', '--work', 'w', '--words', 'باردة وما تشبهنا', '--answer', 'no')
        self.file(b'3'); self.run_('saw', *self.B, '--text', self.TEXT); b = self.bag()
        self.assertIn('قلت «مرّ-بخمسة', b); self.assertIn('باردة وما تشبهنا', b.split('هل صُلح؟')[1])

    def test_samples_before_anything_is_final(self):
        import shutil
        shutil.rmtree(self.d / 'out'); (self.d / 'directions').mkdir(exist_ok=True); (self.d / 'directions/الظل.jpg').write_bytes(b'x')
        b = self.bag(); self.assertIn('directions/الظل.jpg', b); self.assertIn('بلا verdict', b); self.assertNotIn('سر-النص', b)
