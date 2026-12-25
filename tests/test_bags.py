import shutil

from base import Base, ROOT
import core, turns


class Bags(Base):
    """What one expert leaves must reach the next, and what must stay hidden must stay hidden."""
    def bag(self, who, brand='قهوة نهر', work='w'):
        return self.run_('pack', who, brand, *([work] if work else []))

    def turn(self):
        con = core.db()
        return turns.next_step(con, core.need_post(con, 'قهوة نهر', 'w'))[0]

    def test_work_flows_from_one_expert_to_the_next(self):
        d = self.work()
        self.assertEqual(self.turn(), 'manager')
        (d / 'brief.md').write_text('# التكليف\n- الشخص: طالب متعب\n- كيف نحكم: سر-الحكم\n', encoding='utf-8')
        self.assertEqual(self.turn(), 'creative')
        (self.h / 'brands' / d.parts[-3] / 'studies' / 'الناس.md').write_text('# الناس\n\n## الخلاصة\n1. يتعبون بعد الظهر.\n\n## كلامهم\n- "اريد قهوة ما تنومني بالليل" (12)\n\n## جدول طويل\nتفصيل-لا-يلزم\n', encoding='utf-8')
        (d / 'facts.csv').write_text('claim,source,date,verdict,note\nالبن من اليمن,https://x.test,2026-12-24,,قوي\nالقهوة تشفي الصداع,https://y.test,2026-12-24,خاطئ,\n', encoding='utf-8')
        b = self.bag('creative')
        for x in ('طالب متعب', 'اريد قهوة ما تنومني', 'يتعبون بعد الظهر', 'البن من اليمن', 'لم يُدقق بعد'):
            self.assertIn(x, b)
        self.assertNotIn('تفصيل-لا-يلزم', b)
        self.assertNotIn('تشفي الصداع', b)   # a claim proved wrong never reaches the writer
        (d / 'directions' / 'الظل.md').write_text('الظل: كوب يطول ظله', encoding='utf-8')
        self.assertEqual(self.turn(), 'fact-checker')   # the owner must not choose a guess
        (d / 'facts.csv').write_text('claim,source,date,verdict,note\nالبن من اليمن,https://x.test,2026-12-24,صحيح,\n', encoding='utf-8')
        self.assertEqual(self.turn(), 'producer')   # the owner chooses with his eyes, not from a card
        (d / 'directions' / 'الظل.png').write_bytes(b'x')
        self.assertEqual(self.turn(), 'manager')
        self.assertIn('كوب يطول ظله', self.bag('fact-checker'))
        self.assertIn('عينات', self.bag('producer'))
        self.look()
        self.assertEqual(self.turn(), 'creative')   # somebody must write it before anybody draws it
        (d / 'script.md').write_text('كلام-الشاشة-المعتمد', encoding='utf-8')
        (d / 'look.json').write_text('{"vibe": "هادئ"}', encoding='utf-8')
        (d / 'facts.csv').write_text('claim,source,date,verdict,note\nالبن من اليمن,https://x.test,2026-12-24,,\n', encoding='utf-8')
        self.assertEqual(self.turn(), 'fact-checker')
        (d / 'facts.csv').write_text('claim,source,date,verdict,note\nالبن من اليمن,https://x.test,2026-12-24,,\n', encoding='utf-8')
        self.run_('fact', 'judge', 'قهوة نهر', 'w', 1, '--verdict', 'صحيح', '--proof', 'our beans come from Yemen')
        self.assertEqual(self.turn(), 'fact-checker')   # each claim judged is not yet the whole text read
        self.run_('verdict', 'قهوة نهر', 'w', 'facts', 'pass', '--why', 'قرأته كله')
        self.assertEqual(self.turn(), 'producer')
        b = self.bag('producer')
        for x in ('عجبني الظل', 'كلام-الشاشة-المعتمد', 'البن من اليمن', '1080×1920'):
            self.assertIn(x, b)
        self.assertNotIn('كوب يطول ظله', b)   # the directions he did not need any more
        (d / 'out').mkdir(exist_ok=True); (d / 'out' / 'a.mp4').write_bytes(b'x')
        self.review('fail', 'الحرف مقطوع في الثانية 3')
        self.assertIn('الحرف مقطوع', self.bag('producer'))

    def test_judges_do_not_hear_our_opinion(self):
        d = self.work(); self.look()
        (d / 'brief.md').write_text('# التكليف\n- الشخص: طالب متعب\n- كيف نحكم: سر-الحكم\n', encoding='utf-8')
        (d / 'out').mkdir(exist_ok=True); (d / 'out' / 'a.mp4').write_bytes(b'x')
        self.run_('predict', 'قهوة نهر', 'w', '--at-least', 1.5, '--chance', 77, '--why', 'سر-التوقع')
        self.review('fail', 'الثانية 2: سر-المحاولة')
        for who in ('reviewer', 'fact-checker'):
            b = self.bag(who)
            for secret in ('فكرة واحدة', 'سر-التوقع', 'سر-الحكم', 'سر-المحاولة'):
                self.assertNotIn(secret, b, who)
        self.assertNotIn('طالب متعب', self.bag('reviewer'))   # not even the audience, before he has looked
        self.run_('saw', 'قهوة نهر', 'w', '--text', 'طاولة وكوب وظل، والكوب يتحرك، وبقي الظل، ولم أفهم النهاية')
        self.assertIn('طالب متعب', self.bag('reviewer'))
        self.assertNotIn('سر-التوقع', self.bag('reviewer')); self.assertNotIn('سر-الحكم', self.bag('reviewer'))
        self.assertIn('سر-التوقع', self.bag('analyst', work=None))

    def test_a_lesson_returns_to_the_start_and_brands_stay_apart(self):
        self.run_('brand', 'new', 'متجر نور', '--kind', 'متجر')
        self.work(); self.work('n', 'متجر نور')
        self.run_('lesson', 'add', '--brand', 'قهوة نهر', '--text', 'درس-النهر')
        for who in ('manager', 'researcher', 'creative', 'analyst', 'ads'):
            self.assertIn('درس-النهر', self.bag(who, work=None), who)
            self.assertNotIn('درس-النهر', self.bag(who, 'متجر نور', None), who)

    def test_unanswered_questions_do_not_look_like_facts(self):
        f = next(p for p in (self.h / 'brands').rglob('direction.md') if '_template' not in p.parts)
        self.assertNotIn('أين نحن الآن', self.bag('creative', work=None))
        f.write_text(f.read_text(encoding='utf-8').replace('أين نحن الآن؟ (رقم وتاريخ)', 'أين نحن الآن؟ 900 متابع في 24 كانون الأول'), encoding='utf-8')
        self.assertIn('900 متابع', self.bag('creative', work=None))

    def test_a_bag_stays_small(self):
        d = self.work()
        (d / 'script.md').write_text('سطر من الكلام الطويل\n' * 2000, encoding='utf-8')
        b = self.bag('fact-checker')
        self.assertLess(len(b), 20000)
        self.assertIn('الباقي في الملف نفسه', b)

    def test_the_judge_sees_what_waits_for_him(self):
        d = self.work()
        old = ''.join(f'ادعاء قديم {i},https://x.test,2026-12-24,صحيح,{"شرح " * 60}\n' for i in range(60))
        (d / 'facts.csv').write_text('claim,source,date,verdict,note\n' + old + 'ادعاء-ينتظر,https://y.test,2026-12-24,,\n', encoding='utf-8')
        (d / 'directions' / 'أ.md').write_text('سطر من الاتجاهات\n' * 500 + 'آخر-سطر', encoding='utf-8')
        b = self.bag('fact-checker')
        self.assertIn('ادعاء-ينتظر', b)
        self.assertIn('آخر-سطر', b)

    def test_where_to_search_follows_the_business(self):
        self.run_('brand', 'new', 'بغداد', '--kind', 'صفحة معرفة: تاريخ')
        history, cafe = self.bag('researcher', 'بغداد', None), self.bag('researcher', work=None)
        self.assertIn('المكتبة الشاملة', history)
        self.assertNotIn('تقييمات Google Play', history)
        self.assertIn('خرائط', cafe)
        medical = 'PubMed وEurope PMC'   # the medical page's row
        self.run_('brand', 'new', 'حكيم', '--kind', 'صفحة عن تاريخ الطب عند العرب')
        self.run_('brand', 'new', 'صحتك', '--kind', 'صفحة طب')
        self.run_('brand', 'new', 'عام', '--kind', 'صفحة معرفة')
        old = self.bag('researcher', 'حكيم', None)
        self.assertIn('المكتبة الشاملة', old)
        self.assertNotIn(medical, old)
        self.assertNotIn(medical, history)
        self.assertIn(medical, self.bag('researcher', 'صحتك', None))
        vague = self.bag('researcher', 'عام', None)
        self.assertNotIn(medical, vague)
        self.assertIn('غير واضح', vague)
