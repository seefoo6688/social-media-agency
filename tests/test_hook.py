import contextlib, io, json, os, subprocess, sys

from base import Base, G, ROOT
import core


class Hook(Base):
    def hook(self, **d):
        r = subprocess.run([sys.executable, str(self.h / 'tools/guard.py')], input=json.dumps(d, ensure_ascii=False).encode(), capture_output=True, env={**os.environ, 'AGENCY_HOME': ''})
        self.assertEqual(r.returncode, 0, r.stderr.decode(errors='replace'))
        return r.stdout.decode()

    def test_a_new_conversation_starts_from_where_we_stand(self):
        self.work('كوب'); say = lambda s, t: self.hook(hook_event_name='UserPromptSubmit', session_id=s, prompt=t)
        out = json.loads(say('جديدة', 'شلون نختار الصوت؟'))['hookSpecificOutput']['additionalContext']
        self.assertIn('manager.md', out); self.assertIn('كوب', out)
        self.assertEqual(say('جديدة', 'وبعدين؟'), '')   # once, not with every sentence

    def test_words_are_kept_as_claude_code_sends_them(self):
        self.hook(hook_event_name='UserPromptSubmit', session_id='s', prompt='اختار الثاني\n<system-reminder>x</system-reminder>')
        self.hook(hook_event_name='UserPromptSubmit', session_id='s', prompt='<task-notification>نعم موافق</task-notification>')
        self.hook(hook_event_name='PostToolUse', tool_name='AskUserQuestion', session_id='s', tool_input={}, tool_response={'answers': {'أي شكل؟': 'البلاط'}})
        self.assertEqual([(r['kind'], r['text']) for r in core.db().execute('SELECT * FROM owner_words')], [('كتب', 'اختار الثاني'), ('اختار', 'البلاط')])
        d = self.work()
        out = self.hook(hook_event_name='PreToolUse', tool_name='Write', session_id='s', cwd=str(self.h), tool_input={'file_path': str(d / 'out' / 'a.mp4'), 'content': ''})
        self.assertEqual(json.loads(out)['hookSpecificOutput']['permissionDecision'], 'deny')
        self.assertEqual(self.hook(hook_event_name='PreToolUse', tool_name='Bash', session_id='s', cwd=str(self.h), tool_input={'command': 'ls'}), '')

    def test_the_brand_may_live_apart_from_the_system(self):
        out = io.TextIOWrapper(io.BytesIO(), encoding='utf-8')
        with contextlib.redirect_stdout(out):
            G.welcome()
        self.assertIn('قهوة نهر', json.loads(out.buffer.getvalue())['hookSpecificOutput']['additionalContext'])
        self.assertFalse((ROOT / 'data').exists(), 'the system folder holds no data')
