import shutil
from datetime import datetime, timedelta
from statistics import median

from base import Base, ROOT
import core, results
import formulas as F


class Numbers(Base):
    def fill(self, n=16):
        con = core.db()
        for i in range(n):
            night = i % 2
            ask = 'سؤال' if (night and i > 3) or i == 2 else 'مشهد'
            t = datetime(2026, 11, 1, 20) + timedelta(days=i)
            pid = core.put(con, 'posts', brand='قهوة نهر', slug=f'p{i}', folder=f'p{i}', kind='reel', vibe='ليلي' if night else 'نهاري', opening=ask, length_s=20, posted_at=t.isoformat(), created=t.isoformat())
            core.put(con, 'metrics', brand='قهوة نهر', post_id=pid, read_at=(t + timedelta(days=7)).isoformat(), age_h=168, views=(2000 if night else 1000) + i, viewers=900, shares=30 if night else 10, orders=2 if night else 0)
        return con

    def test_advice_names_the_number_and_what_may_fool_us(self):
        self.fill()
        r = results.advise(core.db(), 'قهوة نهر')
        night = next(v for v in r['values'] if v['value'] == 'ليلي')
        self.assertEqual((night['posts'], night['orders']), (8, 16))
        self.assertGreater(night['times_usual'], 1.2)
        self.assertLess(night['fair'], night['times_usual'])
        self.assertIn('opening', [m['what'] for m in night['might_be']])
        self.assertEqual(night['trust'], 'ضعيفة')   # 8 good posts, but another cause travels with them
        self.assertIn('فقد يكون هو السبب', self.run_('advise', 'قهوة نهر'))

    def test_few_posts_means_no_verdict(self):
        self.fill(3)
        self.assertIn('لا يكفي', self.run_('advise', 'قهوة نهر'))

    def test_one_lucky_post_is_not_on_top(self):
        con = self.fill(); con.execute("UPDATE posts SET topic='خبر' WHERE slug='p6'"); con.execute("UPDATE metrics SET views=90000 WHERE post_id=(SELECT id FROM posts WHERE slug='p6')"); con.commit()
        self.assertEqual([v['trust'] for v in results.advise(con, 'قهوة نهر')['values'] if v['value'] == 'خبر'], ['إحساس فقط'])
        self.assertNotEqual(results.advise(con, 'قهوة نهر')['values'][0]['value'], 'خبر')

    def test_luck_is_told_apart_from_a_real_winner(self):
        import random
        def top(seed, boost):
            rnd = random.Random(seed)
            rows = [{'opening': 'سؤال' if i % 3 == 0 else 'مشهد', 'vibe': rnd.choice('أبج'), 'sound': rnd.choice('دهو'),
                     'strength': (boost if i % 3 == 0 else 1) * rnd.lognormvariate(0, .4)} for i in range(30)]
            out = []
            for d in ('opening', 'vibe', 'sound'):
                for v in {r[d] for r in rows}:
                    g = [r['strength'] for r in rows if r[d] == v]
                    out.append({'what': d, 'value': v, 'posts': len(g), 'fair': F.fair(median(g), len(g)), 'trust': 'جيدة'})
            results.luck(rows, out, tries=150)
            return max(out, key=lambda v: v['fair'])
        fooled = sum(top(k, 1)['luck'] <= 5 for k in range(100))      # nothing real in these: about 5 in 100 should slip through
        found = sum(top(k, 3)['value'] == 'سؤال' and top(k, 3)['luck'] <= 5 for k in range(20))   # a real threefold winner
        self.assertLessEqual(fooled, 12)
        self.assertGreaterEqual(found, 18)

    def test_paid_views_do_not_count(self):
        con = self.fill(); con.execute("UPDATE posts SET paid=1 WHERE vibe='ليلي'"); con.commit()
        self.assertNotIn('ليلي', [v['value'] for v in results.advise(con, 'قهوة نهر')['values']])

    def test_predictions_are_judged_by_the_numbers(self):
        con = self.fill()
        for slug, c in (('p15', 30), ('p14', 80)):
            core.put(con, 'predictions', brand='قهوة نهر', post_id=core.need_post(con, 'قهوة نهر', slug)['id'], metric='strength', at_least=1.2, chance=c, reason='', made_at='2026-11-01')
        self.assertEqual([q['hit'] for q in results.judge_predictions(con, 'قهوة نهر')], [1, 0])

    def test_lesson_grows_and_falls(self):
        self.run_('lesson', 'add', '--brand', 'قهوة نهر', '--text', 'اليد تنجح')
        self.assertIn('احتمال', self.run_('lesson', 'hit', '--id', 1))
        self.assertIn('مؤكد', self.run_('lesson', 'hit', '--id', 1))
        self.run_('lesson', 'miss', '--id', 1)
        for _ in range(3):
            out = self.run_('lesson', 'miss', '--id', 1)
        self.assertIn('سقط', out)

    def test_doc_prints_one_part(self):
        self.assertTrue(self.run_('doc', '8').startswith('## 8. المعادلات'))
        self.assertTrue(self.run_('doc', 'المستشار').startswith('### المستشار'))
