import os, subprocess, sys
from datetime import datetime, timedelta

from base import Base
import core, results, turns


class Analyst(Base):
    def fill(self, n=12):
        """Even posts are watched most; odd posts sell."""
        con = core.db()
        for i in range(n):
            t = datetime(2026, 11, 1, 20) + timedelta(days=i)
            sells = i % 2
            core.put(con, 'posts', brand='قهوة نهر', slug=f'p{i}', folder=f'p{i}', kind='reel', topic='سعر' if sells else 'مسابقة', length_s=20, posted_at=t.isoformat(), created=t.isoformat())
            results.save_reading(con, core.need_post(con, 'قهوة نهر', f'p{i}'), {'views': (1000 if sells else 5000) + i, 'viewers': 900, 'shares': 9, 'skip_rate': 40, 'avg_watch_s': 10, 'orders': 6 if sells else 0}, (t + timedelta(days=7)).isoformat())
        return con

    def test_what_is_watched_is_not_what_sells(self):
        con = self.fill()
        top = lambda by: results.advise(con, 'قهوة نهر', by=by)['values'][0]['value']
        self.assertEqual((top('views'), top('order')), ('مسابقة', 'سعر'))
        self.assertIn('الطلبات', self.run_('advise', 'قهوة نهر', '--by', 'order'))
        for who in ('creative', 'manager', 'analyst'):
            b = self.run_('pack', who, 'قهوة نهر')
            self.assertIn('topic = سعر', b.split('ما باع (الطلبات)')[1][:200], who)

    def test_unknown_is_not_zero(self):
        con = self.fill()
        con.execute("UPDATE metrics SET orders=NULL WHERE post_id=(SELECT id FROM posts WHERE slug='p0')"); con.commit()
        b = self.run_('pack', 'analyst', 'قهوة نهر')
        self.assertIn('؟ طلب', next(l for l in b.split('\n') if l.startswith('- p0 (')))
        self.assertIn('0 طلب', next(l for l in b.split('\n') if l.startswith('- p2 (')))
        self.assertRegex(b, r'الطلبات غير مسجلة[^\n]*p0')
        self.assertEqual(results.advise(con, 'قهوة نهر', by='order')['posts'], 11)
        self.assertEqual(results.reading(con, core.need_post(con, 'قهوة نهر', 'p0')['id'])['skip_rate'], .4)   # typed as 40 from the phone

    def test_the_owners_orders_complete_instagrams_views(self):
        con = self.fill(1)
        p = core.need_post(con, 'قهوة نهر', 'p0')
        con.execute('DELETE FROM metrics'); con.commit()
        results.save_reading(con, p, {'views': 700}, '2026-11-08T20:00:00', 'إنستغرام')
        results.save_reading(con, p, {'orders': 4}, '2026-11-08T21:00:00')
        m = results.reading(con, p['id'])
        self.assertEqual((m['views'], m['orders']), (700, 4))
        results.save_reading(con, p, {'messages': 9}, '2026-11-09T21:00:00')
        con.execute("UPDATE posts SET paid=1, paid_at='2026-11-09T10:00:00'"); con.commit()
        self.assertIsNone(results.reading(con, p['id'])['messages'])   # those came after the ad started

    def test_impossible_numbers_are_called_out(self):
        con = self.fill(3)
        con.execute("UPDATE metrics SET shares=99999 WHERE post_id=(SELECT id FROM posts WHERE slug='p1')"); con.commit()
        self.assertIn('رقم غير معقول في p1', self.run_('pack', 'analyst', 'قهوة نهر'))
        self.assertIn('رقم غير معقول في p1', self.run_('report', 'قهوة نهر'))
        self.assertIsNone(next(r for r in results.scored(con, 'قهوة نهر') if r['slug'] == 'p1')['send'])   # and never counted

    def test_a_missed_first_day_does_not_block_the_week(self):
        con = core.db()
        def turn(days):
            at = (datetime.now() - timedelta(days=days)).isoformat(timespec='seconds')
            con.execute('DELETE FROM posts'); core.put(con, 'posts', brand='قهوة نهر', slug='x', folder='x', kind='reel', posted_at=at, created=at)
            return turns.next_step(con, core.need_post(con, 'قهوة نهر', 'x'))
        self.assertIn('أول يوم', turn(1.5)[1])
        self.assertIn('ننتظر', turn(4)[1])
        self.assertIn('الأسبوع', turn(8)[1])
        self.assertEqual(turn(30)[0], 'أحد')

    def test_numbers_call_the_analyst_until_he_reports(self):
        self.fill()
        self.assertIn('استدعِ analyst', self.run_('status'))
        d = self.h / 'brands/قهوة نهر/reports'; d.mkdir(exist_ok=True)
        (d / '2026-11-30.md').write_text('# تقرير\n\n## الخلاصة\nخبر-الأسبوع\n\n## لماذا\nسبب-داخلي\n\n## للمبدع\nكرر-السعر\n\n## لخبير الإعلانات\nانظر-p1\n\n## للمدير\nقرار-الرد\n\n## التجربة القادمة\nنغير-البداية\n', encoding='utf-8')
        self.assertNotIn('استدعِ analyst', self.run_('status'))
        bag = {w: self.run_('pack', w, 'قهوة نهر') for w in ('creative', 'ads', 'manager', 'analyst', 'researcher', 'reviewer', 'fact-checker', 'producer')}
        for word, hear in {'كرر-السعر': {'creative'}, 'انظر-p1': {'ads'}, 'قرار-الرد': {'manager'}, 'نغير-البداية': {'creative', 'manager', 'analyst'}, 'سبب-داخلي': {'analyst'}}.items():
            self.assertEqual({w for w in bag if word in bag[w]}, hear, word)

    def test_a_refusal_is_a_sentence_not_a_crash(self):
        r = subprocess.run([sys.executable, '-B', str(self.h / 'tools/agency.py'), 'pack', 'analyst', 'لا-يوجد'], capture_output=True, env={**os.environ, 'AGENCY_HOME': str(self.h)})
        self.assertEqual((r.returncode, b'Traceback' in r.stderr), (2, False))
        self.assertIn('لا يوجد براند', r.stderr.decode('utf-8'))

    def test_the_only_seller_is_not_lost(self):
        con = self.fill(8)
        con.execute('UPDATE metrics SET orders=0'); con.commit()
        self.assertIn('كلها صفر', self.run_('advise', 'قهوة نهر', '--by', 'order'))
        con.execute("UPDATE metrics SET orders=9 WHERE post_id=(SELECT id FROM posts WHERE slug='p7')"); con.commit()
        r = results.advise(con, 'قهوة نهر', by='order')
        self.assertEqual((r['posts'], next(v['orders'] for v in r['values'] if v['value'] == 'سعر')), (8, 9))
        con.execute('UPDATE metrics SET orders=NULL'); con.commit()
        self.assertNotIn('طلبات 0', self.run_('advise', 'قهوة نهر'))

    def test_the_week_shows_numbers_that_arrived_this_week(self):
        con, now = self.fill(6), datetime.now()
        for slug, days, age in (('old', 8, 7), ('young', 2, 1)):
            t = now - timedelta(days=days)
            core.put(con, 'posts', brand='قهوة نهر', slug=slug, folder=slug, kind='reel', posted_at=t.isoformat(), created=t.isoformat())
            results.save_reading(con, core.need_post(con, 'قهوة نهر', slug), {'views': 4321 if slug == 'old' else 321}, (t + timedelta(days=age)).isoformat())
        out = self.run_('report', 'قهوة نهر')
        self.assertIn('old (ريل): 4321 مشاهدة بعد 7 أيام', out)
        self.assertIn('young (ريل): 321 مشاهدة بعد 24 ساعة', out)
        self.assertRegex(self.run_('pack', 'analyst', 'قهوة نهر'), r'ليست للمقارنة بعد:\n- young')

    def test_orders_that_come_after_the_report_call_him_again(self):
        self.fill()
        d = self.h / 'brands/قهوة نهر/reports'; d.mkdir(exist_ok=True)
        (d / f'{core.now()[:10]}.md').write_text('## الخلاصة\nخبر\n', encoding='utf-8')
        self.assertNotIn('استدعِ analyst', self.run_('status'))
        import time; time.sleep(.05)
        self.run_('numbers', 'قهوة نهر', 'p0', '--orders', 3, '--at', '2026-11-08T21:00')
        self.assertIn('استدعِ analyst', self.run_('status'))

    def test_few_posts_have_no_usual(self):
        con = self.fill(3)
        self.assertEqual([r['strength'] for r in results.scored(con, 'قهوة نهر')], [None] * 3)
        self.assertIn('المعتاد', self.run_('report', 'قهوة نهر', '--days', 3000))

    def test_views_after_an_ad_do_not_hide_the_post(self):
        con = self.fill(6); p = core.need_post(con, 'قهوة نهر', 'p0')
        con.execute('DELETE FROM metrics WHERE post_id=?', (p['id'],))
        con.execute("UPDATE posts SET paid=1, paid_at='2026-11-08T10:00:00' WHERE id=?", (p['id'],)); con.commit()
        results.save_reading(con, p, {'orders': 2}, '2026-11-07T20:00:00')
        results.save_reading(con, p, {'views': 8000}, '2026-11-08T20:00:00')
        r = next(r for r in results.scored(con, 'قهوة نهر') if r['slug'] == 'p0')
        self.assertEqual((r['views'], r['orders'], r['paid']), (8000, None, 1))

    def test_bad_entries_are_refused_or_corrected(self):
        self.fill(1); self.work()
        self.assertIn('سالب', self.run_('numbers', 'قهوة نهر', 'p0', '--views', -5, '--at', '2026-11-08T21:00', ok=False))
        self.run_('predict', 'قهوة نهر', 'w', '--metric', 'follows', '--at-least', 5, '--chance', 40, '--why', 'س', ok=False)
        for n in (900, 950):
            out = self.run_('account', 'قهوة نهر', '--at', '2026-12-01', '--followers', n)
        self.assertEqual((out.count('متابع'), 'كان' in out), (1, False))

    def test_newest_words_reach_the_writer_once(self):
        d = self.h / 'brands/قهوة نهر/studies'
        (d / 'كلام-الزبائن.md').write_text('# كلام\n' + ''.join(f'- "كلام زبون رقم {i}"\n' for i in range(20)) + '- «هل يوصل للبصرة»\n', encoding='utf-8')
        b = self.run_('pack', 'creative', 'قهوة نهر')
        self.assertEqual((b.count('هل يوصل للبصرة'), b.count('رقم 19'), b.count('كلام زبون رقم 0"')), (1, 1, 0))

    def test_the_account_is_compared_with_itself(self):
        self.run_('account', 'قهوة نهر', '--at', '2026-12-01', '--followers', 900, '--viewers', 10000, '--visits', 500, '--gained', 50)
        out = self.run_('account', 'قهوة نهر', '--at', '2026-12-08', '--followers', 960, '--viewers', 8000, '--visits', 200, '--gained', 60, '--orders', 0)
        for x in ('960 متابع (كان 900)', 'زار من الذين رأونا 2.5%', 'تابع من الذين زاروا 30.0%', '0 طلب'):
            self.assertIn(x, out)
        self.assertIn('كان 900', self.run_('pack', 'analyst', 'قهوة نهر'))
        self.assertNotIn('960', self.run_('pack', 'reviewer', 'قهوة نهر'))
