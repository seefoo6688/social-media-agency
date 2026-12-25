import contextlib, io, json, subprocess, sys

from base import Base
import check, core


class Studio(Base):
    """The maker's eyes. One browser for all the faults, because opening it costs more than looking."""
    PAGE = """<!doctype html><meta charset=utf-8><style>*{margin:0}[data-page]{position:relative;width:1080px;height:1350px;overflow:hidden;background:#143d36;color:#f4e8cf;font-family:Tahoma;direction:rtl}[data-page]>*{position:absolute;right:90px;font-size:60px}</style>
<div data-page><h1 style="top:120px;font-size:110px;line-height:1.4">الشاي الذي ينتظرك</h1><p style="top:600px">سطر سليم 3,500</p></div>
<div data-page><p style="top:40px;letter-spacing:6px">متباعدة</p><p style="top:200px;color:#1c4a42">باهتة</p><p style="top:360px;right:-90px">خارجة</p><p style="top:520px">الأولى الطويلة</p><p style="top:545px">الثانية</p>
<div style="top:700px;display:flex"><span>ب</span><span>غ</span><span>د</span></div><p style="top:900px">مستورة</p><div style="top:880px;width:400px;height:130px;background:#fff"></div><p style="top:1100px;font-size:18px">صغيرة</p><p data-ok="هي اللغز" style="top:1200px;right:-60px">نصفها</p></div>"""

    def test_a_sheet_becomes_separate_things(self):
        import picture
        from PIL import Image, ImageDraw
        im = Image.new('RGBA', (600, 400)); d = ImageDraw.Draw(im)
        for box, c in (((400, 30, 500, 120), 'red'), ((40, 50, 140, 130), 'blue'), ((200, 250, 330, 360), 'green'), ((5, 5, 6, 6), 'white')):
            d.rectangle(box, fill=c)
        im.save(self.h / 's.png'); picture.split(self.h / 's.png', self.h / 'p')
        got = [Image.open(self.h / 'p' / f'{i}.png') for i in (1, 2, 3)]
        self.assertEqual([g.getpixel((g.width // 2, g.height // 2))[:3] for g in got], [(0, 0, 255), (255, 0, 0), (0, 128, 0)])
        self.assertFalse((self.h / 'p/4.png').exists(), 'dust is not a thing')
        im.convert('RGB').save(self.h / 'flat.png')
        with self.assertRaises(SystemExit):
            picture.split(self.h / 'flat.png', self.h / 'q')

    def test_sides_that_are_not_one_object_are_caught(self):
        import views, contextlib, io
        from PIL import Image, ImageDraw
        def sheet(**odd):
            im = Image.new('RGB', (1200, 500), 'white'); d = ImageDraw.Draw(im)
            for i, n in enumerate(('front', 'left', 'back', 'right')):
                o = odd.get(n, {}); x, w, top, belt = 60 + 300 * i, 160 if n in ('front', 'back') else 90, 50 + o.get('short', 0), 250 + o.get('belt', 0)
                d.rectangle((x, top, x + w + o.get('wide', 0), belt), fill=o.get('coat', (120, 60, 30))); d.rectangle((x, belt, x + w + o.get('wide', 0), 450), fill=(60, 80, 160))
                d.rectangle((x + 20, 100, x + 40, 120), fill='white')   # white inside the body is not ground
            im.save(self.h / 'v.png')
            with contextlib.redirect_stdout(io.StringIO()):
                return views.judge(self.h / 'v.png', ['front', 'left', 'back', 'right'])
        v, bad = sheet()
        self.assertEqual(bad, []); self.assertEqual(v[0][1][60, 30, 3], 255)
        for name, odd in (('left', {'short': 40}), ('right', {'belt': 50}), ('back', {'wide': 60}), ('left', {'coat': (30, 160, 60)})):
            self.assertTrue(any(name in b.split(':')[0] for b in sheet(**{name: odd})[1]), (name, odd))

    def test_a_recording_comes_with_its_licence(self):
        import sound
        d = self.work('snd'); (d / 'post.json').exists() or (d / 'post.json').write_text('{}', encoding='utf-8')
        info = {'license': 'cc0', 'url': 'x', 'title': 'Tiny Splash!.wav', 'foreign_landing_url': 'https://freesound.org/1', 'creator': 'someone'}
        old, argv = sound.ask, sys.argv
        def ask(url, limit=0):
            return b'ID3data' if url == 'x' else json.dumps({**info, 'license': 'by' if 'bbb' in url else 'cc0', 'url': 'page' if 'ccc' in url else 'x'}).encode() if url != 'page' else b'<html>'
        try:
            sound.ask, sys.argv = ask, ['sound.py', 'get', 'aaa111', 'bbb222', 'ccc333', '--out', str(d / 'project/sound')]
            with self.assertRaises(SystemExit) as e, __import__('contextlib').redirect_stdout(__import__('io').StringIO()):
                sound.main()
        finally:
            sound.ask, sys.argv = old, argv
        self.assertEqual(e.exception.code, 1)
        self.assertEqual([f.name for f in (d / 'project/sound').iterdir()], ['tiny-splash-aaa111.mp3'], 'only CC0, only real sound files')
        rows = (d / 'media.csv').read_text(encoding='utf-8-sig')
        self.assertIn('tiny-splash-aaa111.mp3,https://freesound.org/1,CC0,someone', rows)

    def test_a_heavy_reference_is_sent_lighter_at_the_same_size(self):
        import picture
        from PIL import Image
        im = Image.effect_noise((1200, 1200), 90).convert('RGB'); im.save(self.h / 'big.png'); im.convert('RGBA').save(self.h / 'cut.png')
        big, cut = picture.light([self.h / 'big.png', self.h / 'cut.png'], self.h)
        self.assertTrue(big.endswith('.jpg')); self.assertEqual(Image.open(big).size, (1200, 1200))
        self.assertTrue(cut.endswith('cut.png'), 'transparency would be lost')

    def test_a_free_plan_voice_is_not_published(self):
        d = self.work('v'); self.look('v'); (d / 'out').mkdir(exist_ok=True); (d / 'out/a.mp4').write_bytes(b'film')
        row = 'file,source,licence,owner\nv.mp3,ElevenLabs,{},x\n'
        for licence, stops in (('مجاني', True), ('', True), ('مدفوع', False)):
            (d / 'media.csv').write_text(row.format(licence), encoding='utf-8-sig')
            self.assertEqual('بلا خطة مدفوعة' in self.run_('check', 'قهوة نهر', 'v', ok=False), stops, licence)

    def test_faults_are_measured_and_follow_the_file(self):
        d = self.work('c', kind='carousel'); self.look('c')
        (d / 'project').mkdir(exist_ok=True); (d / 'project/p.html').write_text(self.PAGE, encoding='utf-8')
        r = subprocess.run([sys.executable, '-B', str(self.h / 'tools/shoot.py'), str(d / 'project/p.html'), '--kind', 'carousel', '--out', str(d / 'out')], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        good, bad = r.stdout.split('02.jpg:')
        self.assertNotIn('يوقف', good)
        for w in ('متباعدة', 'باهتة', 'خارجة', 'الثانية', '«ب»', 'مستورة'):
            self.assertRegex(bad, rf'يوقف: «?{w}')
        for w in ('صغيرة', 'نصفها'):
            self.assertRegex(bad, rf'للنظر: «{w}'); self.assertNotRegex(bad, rf'يوقف: «{w}')
        self.assertTrue((d / 'review' / 'بحجم الهاتف.jpg').exists()); self.assertEqual(sorted(f.name for f in (d / 'out').iterdir()), ['01.jpg', '02.jpg'])
        self.assertIn('متباعدة', self.run_('check', 'قهوة نهر', 'c', ok=False))   # the measure stops the gate
        (d / 'out/02.jpg').write_bytes((d / 'out/02.jpg').read_bytes() + b' ')
        self.assertIn('لم تخرج من shoot.py', self.run_('check', 'قهوة نهر', 'c', ok=False))   # another file: its measure no longer counts

    def test_samples_carry_their_card_names(self):
        d = self.work('s'); s = d / 'directions/src'; s.mkdir(parents=True); (d / 'brief.md').write_text('- الشخص: أب', encoding='utf-8')
        for n in ('ظل الباب', 'الخيط'):
            (d / f'directions/{n}.md').write_text('x', encoding='utf-8'); (s / f'{n}.html').write_text('<meta charset=utf-8><p dir=rtl style="font-size:90px;margin:500px 200px">كلام</p>', encoding='utf-8')
        (s / 'plan.md').write_text('x', encoding='utf-8')
        subprocess.run([sys.executable, '-B', str(self.h / 'tools/shoot.py'), *map(str, s.glob('*.html')), '--kind', 'reel', '--out', str(d / 'directions')], check=True, capture_output=True)
        self.assertEqual({f.name for f in (d / 'directions').glob('*.jpg')}, {'ظل الباب.jpg', 'الخيط.jpg'})
        self.assertIn('اعرض الاتجاهات', self.run_('status'))   # sources and sheets are not directions

    def test_an_image_the_script_promised_is_missing(self):
        d = self.work('n', kind='carousel'); self.look('n'); (d / 'out').mkdir(exist_ok=True)
        for i in (1, 2):
            subprocess.run(['magick', '-size', '1080x1350', 'xc:red', str(d / f'out/0{i}.jpg')], check=True)
        row = lambda n: '| الصورة | الكلمات |\n|---|---|\n' + ''.join(f'| {i} | س |\n' for i in range(1, n + 1))
        (d / 'script.md').write_text(row(3), encoding='utf-8'); self.assertIn('في النص 3 صور، وفي out 2', self.run_('check', 'قهوة نهر', 'n', ok=False))
        (d / 'script.md').write_text(row(2), encoding='utf-8'); self.assertNotIn('في النص', self.run_('check', 'قهوة نهر', 'n', ok=False))

    def test_an_empty_screen_of_any_colour(self):
        f = self.h / 'e.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=270x480:d=5:r=10', '-vf', "drawbox=c=0xF4E8CF:t=fill:enable='between(t,2,3.4)'", '-pix_fmt', 'yuv420p', '-preset', 'ultrafast', str(f)], check=True)
        (s, d), = check.empty(f, []); self.assertAlmostEqual(s, 2, delta=.3); self.assertAlmostEqual(d, 1.4, delta=.4)
        self.assertEqual(check.empty(f, [(1.8, 1.8)]), [])   # already reported as black

    def test_a_film_instagram_refuses(self):
        d = self.work('v'); (d / 'out').mkdir(exist_ok=True); f = d / 'out/a.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=1080x1920:d=2:r=12', '-f', 'lavfi', '-i', 'sine=f=60:r=96000:d=2', '-shortest', '-pix_fmt', 'yuv444p', '-preset', 'ultrafast', '-c:a', 'aac', str(f)], check=True)
        r = check.run(self.h, core.need_post(core.db(), 'قهوة نهر', 'v'), d); t = ' '.join(r['stop'])
        for w in ('yuv444p', '12 صورة', 'أقل المسموح 3', 'faststart'):
            self.assertIn(w, t)
        self.assertIn('سماعة الهاتف', ' '.join(r['look'])); self.assertIn('لقطات.jpg', r['sheet'])

    def test_what_reaches_the_maker(self):
        d = self.work('old', kind='image'); (d / 'out').mkdir(exist_ok=True); (d / 'out/1.jpg').write_bytes(b'x')
        self.work('new', kind='image'); self.look('new')
        (core.brand_dir('قهوة نهر') / 'reports').mkdir(exist_ok=True); (core.brand_dir('قهوة نهر') / 'reports/2026-12-20.md').write_text('## للمبدع\nسر-المبدع\n\n## للمنتج\nخرجوا-عند-الثالثة\n', encoding='utf-8')
        self.run_('lesson', 'add', '--brand', 'general', '--text', 'صنع: الورق-يحتاج-ظلاً', '--source', 'old')
        b = self.run_('pack', 'producer', 'قهوة نهر', 'new')
        for w in ('old/out/1.jpg', 'خرجوا-عند-الثالثة', 'الورق-يحتاج-ظلاً', 'عجبني الظل', 'studio/SKILL.md', '--kind image'):
            self.assertIn(w, b)
        self.assertNotIn('سر-المبدع', b)
