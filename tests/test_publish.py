import json, subprocess
from pathlib import Path

from base import Base


class Publish(Base):
    def make(self, d, colour='orange', audio=True, size='1080x1920'):
        (d / 'out').mkdir(exist_ok=True)
        a = ['-f', 'lavfi', '-i', 'anoisesrc=d=3:a=0.3:c=pink,loudnorm=I=-14:TP=-2'] if audio else []
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', f'testsrc2=s={size}:d=3:r=30', *a, '-shortest', '-pix_fmt', 'yuv420p', '-ar', '48000', '-movflags', '+faststart', '-vf', f'drawbox=c={colour}:t=20', str(d / 'out/a.mp4')], check=True)

    def caption(self, d, **k):
        (d / 'post.json').write_text(json.dumps({'caption': 'أرسله لصديقك', 'hashtags': [], 'looks_real_and_made_by_ai': False, 'ai_label': False, **k}, ensure_ascii=False), encoding='utf-8')

    def test_the_whole_road(self):
        d = self.work(); self.look(); self.make(d); self.caption(d)
        W = ('قهوة نهر', 'w')
        self.assertIn('المدقق', self.run_('gate', *W, 'publish', ok=False))
        self.says('انشره')
        self.assertIn('افحص', self.run_('approve', 'publish', 'قهوة نهر', '--work', 'w', '--words', 'انشره', ok=False))
        self.run_('check', *W)
        self.run_('verdict', *W, 'facts', 'pass', '--why', 'بلا معلومات')
        self.review('pass', 'واضح')
        self.run_('predict', *W, '--at-least', 1.5, '--chance', 30, '--why', 'س')
        self.assertIn('لم يوافق على النشر', self.run_('gate', *W, 'publish', ok=False))
        self.says('شفته، انشره')
        self.run_('approve', 'publish', 'قهوة نهر', '--work', 'w', '--words', 'شفته، انشره')
        raw = self.run_('kit', *W); kit = Path(raw.strip())
        self.assertTrue((kit / 'a.mp4').exists() and 'أرسله' in (kit / 'النص.txt').read_text(encoding='utf-8'), raw)
        self.caption(d, caption='كلام آخر')   # touched after the yes
        self.assertIn('تغيّر العمل', self.run_('kit', *W, ok=False))
        self.run_('work', 'posted', *W, ok=False)

    def test_faults_put_in_on_purpose_are_caught(self):
        d = self.work(); self.look()
        self.make(d, audio=False, size='1080x1080'); self.caption(d, looks_real_and_made_by_ai=True)
        (d / 'facts.csv').write_text('claim,source,date,verdict,note\nبُنيت سنة 750,كتاب,,خاطئ,\n', encoding='utf-8')
        (d / 'project/assets').mkdir(parents=True)
        (d / 'project/assets/logo.png').write_bytes(b'changed'); (d / 'project/assets/m.mp3').write_bytes(b'x')
        (self.h / 'brands/قهوة نهر/assets/logo.png').write_bytes(b'real')
        out = self.run_('check', 'قهوة نهر', 'w', ok=False)
        for w in ('بلا صوت', 'المقاس', 'وسم', 'لم تثبت', 'اللوغو', 'm.mp3'):
            self.assertIn(w, out)

    def test_an_empty_logo_file_is_noticed(self):
        d = self.work(); (d / 'out').mkdir(); (d / 'out/1.png').write_bytes(b'x')
        logo = self.h / 'brands/قهوة نهر/assets/logo.png'
        subprocess.run(['magick', '-size', '50x50', 'xc:white', str(logo)], check=True)
        self.assertIn('المعتمد نفسه فارغ', self.run_('check', 'قهوة نهر', 'w', ok=False))
        subprocess.run(['magick', '-size', '50x50', 'gradient:red-blue', str(logo)], check=True)
        self.assertNotIn('المعتمد نفسه فارغ', self.run_('check', 'قهوة نهر', 'w', ok=False))

    def test_autopilot_only_inside_a_template_the_owner_approved(self):
        d = self.work(); self.look()
        (d / 'look.json').write_text(json.dumps({'vibe': 'هادئ', 'topic': 'صباح'}, ensure_ascii=False), encoding='utf-8')
        self.run_('template', 'save', 'قهوة نهر', '--name', 'ليل النهر', '--work', 'w')
        kept = json.loads((self.h / 'brands/قهوة نهر/templates/ليل النهر/template.json').read_text(encoding='utf-8'))['keeps']
        self.assertEqual(kept, {'vibe': 'هادئ'})
        d2 = self.work('w2'); (d2 / 'look.json').write_text('{"template": "ليل النهر"}', encoding='utf-8')
        self.run_('work', 'look', 'قهوة نهر', 'w2')
        self.run_('gate', 'قهوة نهر', 'w2', 'produce', ok=False)
        self.says('خلّيها تشتغل وحدها')
        self.run_('approve', 'autonomy', 'قهوة نهر', '--words', 'تشتغل وحدها', '--level', 3)
        self.run_('gate', 'قهوة نهر', 'w2', 'produce')
        self.work('w3')
        self.run_('gate', 'قهوة نهر', 'w3', 'produce', ok=False)
