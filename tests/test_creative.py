import os
from datetime import datetime, timedelta

from base import Writing
import core, turns


class Creative(Writing):
    def ready(self, card='الظل.md'):
        d = self.work()
        (d / 'brief.md').write_text('- الشخص: طالب متعب', encoding='utf-8')
        for n in ('الظل', 'البلاط'):
            (d / 'directions' / f'{n}.md').write_text(f'بطاقة-{n}', encoding='utf-8')
            (d / 'directions' / f'{n}.png').write_bytes(b'x')
        return d

    def test_he_writes_from_the_card_the_owner_picked(self):
        self.ready()
        b = self.bag()
        self.assertNotIn('بطاقة-الظل', b)   # another creative's direction stays hidden while we still search
        self.look()
        b = self.bag()
        for x in ('اكتب script.md', 'عجبني الظل', 'بطاقة-الظل', 'reel'):
            self.assertIn(x, b)
        self.assertNotIn('بطاقة-البلاط', b)

    def test_a_refusal_brings_him_back_with_the_reason(self):
        d = self.ready()
        self.assertEqual(self.turn(), 'manager')
        self.run_('choose', *self.B, '--shown', 'الظل|البلاط', '--suggest', 'الظل', '--why', 'س', '--basis', 'إحساس', '--sure', 50)
        self.assertEqual(self.turn(), 'manager')
        self.says('كلها تشبه بعض')
        self.run_('approve', 'look', 'قهوة نهر', '--work', 'w', '--words', 'كلها تشبه بعض', '--answer', 'no')
        self.assertEqual(self.turn(), 'creative')
        b = self.bag()
        for x in ('كلها تشبه بعض', 'رفضها كلها', 'بطاقة-الظل', 'فلا تعد إليها'):
            self.assertIn(x, b)
        f = d / 'directions' / 'جديد.md'; f.write_text('بطاقة-جديدة', encoding='utf-8'); self.old(f, -30)
        self.assertEqual(self.turn(), 'producer')
        self.assertNotIn('بطاقة-جديدة', self.bag())
        f = d / 'directions' / 'جديد.png'; f.write_bytes(b'x'); self.old(f, -30)
        self.assertEqual(self.turn(), 'manager')

    def test_an_unproven_claim_returns_with_the_right_words(self):
        d = self.ready(); self.look()
        (d / 'facts.csv').write_text('claim,source,date,verdict,note\nأقدم مقهى في بغداد,https://x.test,2026-12-24,بلا دليل,قل: من أقدم المقاهي\n', encoding='utf-8')
        b = self.bag()
        self.assertNotIn('أقدم مقهى في بغداد', b)   # nothing written yet: neither material nor temptation
        self.written(d)
        self.assertEqual(self.turn(), 'creative')
        b = self.bag()
        self.assertIn('قل: من أقدم المقاهي', b)
        self.assertNotIn('## الحقائق المسموحة', b)
        (d / 'facts.csv').write_text('claim,source,date,verdict,note\nمن أقدم المقاهي,https://x.test,2026-12-24,,\n', encoding='utf-8')
        self.assertEqual(self.turn(), 'fact-checker')

    def test_weak_words_go_to_the_writer_and_faults_to_the_maker(self):
        d = self.ready(); self.look(); self.written(d)
        (d / 'out').mkdir()
        fail = lambda why: self.review('fail', why)
        (d / 'out' / 'a.mp4').write_bytes(b'1')
        self.run_('verdict', *self.B, 'facts', 'pass', '--why', 'س')
        core.put(core.db(), 'verdicts', brand='قهوة نهر', post_id=1, kind='check', passed=1, why='', version=core.version(core.need_post(core.db(), *self.B)), at=core.now())
        fail('الثانية 3: الحرف مقطوع')
        self.assertEqual(self.turn(), 'producer')
        fail('الكلام: النهاية لا تجيب البداية')
        self.assertEqual(self.turn(), 'creative')
        self.assertIn('النهاية لا تجيب البداية', self.bag())
        self.old(d / 'script.md', -30)   # rewritten
        self.assertEqual(self.turn(), 'producer')
        self.old(d / 'script.md', 60)
        core.db().execute("DELETE FROM verdicts WHERE why LIKE 'الكلام%'").connection.commit()
        (d / 'out' / 'a.mp4').write_bytes(b'2')
        fail('الثانية 3: ما زال ضعيفاً')   # the second version that fails: the making was not the problem
        self.assertEqual(self.turn(), 'creative')

    def test_a_changed_mind_voids_what_was_written_for_the_old_look(self):
        d = self.ready(); self.look(); self.written(d)
        self.assertEqual(self.turn(), 'producer')
        self.says('لا، غيّروه')
        self.run_('approve', 'look', 'قهوة نهر', '--work', 'w', '--words', 'لا، غيّروه', '--answer', 'no')
        b = self.bag()
        self.assertIn('فلا تعد إليها', b)
        self.assertNotIn('نص-أول', b)
        for n, x in (('جديد.md', 'بطاقة-جديدة'), ('جديد.png', 'x')):
            f = d / 'directions' / n; f.write_text(x, encoding='utf-8'); self.old(f, -30)
        self.run_('choose', *self.B, '--shown', 'جديد', '--suggest', 'جديد', '--why', 'س', '--basis', 'إحساس', '--sure', 50)
        self.says('هذا أحلى', at=(datetime.now() + timedelta(seconds=1)).isoformat(timespec='seconds'))
        self.run_('approve', 'look', 'قهوة نهر', '--work', 'w', '--words', 'هذا أحلى', '--picked', 'جديد')
        self.assertEqual(self.turn(), 'creative')
        b = self.bag()
        self.assertIn('بطاقة-جديدة', b)
        self.assertNotIn('نص-أول', b)

    def test_a_no_beats_autopilot(self):
        d = self.ready(); self.look()
        (d / 'look.json').write_text('{"vibe": "هادئ", "colors": "كحلي"}', encoding='utf-8')
        self.run_('template', 'save', 'قهوة نهر', '--name', 'ليل', '--work', 'w')
        self.says('اشتغلوا وحدكم')
        self.run_('approve', 'autonomy', 'قهوة نهر', '--words', 'اشتغلوا وحدكم', '--level', 3)
        d2 = self.work('w2'); B2 = ('قهوة نهر', 'w2')
        (d2 / 'brief.md').write_text('- الشخص: طالب', encoding='utf-8')
        self.assertIn('القالب المحفوظ', self.run_('status', 'قهوة نهر'))
        self.run_('template', 'use', 'قهوة نهر', '--name', 'ليل', '--work', 'w2')
        self.run_('gate', *B2, 'produce')
        (d2 / 'look.json').write_text('{"template": "ليل", "colors": "نيون"}', encoding='utf-8')   # the name of a template is not the template
        self.run_('gate', *B2, 'produce', ok=False)
        self.run_('template', 'use', 'قهوة نهر', '--name', 'ليل', '--work', 'w2')
        self.run_('choose', *B2, '--shown', 'ليل', '--suggest', 'ليل', '--why', 'س', '--basis', 'إحساس', '--sure', 50)
        self.says('مليت منه')
        self.run_('approve', 'look', 'قهوة نهر', '--work', 'w2', '--words', 'مليت منه', '--answer', 'no')
        self.assertIn('مليت منه', self.run_('gate', *B2, 'produce', ok=False))

    def test_a_refused_final_file_moves_on(self):
        d = self.ready(); self.look(); self.written(d)
        (d / 'out').mkdir(); (d / 'out' / 'a.mp4').write_bytes(b'1')
        con = core.db(); p = core.need_post(con, *self.B)
        for k in ('check', 'facts', 'review'):
            core.put(con, 'verdicts', brand=p['brand'], post_id=p['id'], kind=k, passed=1, why='س', version=core.version(p), at=core.now())
        con.close()
        self.says('النهاية باردة')
        self.run_('approve', 'publish', 'قهوة نهر', '--work', 'w', '--words', 'النهاية باردة', '--answer', 'no')
        self.assertIn('استدعِ creative', self.run_('status'))
        for who in ('creative', 'producer'):
            self.assertIn('النهاية باردة', self.bag(who), who)
        self.old(d / 'script.md', -30)
        self.assertEqual(self.turn(), 'producer')

    def test_a_caption_can_be_the_cure(self):
        d = self.ready(); self.look(); self.written(d)
        (d / 'out').mkdir(); (d / 'out' / 'a.mp4').write_bytes(b'1')
        self.old(d / 'post.json', 60)
        self.review('fail', 'الكلام: نص المنشور يكرر الفيديو')
        self.assertEqual(self.turn(), 'creative')
        self.old(d / 'post.json', -30)
        self.assertNotEqual(self.turn(), 'creative')

    def test_numbers_do_not_pass_in_silence(self):
        d = self.ready(); self.look(); self.written(d)
        (d / 'script.md').write_text('أكثر من 5000 زبون', encoding='utf-8')
        self.assertEqual(self.turn(), 'creative')
        self.assertIn('facts.csv', self.run_('status'))
        (d / 'script.md').write_text('كم القميص\nحقائق للتدقيق: لا شيء\nيوقف الإنتاج: هل تقصّر الأكمام؟', encoding='utf-8')
        self.assertIn('هل تقصّر الأكمام؟', self.run_('status'))
        (d / 'script.md').write_text('كم القميص\nحقائق للتدقيق: لا شيء\nيوقف الإنتاج: لا شيء', encoding='utf-8')
        self.assertEqual(self.turn(), 'producer')

    def test_the_owner_sees_every_direction(self):
        d = self.ready()
        (d / 'directions' / 'البلاط.png').unlink(); (d / 'directions' / 'البلاط.html').write_text('x', encoding='utf-8')
        self.assertEqual(self.turn(), 'producer')
        self.assertIn('البلاط', self.run_('status'))

    def test_new_voices_and_whole_briefs_arrive(self):
        s = self.h / 'brands/قهوة نهر/studies'
        for n, back in (('أ', 9000), ('ب', 10)):
            f = s / f'{n}.md'; f.write_text('\n'.join(f'- "كلام-{n}-{i} ' + 'طويل ' * 30 + '"' for i in range(20)), encoding='utf-8'); self.old(f, back)
        d = self.work()
        (d / 'brief.md').write_text('## للترويج\n- كلام الناس: ' + 'سطر طويل ' * 500 + '\n- طلب واحد في النهاية: راسلنا-الآن\n', encoding='utf-8')
        b = self.bag()
        self.assertIn('كلام-ب-19', b)
        self.assertIn('راسلنا-الآن', b)
        self.assertIn('راسلنا-الآن', self.bag('producer'))

    def test_a_broken_file_is_named_and_hides_nothing(self):
        d = self.ready(); self.work('z')
        (d / 'facts.csv').write_text('الادعاء,المصدر\nس,ص\n', encoding='utf-8')
        s = self.run_('status')
        self.assertIn('facts.csv', s); self.assertIn('- z:', s)
        (d / 'facts.csv').write_bytes('claim,source,date,verdict,note\nالبن من اليمن,x,,,\n'.encode('cp1256'))
        self.assertIn('البن من اليمن', self.bag())
        self.look()
        for bad in ('{"vibe": ', '[1]'):
            (d / 'look.json').write_text(bad, encoding='utf-8')
            self.assertIn('look.json', self.run_('work', 'look', *self.B, ok=False))
        (d / 'post.json').write_text('', encoding='utf-8')
        (d / 'look.json').write_text('\ufeff{"vibe": "هادئ"}', encoding='utf-8')
        self.run_('work', 'look', *self.B)
        self.bag('fact-checker')

    def test_ideas_are_kept_with_the_reason_we_left_them(self):
        b = 'قهوة نهر'
        self.run_('idea', 'add', b, '--text', 'بلا مصدر', ok=False)
        self.run_('idea', 'add', b, '--text', 'فكرة-الكوب', '--why', 'قال زبون: "برد قبل ما اشربه"', '--send', 'زميل لزميله', '--bold')
        self.run_('idea', 'add', b, '--text', 'فكرة-الثلج', '--why', 'تخمين')
        self.assertIn('فكرة-الكوب', self.bag('manager', None))
        self.assertNotIn('فكرة-الكوب', self.bag(work=None))   # an undecided idea does not steer the next mind
        self.run_('idea', 'drop', b, 2, ok=False)
        self.run_('idea', 'drop', b, 2, '--why', 'مثل كل المقاهي')
        self.assertIn('مثل كل المقاهي', self.bag(work=None))
        self.assertIn('مثل كل المقاهي', self.run_('work', 'new', b, 'x', '--idea', 2, ok=False))
        self.run_('work', 'new', b, 'w', '--kind', 'carousel', '--idea', 1)
        t = self.bag()
        self.assertIn('الفكرة التي اخترناها: فكرة-الكوب', t)
        self.assertIn('carousel', t)
        self.run_('work', 'new', b, 'y', '--idea', 1, ok=False)
        self.run_('idea', 'add', b, '--text', 'فكرة-النافذة', '--why', 'تخمين')
        self.run_('idea', 'drop', b, 1, '--why', 'ما عجبته')
        self.run_('idea', 'take', b, 3, '--work', 'w')
        t = self.bag()
        self.assertIn('الفكرة التي اخترناها: فكرة-النافذة', t)
        self.assertIn('ما عجبته', t)
        self.run_('brand', 'new', 'متجر نور')
        self.run_('work', 'new', 'متجر نور', 'z', '--idea', 1, ok=False)
        self.assertNotIn('فكرة-الكوب', self.run_('idea', 'list', b))

    def test_he_knows_what_everyone_repeats_and_what_is_real(self):
        h = self.h / 'brands' / 'قهوة نهر'
        (h / 'studies' / 'المنافسون.md').write_text('## الخلاصة\nس\n\n## ما يكرره الجميع\n- بخار-فوق-الكوب\n- "طعم وجودة عالية"\n\n## جدول\nلا-يلزم\n', encoding='utf-8')
        (h / 'assets').mkdir(exist_ok=True); (h / 'assets' / 'يد الباريستا.jpg').write_bytes(b'x')
        b = self.bag(work=None)
        for x in ('بخار-فوق-الكوب', 'يد الباريستا.jpg'):
            self.assertIn(x, b)
        self.assertNotIn('لا-يلزم', b)
        self.assertEqual(b.count('طعم وجودة عالية'), 1)   # a rival's slogan is not a customer's voice
