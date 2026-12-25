import json, shutil, subprocess
from datetime import datetime, timedelta
from pathlib import Path

from base import Writing, ROOT
import core, gates, results, turns


class Forms(Writing):
    """Each kind of content has its own road, and the idea chooses the kind."""
    def idea(self, text='فكرة', **k):
        return self.run_('idea', 'add', 'قهوة نهر', '--text', text, '--why', 'تخمين', *[x for a, b in k.items() for x in ('--' + a, b)])

    def pieces(self, d, names, size='1080x1350'):
        (d / 'out').mkdir(exist_ok=True)
        for f in (d / 'out').iterdir():
            f.unlink()
        subprocess.run(['magick', '-size', size, 'gradient:red-blue', str(d / 'one.jpg')], check=True)
        for n in names:
            shutil.copy(d / 'one.jpg', d / 'out' / n)

    def post(self, d, **k):
        (d / 'post.json').write_text(json.dumps({'caption': 'أرسله', 'hashtags': [], 'looks_real_and_made_by_ai': False, **k}, ensure_ascii=False), encoding='utf-8')

    def test_every_form_has_a_whole_road(self):
        s = ROOT / 'skills/formats'
        table = (s / 'SKILL.md').read_text(encoding='utf-8')
        for style in core.STYLES:
            self.assertIn(f'| `{style}` |', table)
        for k in core.KINDS:
            t = (s / f'{k}.md').read_text(encoding='utf-8')
            self.assertIn(f'`{k}`', table)
            for part in ('Workflow', 'Write', 'Make', 'Check', 'Judge'):
                self.assertIn(f'## {part}\n', t, k)
            for style in __import__('re').findall(r'^\| `([^`]+)`', t, 8):
                self.assertIn(style, core.STYLES, k)

    def test_the_idea_brings_its_form(self):
        b = 'قهوة نهر'
        self.assertIn('كاروسيل', self.run_('idea', 'add', b, '--text', 'س', '--why', 'تخمين', '--kind', 'فيلم', ok=False))
        self.assertIn('كواليس', self.run_('idea', 'add', b, '--text', 'س', '--why', 'تخمين', '--style', 'درامي', ok=False))
        self.idea(kind='كاروسيل', style='شرح', fit='ست خطوات يرجع إليها')
        self.assertIn('كاروسيل، شرح، لأن: ست خطوات', self.run_('idea', 'list', b))
        self.run_('work', 'new', b, 'w', '--idea', 1)
        p = core.need_post(core.db(), *self.B)
        self.assertEqual((p['kind'], p['style'], p['form_why']), ('carousel', 'شرح', 'ست خطوات يرجع إليها'))
        for who in ('creative', 'producer', 'reviewer'):
            self.assertIn('formats/carousel.md', self.bag(who), who)
        self.assertNotIn('ست خطوات', self.bag('reviewer'))   # he judges the piece, not our reasons

    def test_no_form_no_drawing(self):
        self.run_('work', 'new', *self.B)
        d = core.work_dir(core.need_post(core.db(), *self.B))
        (d / 'brief.md').write_text('- الشخص: طالب', encoding='utf-8')
        self.assertIn('work form', self.run_('status'))
        self.assertIn('لا ترسم', self.bag('producer'))
        (d / 'directions' / 'الظل.md').write_text('بطاقة', encoding='utf-8')
        self.assertEqual(self.turn(), 'creative')
        self.run_('work', 'form', *self.B, '--kind', 'image', ok=False)   # a choice without a way of telling and a reason is not a choice
        self.run_('work', 'form', *self.B, '--kind', 'صورة', '--style', 'موقف', '--why', 'تُفهم بنظرة')
        self.assertEqual(self.turn(), 'producer')

    def test_the_form_the_owner_chose_changes_only_with_them(self):
        d = self.work(); self.look(); (d / 'brief.md').write_text('- الشخص: طالب', encoding='utf-8')
        self.run_('work', 'form', *self.B, '--style', 'شرح', '--why', 'س')   # how it is told is still ours
        self.assertIn('approve look', self.run_('work', 'form', *self.B, '--kind', 'carousel', '--why', 'س', ok=False))
        self.idea('فكرة-ثانية', kind='story', style='تفاعل', fit='س')
        self.assertIn('بقي ريل', self.run_('idea', 'take', 'قهوة نهر', 1, '--work', 'w'))
        self.assertEqual(core.need_post(core.db(), *self.B)['kind'], 'reel')
        self.run_('choose', *self.B, '--shown', 'صفحات', '--suggest', 'صفحات', '--why', 'س', '--basis', 'إحساس', '--sure', 50)
        self.says('صفحات أحلى')
        self.run_('approve', 'look', 'قهوة نهر', '--work', 'w', '--words', 'صفحات أحلى', '--picked', 'صفحات', '--kind', 'carousel')
        self.assertEqual(core.need_post(core.db(), *self.B)['kind'], 'carousel')

    def test_a_trial_is_a_reel(self):
        self.run_('work', 'new', 'قهوة نهر', 'x', '--kind', 'carousel', '--trial', ok=False)
        self.run_('work', 'new', 'قهوة نهر', 'y', '--trial')
        self.assertEqual(core.need_post(core.db(), 'قهوة نهر', 'y')['kind'], 'reel')

    def test_a_story_is_read_in_its_only_day(self):
        con = core.db()
        ago = lambda h: (datetime.now() - timedelta(hours=h)).isoformat(timespec='seconds')
        for i in range(6):
            self.work(f's{i}', kind='story')
            con.execute('UPDATE posts SET posted_at=? WHERE slug=?', (ago(100 + 24 * i), f's{i}')); con.commit()
            self.run_('numbers', 'قهوة نهر', f's{i}', '--views', 100 * (i + 1), '--last-views', 50 * (i + 1), '--replies', 10, '--at', ago(80 + 24 * i))
        self.work('now', kind='story'); con.execute("UPDATE posts SET posted_at=? WHERE slug='now'", (ago(21),)); con.commit()
        self.assertIn('قبل أن تختفي', turns.next_step(con, core.need_post(con, 'قهوة نهر', 'now'))[1])
        self.assertEqual(turns.next_step(con, core.need_post(con, 'قهوة نهر', 's1')), ('أحد', 'اكتمل'))
        self.assertIn('استدعِ analyst', self.run_('status'))
        r = next(x for x in results.scored(con, 'قهوة نهر') if x['slug'] == 's1')
        self.assertEqual((r['stay'], r['reply'], r['compared']), (.5, .05, 5))
        self.assertIn('الردود على الستوري', self.run_('advise', 'قهوة نهر', '--by', 'reply'))
        b = self.bag('analyst', None)
        self.assertIn('وصل إلى الأخيرة 50.0%', b); self.assertIn('قراءة الستوري', b)
        self.assertNotIn('فاتت قراءة 7 أيام', b)
        b = self.bag(work=None)
        self.assertIn('ستوري: 6 بأرقام', b); self.assertIn('ردود 60', b)
        self.assertIn('- ستوري، قصة', b); self.assertNotIn('- story', b)

    def test_the_way_of_telling_is_learned(self):
        con = core.db()
        for i in range(12):
            at = (datetime.now() - timedelta(days=40 - 2 * i)).isoformat(timespec='seconds')
            pid = core.put(con, 'posts', brand='قهوة نهر', slug=f'p{i}', folder=f'p{i}', kind='carousel', style='قصة' if i % 2 else 'شرح', posted_at=at, created=at)
            core.put(con, 'metrics', brand='قهوة نهر', post_id=pid, read_at=at, age_h=168, views=1000, viewers=1000, saves=5 if i % 2 else 60, orders=0)
        top = results.advise(con, 'قهوة نهر', by='save')['values'][0]
        self.assertEqual((top['what'], top['value']), ('style', 'شرح'))

    def test_each_form_is_checked_as_itself(self):
        run = lambda: self.run_('check', *self.B, ok=False)
        d = self.work(kind='carousel'); self.post(d)
        self.pieces(d, [f'{i}.jpg' for i in range(1, 11)]); self.assertIn('10 تأتي قبل 2', run())
        self.pieces(d, [f'{i:02d}.jpg' for i in range(1, 11)]); self.assertNotIn('10 تأتي', self.run_('check', *self.B))
        self.run_('work', 'form', *self.B, '--kind', 'image', '--why', 'س')
        self.assertIn('صورة واحدة', run())
        self.run_('work', 'form', *self.B, '--kind', 'story')
        self.pieces(d, ['01.jpg', '02.jpg'], '1080x1920'); self.post(d, caption='')
        out = self.run_('check', *self.B)
        self.assertNotIn('نص للمنشور', out); self.assertIn('on_phone', out)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'color=red:s=1080x1920:d=62:r=2', '-r', '24', '-pix_fmt', 'yuv420p', '-preset', 'ultrafast', '-movflags', '+faststart', str(d / 'out/03.mp4')], check=True)
        out = run()
        self.assertIn('حتى 60 ثانية', out); self.assertNotIn('يوقف النشر:\n- 03.mp4: بلا صوت', out)

    def test_what_only_a_phone_can_add_reaches_the_owner(self):
        import instagram as I
        d = self.work(kind='story'); self.look(); (d / 'out').mkdir(); (d / 'out/01.jpg').write_bytes(b'x')
        self.post(d, caption='', on_phone='اللوحة 1: تصويت، بنّي أم أسود')
        con = core.db(); p = core.need_post(con, *self.B); v = core.version(p)
        for k in ('check', 'facts', 'review'):
            core.put(con, 'verdicts', brand=p['brand'], post_id=p['id'], kind=k, passed=1, why='', version=v, at=core.now())
        core.put(con, 'predictions', brand=p['brand'], post_id=p['id'], metric='reply', at_least=.05, chance=50, made_at=core.now())
        self.says('انشره')
        self.run_('approve', 'publish', 'قهوة نهر', '--work', 'w', '--words', 'انشره')
        self.run_('saw', *self.B, '--text', 'طاولة وكوب وظل، والكوب يتحرك، وبقي الظل، ولم أفهم النهاية')
        self.assertIn('بنّي أم أسود', self.bag('reviewer'))
        kit = Path(self.run_('kit', *self.B).strip())
        self.assertIn('تضيفه أنت من الهاتف: اللوحة 1: تصويت، بنّي أم أسود', (kit / 'اقرأني.txt').read_text(encoding='utf-8'))
        self.assertFalse((kit / 'النص.txt').exists())
        with self.assertRaisesRegex(core.Stop, 'الهاتف'):
            I.publish(con, *self.B, every=0)

    def test_the_automatic_road_refuses_what_it_cannot_carry(self):
        import instagram as I
        d = self.work(kind='carousel'); self.look()
        con = core.db(); p = core.need_post(con, *self.B); real = gates.gate
        gates.gate = lambda *a: []   # only the files are on trial here
        try:
            for names, size, word in ((['01.jpg', '02.jpg'], '1080x1440', 'أطول'), (['01.jpg', '02.mp4'], '1080x1350', '02.mp4 ليس JPEG'), ([f'{i:02d}.jpg' for i in range(1, 12)], '1080x1350', '10 صور')):
                self.pieces(d, names, size); self.post(d)
                with self.assertRaisesRegex(core.Stop, word):
                    I.publish(con, *self.B, every=0)
            self.pieces(d, ['01.jpg', '02.jpg'])
            with self.assertRaises(core.Stop) as e:   # good files get as far as the missing login
                I.publish(con, *self.B, every=0)
            self.assertNotIn('kit', str(e.exception))
        finally:
            gates.gate = real
