import json, re
from datetime import datetime, timedelta

from base import Base, ROOT
import core, results


class Ads(Base):
    def test_only_the_owner_starts_spending(self):
        no = lambda tool, **i: self.assertIn('بيد صاحب الوكالة', self.judge(tool, **i) or '', (tool, i))
        ok = lambda tool, **i: self.assertIsNone(self.judge(tool, **i), (tool, i))
        no('mcp__meta-ads__ads_activate_entity', entity_id='1')
        no('mcp__claude_ai_Meta__ads_boost_ig_post', media_id='1')
        no('mcp__meta-ads__ads_update_entity', entity_id='1', fields={'status': 'ACTIVE'})
        no('mcp__meta-ads__ads_update_entity', entity_id='1', params='{"status": "ACTIVE"}')
        no('mcp__meta-ads__ads_update_entity', entity_id='1', daily_budget=900)
        no('mcp__meta-ads__ads_create_campaign', name='x', status='ACTIVE')
        no('Bash', command='meta ads campaign update 1 --status ACTIVE')
        no('Bash', command='curl -X POST https://graph.facebook.com/v27.0/1 -d "status=ACTIVE"')
        ok('mcp__meta-ads__ads_create_campaign', name='x', status='PAUSED', lifetime_budget=13500)
        ok('mcp__meta-ads__ads_update_entity', entity_id='1', status='PAUSED')
        ok('mcp__meta-ads__ads_get_ad_entities', filtering={'status': 'ACTIVE'})
        ok('mcp__meta-ads__ads_insights_performance_trend', entity_id='1')
        ok('mcp__drive__list_uploads', status='ACTIVE')
        ok('Bash', command='meta ads campaign list')

    def test_the_lock_is_plugged_in(self):
        m = json.loads((ROOT / 'hooks.json').read_text(encoding='utf-8'))['hooks']['PreToolUse'][0]['matcher']
        for tool in ('Bash', 'Write', 'mcp__meta-ads__ads_activate_entity', 'mcp__claude_ai_Meta__ads_boost_ig_post', 'mcp__x__ads_update_entity'):
            self.assertTrue(re.fullmatch(m, tool), tool)

    def fill(self):
        con = core.db()
        for i in range(8):
            t = datetime(2026, 11, 1, 20) + timedelta(days=i)
            core.put(con, 'posts', brand='قهوة نهر', slug=f'p{i}', folder=f'p{i}', kind='reel', topic='سعر' if i == 7 else 'مشهد', length_s=20, posted_at=t.isoformat(), created=t.isoformat())
            p = core.need_post(con, 'قهوة نهر', f'p{i}')
            results.save_reading(con, p, {'views': 5000 if i == 7 else 1000, 'viewers': 1000, 'shares': 50, 'skip_rate': .4, 'avg_watch_s': 10, 'orders': 3 if i == 7 else 0}, (t + timedelta(days=7)).isoformat())
        return con

    def test_bought_views_do_not_count_as_organic(self):
        self.fill()
        get = lambda: {r['slug']: r['paid'] for r in results.scored(core.db(), 'قهوة نهر')}
        self.assertIn('- p7 (', self.run_('pack', 'ads', 'قهوة نهر'))
        self.run_('work', 'paid', 'قهوة نهر', 'p7', '--at', '2026-11-20T10:00')   # after the 7-day reading: that reading stays organic
        self.assertEqual(get()['p7'], 0)
        self.run_('work', 'paid', 'قهوة نهر', 'p7', '--at', '2026-11-10T10:00')
        self.assertEqual(get()['p7'], 1)
        self.assertEqual(results.advise(core.db(), 'قهوة نهر')['posts'], 7)
        self.assertNotIn('- p7 (', self.run_('pack', 'ads', 'قهوة نهر'))
        self.work()
        self.assertIn('سجّل نشره', self.run_('work', 'paid', 'قهوة نهر', 'w', ok=False))

    def test_candidates_show_why_a_post_may_deserve_money(self):
        self.fill()
        line = next(l for l in self.run_('pack', 'ads', 'قهوة نهر').split('\n') if l.startswith('- p7 ('))
        for x in ('5.00 ضعف', 'ثوانٍ 60.0%', 'شاهدوا منه 50.0%', 'أرسلوه 5.0%', '3 طلب', 'غير مسجّل'):
            self.assertIn(x, line)
        self.assertIn('غيرها أضعف', self.run_('pack', 'ads', 'قهوة نهر'))   # nothing is dropped in silence

    def test_a_live_campaign_is_not_forgotten(self):
        d = self.h / 'brands/قهوة نهر/ads'
        d.mkdir(exist_ok=True)
        f = d / 'عيد.md'
        f.write_text('الحالة: شغّالة\nالقراءة القادمة: 2026-01-01 12:00\n', encoding='utf-8')
        (d / 'facts.md').write_text('التوصيل يومان', encoding='utf-8')
        for out in (self.run_('status'), self.run_('pack', 'manager', 'قهوة نهر')):
            self.assertIn('حان وقتها', out)
            self.assertNotIn('حملة facts', out)
        f.write_text('**الحالة:** شغّالة\n**القراءة القادمة:** 2999-01-01 12:00\n', encoding='utf-8')
        out = self.run_('status')
        self.assertNotIn('حان وقتها', out)
        self.assertIn('2999-01-01 12:00', out)
        f.write_text('الحالة: مسودة\nالقراءة القادمة: 2026-01-01\n', encoding='utf-8')
        self.assertNotIn('حان وقتها', self.run_('status'))
        f.write_text('الحالة: شغّالة\n', encoding='utf-8')
        self.assertIn('لا يوجد موعد قراءة', self.run_('status'))
        f.write_text('الحالة: انتهت\n', encoding='utf-8')
        self.assertNotIn('حملة عيد', self.run_('status'))

    def test_the_team_hears_each_other(self):
        d = self.work()
        b = (d / 'brief.md').read_text(encoding='utf-8')
        (d / 'brief.md').write_text(b + '\n## للترويج\n- الغرض: بيع\n- الزاوية: السعر-علناً\n- الموعد:\n', encoding='utf-8')
        for who in ('creative', 'producer'):
            self.assertIn('السعر-علناً', self.run_('pack', who, 'قهوة نهر', 'w'), who)
        a = self.h / 'brands/قهوة نهر/ads'
        a.mkdir(exist_ok=True)
        (a / 'عيد.md').write_text('الحالة: انتهت\n\n## الأرقام\nسر-داخلي\n\n## ما تعلمناه للمحتوى\n- البداية بالسؤال أبقت الناس\n', encoding='utf-8')
        c = self.run_('pack', 'creative', 'قهوة نهر', 'w')
        self.assertIn('البداية بالسؤال أبقت الناس', c)
        self.assertNotIn('سر-داخلي', c)

    def test_money_shows_its_date(self):
        self.says('موافق على 50000 دينار')
        self.run_('approve', 'spend', 'قهوة نهر', '--words', 'موافق على 50000 دينار', '--amount', 50000, '--currency', 'IQD')
        self.assertIn(core.now()[:10], self.run_('pack', 'ads', 'قهوة نهر'))

    def test_an_old_database_still_opens(self):
        con = core.db()
        con.execute('ALTER TABLE posts DROP COLUMN paid_at')
        con.commit()
        con.close()
        self.assertIn('paid_at', {r[1] for r in core.db().execute('PRAGMA table_info(posts)')})
