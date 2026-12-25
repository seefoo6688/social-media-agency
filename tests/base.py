"""What every test stands on: a throwaway brand folder. Never touches real brands or real numbers."""
import contextlib, io, os, shutil, sys, tempfile, unittest, warnings
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / 'system'
sys.path.insert(0, str(ROOT / 'tools'))
import agency, core, guard as G, turns

STUDY = """# ممَّ يخاف الناس قبل شراء القهوة؟

## الخلاصة
يخافون من الطعم المر.

## ماذا وجدنا
- يخافون من المرارة. [قوي] (6 أصوات، https://www.youtube.com/watch?v=abc 2026)
- نستنتج أن التذوق يطمئن. [تخمين]

## بكلمات الناس
- «خفت تطلع مُرّة … بس طلعت طيبة» (العراق، https://youtu.be/abc?si=x)

## ما يخالف
- بعضهم يحب المرارة.

## لم أجد
- كم مرة يشترون.

إذن علينا أن نبدأ بالتذوق.
"""


class Base(unittest.TestCase):
    def setUp(self):
        warnings.simplefilter('ignore', ResourceWarning)   # our own helpers leave connections to the collector; its note must not land in a command's output
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        core.HOME = self.h = Path(self.t.name) / 'بيت الوكالة'
        shutil.copytree(ROOT / 'tools', self.h / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT / 'template', self.h / 'template')
        (self.h / 'sounds').mkdir()
        self.run_('brand', 'new', 'قهوة نهر', '--kind', 'مقهى')

    def tearDown(self):
        self.t.cleanup()

    def run_(self, *a, ok=True):
        out, err, code = io.StringIO(), io.StringIO(), 0
        for s in (out, err):
            s.reconfigure = lambda **k: None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                agency.main([str(x) for x in a])
            except SystemExit as e:
                code = e.code
        self.assertEqual(code == 0, ok, out.getvalue() + err.getvalue())
        return out.getvalue() + err.getvalue()

    def says(self, text, question=None, at=None):
        core.put(core.db(), 'owner_words', at=at or core.now(), session='s', kind='كتب', question=question, text=text)

    def work(self, slug='w', brand='قهوة نهر', kind='reel'):
        self.run_('work', 'new', brand, slug, '--kind', kind, '--style', 'قصة')
        return core.work_dir(core.need_post(core.db(), brand, slug))

    def look(self, slug='w'):
        self.run_('choose', 'قهوة نهر', slug, '--shown', 'الظل|البلاط', '--suggest', 'الظل', '--why', 'فكرة واحدة', '--basis', 'إحساس', '--sure', 50)
        self.says('عجبني الظل')
        self.run_('approve', 'look', 'قهوة نهر', '--work', slug, '--words', 'عجبني الظل', '--picked', 'الظل')

    def review(self, result, why, slug='w', grade=None):
        """A whole review: the cold look, then the verdict."""
        self.run_('saw', 'قهوة نهر', slug, '--text', 'طاولة وكوب وظل، والكوب يتحرك، وبقي الظل، ولم أفهم النهاية')
        return self.run_('verdict', 'قهوة نهر', slug, 'review', result, '--grade', grade or (4 if result == 'pass' else 2), '--why', why)

    def judge(self, tool, who='a1', **i):
        return G.judge({'tool_name': tool, 'tool_input': i, 'agent_id': who, 'cwd': str(self.h)})


class Writing(Base):
    """For whoever follows one work from its card to its words."""
    B = ('قهوة نهر', 'w')

    def bag(self, who='creative', work='w'):
        return self.run_('pack', who, 'قهوة نهر', *([work] if work else []))

    def turn(self):
        con = core.db()
        try:
            return turns.next_step(con, core.need_post(con, *self.B))[0]
        finally:
            con.close()

    def old(self, f, seconds):   # as if written that long ago (or, below zero, that far ahead)
        t = datetime.now().timestamp() - seconds
        os.utime(f, (t, t))

    def written(self, d):
        (d / 'script.md').write_text('نص-أول\nحقائق للتدقيق: لا شيء', encoding='utf-8'); (d / 'look.json').write_text('{"vibe": "هادئ"}', encoding='utf-8')
        self.old(d / 'script.md', 60)
