import json
from datetime import datetime, timedelta

from base import Writing
import core


class Facts(Writing):
    """Nothing is called true without the sentence that proves it, and nobody finds out twice."""
    def fact(self, do, *a, ok=True, work='w', **k):
        return self.run_('fact', do, 'قهوة نهر', work, *a, *[x for i, v in k.items() for x in ('--' + i, v)], ok=ok)

    def ready(self):
        d = self.work(); (d / 'brief.md').write_text('- الشخص: طالب', encoding='utf-8'); self.look(); self.written(d)
        return d

    def yes(self, n=1, work='w', **k):
        return self.fact('judge', n, work=work, **({'verdict': 'صحيح', 'source': 'https://x.test', 'proof': 'the sentence there'} | k))

    def test_a_verdict_carries_its_proof(self):
        self.ready()
        self.fact('add', claim='بنّنا من اليمن، ومن الحبشة، "محمّص" هنا', source='brand.md')   # commas and quotes survive the table
        self.assertIn('--proof', self.fact('judge', 1, verdict='صحيح', ok=False))
        for v in ('خاطئ', 'مضلل'):
            self.assertIn('--note', self.fact('judge', 1, verdict=v, proof='س', ok=False))
        self.assertIn('أين بحثت', self.fact('judge', 1, verdict='بلا دليل', ok=False))
        self.yes()
        r = core.read_rows(core.work_dir(core.need_post(core.db(), *self.B)) / 'facts.csv')
        self.assertEqual([(x['claim'], x['verdict'], x['date']) for x in r], [('بنّنا من اليمن، ومن الحبشة، "محمّص" هنا', 'صحيح', core.now()[:10])])
        self.fact('judge', 9, verdict='صحيح', ok=False); self.fact('add', claim='بنّنا من اليمن، ومن الحبشة، "محمّص" هنا', ok=False)

    def test_the_whole_text_is_read_before_anything_is_made(self):
        d = self.ready(); self.fact('add', claim='البن من اليمن')
        self.assertIn('البن من اليمن', self.run_('verdict', *self.B, 'facts', 'pass', '--why', 'س', ok=False))
        self.yes(); self.assertEqual(self.turn(), 'fact-checker')
        self.run_('verdict', *self.B, 'facts', 'fail', '--why', 'الكلام: يوحي أننا الوحيدون')
        self.assertEqual(self.turn(), 'creative'); self.assertIn('يوحي أننا الوحيدون', self.run_('status'))
        (d / 'script.md').write_text('نص-ثانٍ', encoding='utf-8')
        self.assertEqual(self.turn(), 'fact-checker')
        self.run_('verdict', *self.B, 'facts', 'pass', '--why', 'س'); self.assertEqual(self.turn(), 'producer')
        (d / 'post.json').write_text('{"caption": "منذ 1917", "when": "2026-12-30"}', encoding='utf-8')
        self.assertEqual(self.turn(), 'fact-checker')   # words added after the reading
        (d / 'out').mkdir(); (d / 'out/a.mp4').write_bytes(b'x')
        self.assertIn('المدقق', self.run_('gate', *self.B, 'publish', ok=False))   # reading the words does not pass the film

    def test_what_nobody_wrote_down_is_noticed(self):
        d = self.ready()
        (d / 'script.md').write_text('الطول: 20 ثانية\nالكلام\n| 0-3 | كوب 330 مل | أقدم مقهى في بغداد | كتبناه |\n|---|---|---|---|\n| 3-9 | يضحك | رائحة تشبه البيت | |\n| 9-12 | س | السعر 5 آلاف | |\nيبقى كما هو: الظل', encoding='utf-8')
        (d / 'post.json').write_text('{"caption": "يعالج الصداع. تعال نحكي", "on_phone": "رابط الخصم"}', encoding='utf-8')
        self.fact('add', claim='السعر 5 آلاف')
        b = self.bag('fact-checker').split('## يشبه ادعاءً')[1].split('\n## ')[0]
        for x in ('أقدم مقهى في بغداد', '330 مل', 'يعالج الصداع', 'رابط الخصم'):
            self.assertIn(x, b)
        for x in ('20 ثانية', '0-3', 'رائحة تشبه', 'السعر 5', 'تعال نحكي'):
            self.assertNotIn(x, b)

    def test_a_price_is_true_until_a_day(self):
        d = self.ready(); self.fact('add', claim='السعر 5 آلاف', source='brand.md')
        day = lambda n: (datetime.now() + timedelta(days=n)).strftime('%Y-%m-%d')
        self.fact('judge', 1, verdict='صحيح', proof='س', until='غداً', ok=False)
        self.yes(until=day(2)); self.run_('verdict', *self.B, 'facts', 'pass', '--why', 'س')
        self.assertEqual(self.turn(), 'producer')
        (d / 'out').mkdir(); (d / 'out/a.mp4').write_bytes(b'x')
        self.assertNotIn('انتهى وقت', self.run_('gate', *self.B, 'publish', ok=False))
        (d / 'post.json').write_text(json.dumps({'caption': 'س', 'when': day(5) + ' 20:00'}), encoding='utf-8')   # posted after the offer ends
        self.assertIn('انتهى وقت', self.run_('gate', *self.B, 'publish', ok=False))
        self.assertIn('انتهى وقت', self.run_('check', *self.B, ok=False))
        self.yes(until=day(-1)); self.assertEqual(self.turn(), 'fact-checker')

    def test_only_the_owner_knows(self):
        self.ready(); self.fact('add', claim='التوصيل مجاني')
        self.fact('judge', 1, verdict='بلا دليل', note='اسأل صاحب البراند: هل التوصيل مجاني لكل بغداد؟')
        self.assertEqual(self.turn(), 'manager'); self.assertIn('لكل بغداد؟', self.run_('status')); self.assertNotIn('استدعِ creative', self.run_('status'))
        self.fact('add', claim='يعالج'); self.fact('judge', 2, verdict='خاطئ', source='x', proof='س', note='احذفه'); self.assertIn('استدعِ creative', self.run_('status')); self.fact('drop', 2)
        self.fact('change', 1, source='brand.md', note='نعم، للكرخ فقط'); self.assertEqual(self.turn(), 'fact-checker')
        self.assertIn('للكرخ فقط', self.bag('fact-checker'))

    def test_both_judges_are_heard(self):
        d = self.ready(); (d / 'out').mkdir(); (d / 'out/a.mp4').write_bytes(b'x')
        self.run_('verdict', *self.B, 'facts', 'fail', '--why', 'السنة 1455 والصواب 1555')
        self.review('fail', 'الثانية 2: الحرف مقطوع')
        b = self.bag('producer'); self.assertIn('1455', b); self.assertIn('الحرف مقطوع', b)
        self.fact('add', claim='عرض'); self.fact('judge', 1, verdict='بلا دليل', note='اسأل صاحب البراند: هل العرض قائم؟')
        s = self.run_('status'); self.assertIn('هل العرض قائم؟', s); self.assertIn('استدعِ producer', s)

    def test_a_guess_never_reaches_the_owner(self):
        d = self.work(); (d / 'brief.md').write_text('- الشخص: طالب', encoding='utf-8')
        (d / 'directions/أ.md').write_text('أقدم مقهى', encoding='utf-8'); self.fact('add', claim='أقدم مقهى')
        self.assertEqual(self.turn(), 'fact-checker')
        self.fact('judge', 1, verdict='بلا دليل', note='من أقدم المقاهي')
        self.assertEqual(self.turn(), 'creative'); self.assertIn('من أقدم المقاهي', self.bag())
        self.fact('change', 1, claim='من أقدم المقاهي'); self.yes(); self.assertEqual(self.turn(), 'producer')

    def test_nobody_finds_out_twice(self):
        self.ready()
        for c in ('البن من اليمن', 'القهوة تشفي الصداع', 'عرض انتهى'):
            self.fact('add', claim=c)
        self.yes(); self.fact('judge', 2, verdict='خاطئ', source='https://y.test', proof='no effect', note='احذفه'); self.yes(3, until='2020-01-01')
        self.fact('drop', 2)   # the row leaves, the memory stays
        self.work('w2'); self.run_('brand', 'new', 'متجر نور', '--kind', 'متجر')
        for who, work in (('creative', 'w2'), ('researcher', None), ('ads', None), ('fact-checker', 'w2')):
            b = self.bag(who, work)
            self.assertIn('البن من اليمن | https://x.test', b, who); self.assertNotIn('عرض انتهى', b, who)
            (self.assertNotIn if who == 'creative' else self.assertIn)('تشفي الصداع', b, who)
            self.assertNotIn('البن من اليمن', self.run_('pack', who, 'متجر نور'), who)

    def test_an_error_already_public_waits_for_its_correction(self):
        self.ready(); self.fact('add', claim='افتتح سنة 1917'); self.yes()
        con = core.db(); con.execute('UPDATE posts SET posted_at=?', ((datetime.now() - timedelta(hours=30)).isoformat(timespec='seconds'),)); con.commit()
        con.execute('UPDATE claims SET at=?', ((datetime.now() - timedelta(hours=40)).isoformat(timespec='seconds'),)); con.commit()
        self.assertNotIn('غير صحيح', self.run_('status'))
        self.fact('judge', 1, verdict='خاطئ', source='https://z.test', proof='opened in 1927', note='افتتح سنة 1927')
        self.assertIn('غير صحيح: «افتتح سنة 1917»', self.bag('manager', None) + self.run_('status'))
        self.fact('fixed', 1, ok=False); self.fact('fixed', 1, how='تعليق مثبت وتعديل النص')
        self.fact('fixed', 1, how='مرة ثانية', ok=False)
        self.assertNotIn('غير صحيح', self.run_('status'))
