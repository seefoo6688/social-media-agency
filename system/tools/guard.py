"""Runs inside Claude Code on every step in this project (see hooks.json).
1. Keeps the owner's own words, so an approval can be proven.
2. Stops the real production of a piece whose look the owner has not chosen.
3. Keeps each brand apart: one helper, or one conversation, works on one brand.
4. Keeps the login keys and the numbers file out of reach.
5. Never lets an ad start spending: only the owner presses that, in Ads Manager.
6. Keeps each expert in his own seat: the manager does not write, draw or judge, and does not hand a judge his opinion.
7. Puts the manager's role and where each work stands in front of a new conversation: told to look for it, it often answered from memory instead.
It is a seat belt against mistakes, not a wall against someone determined to go around it.
"""
import fnmatch, json, os, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import core, gates

MACHINE = ('<agent-message', '<task-notification', '<side-sessions-event', '<ci-monitor-event', 'Another Claude session', '<scheduled-task', '[موعد تلقائي]')   # an alarm we set ourselves is not the owner speaking

WRITES = re.compile(r'\b(?:insert\s+(?:or\s+\w+\s+)?into|replace\s+into|update\s+\S+\s+set|delete\s+from|(?:drop|alter|create)\s+\w+|rm|mv|del|(?:Remove|Move|Clear)-Item)\b', re.I)   # a statement that writes, not the word replace() in a script that only reads


def remember(d):
    con = core.db()
    if d['hook_event_name'] == 'UserPromptSubmit':
        t = re.sub(r'<system-reminder.*?</system-reminder[^>]*>', '', d.get('prompt') or '', flags=re.S).strip()
        if t and not d.get('agent_id') and not any(m in t for m in MACHINE):
            first = not core.one(con, 'SELECT 1 FROM owner_words WHERE session=?', d.get('session_id'))
            core.put(con, 'owner_words', at=core.now(), session=d.get('session_id'), kind='كتب', question=None, text=t[:4000])
            if first:
                welcome()
        return
    r = d.get('tool_response')
    ans = (r.get('answers') if isinstance(r, dict) else None) or (d.get('tool_input') or {}).get('answers') or {}
    for q, x in ans.items():
        core.put(con, 'owner_words', at=core.now(), session=d.get('session_id'), kind='اختار', question=q, text=x if isinstance(x, str) else json.dumps(x, ensure_ascii=False))


def welcome():
    try:
        now = subprocess.run([sys.executable, str(Path(__file__).with_name('agency.py')), 'status'], capture_output=True, timeout=8, env={**os.environ, 'AGENCY_HOME': str(core.HOME)}).stdout.decode('utf-8', 'replace').strip()
    except (OSError, subprocess.SubprocessError):
        now = ''
    say = ('You are the manager of this agency, talking with the owner. Before answering anything about a brand, its content, voice, customers or numbers: '
           f'read {core.ENGINE.as_posix()}/agents/manager.md and brands/<brand>/brand.md, then the skill of the step (voice and sound: studio; a plan: week). '
           'General advice the agency has already decided on is a wrong answer.\n\nagency.py status, now:\n' + now[:4000])
    sys.stdout.buffer.write(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': say}}, ensure_ascii=False).encode('utf-8'))


def homes(text, cwd):
    found = {Path(cwd or '.')} | {Path(m) for m in re.findall(r'((?:[A-Za-z]:|/[a-z](?=/))[^"\'|;&\n]*?)/(?:brands|data)\b', text)}
    for h in found:
        h = Path(re.sub(r'^/([a-z])/', r'\1:/', h.as_posix()))
        if (h / 'tools' / 'agency.py').exists():
            yield h


MINE = 'تشغيل الإعلان ورفع مبلغه بيد صاحب الوكالة وحده، من مدير الإعلانات. جهّز الخطوات والأرقام واطلبها منه.'


def spends(tool, i):
    """True when this step could start an ad, or make a running one cost more."""
    if tool in ('Bash', 'PowerShell'):
        c = str(i.get('command') or '')
        if not re.search(r'\bmeta\s+ads\b|graph\.facebook\.com|facebook_business', c, re.I):
            return False
        return bool(re.search(r'status\W{1,8}(\w+\.)*ACTIVE\b|\b(activate|resume|boost)\b|\bupdate\b.*(budget|end.?time|spend.?cap|bid.?amount)', c, re.I | re.S))
    if not str(tool).startswith('mcp__') or not re.search(r'(?<![a-z])(ads?|meta|facebook)(?![a-z])', tool, re.I):
        return False
    do = tool.split('__')[-1].lower()
    if re.search(r'(^|_)(get|list|search|read|insights?|preview)(_|$)', do):
        return False
    if re.search(r'activate|boost|resume|unpause|enable|publish|launch', do) and 'deactivate' not in do:
        return True
    said = json.dumps(i, ensure_ascii=False).replace('\\', '')
    return bool(re.search(r'status"\s*:\s*"ACTIVE"', said, re.I) or ('update' in do or 'edit' in do) and re.search(r'budget|end_?time|spend_?cap|bid_?amount', said, re.I))


EXPERTS = ('researcher', 'creative', 'fact-checker', 'producer', 'reviewer', 'analyst', 'ads')
OPINION = re.compile(r'(?<!\w)و?(?:أعجبني|أعجبنا|يعجبني|رائع|رائعة|ممتاز|ممتازة|أظن|أعتقد|نعتقد|برأيي|رأيي|متأكد|متأكدة|متأكدون|نتوقع|توقعنا|مرّره|مرره|قصدنا|أردنا)(?!\w)|\b(?:I think|I believe|we think|looks? (?:good|great)|should pass|in my opinion|we expect)\b', re.I)
LEADING = re.compile(r'(?<!\w)(?:أثبت|أثبتي|اثبت|أكّد|أكد|تأكد أن|تأكد من أن|ما يثبت|دليلاً? (?:على )?أن)(?!\w)|\b(?:prove|confirm) that\b|\bevidence that\b', re.I)
SEATS = ((r'content/[^/]+/(script\.md|look\.json)', 'creative'), ('content/[^/]+/directions/', 'creative أو producer'), ('content/[^/]+/(project|out)/', 'producer'), ('studies/', 'researcher'), ('reports/', 'analyst'), ('ads/', 'ads'))


def briefing(i, names):
    """What the manager tells an expert. A hoped-for answer comes back confirmed, and a judge who heard praise is no judge."""
    who, said = i.get('subagent_type'), str(i.get('prompt') or '')
    if who == 'manager':
        return 'المدير هو هذه المحادثة نفسها، فلا يُستدعى. استدعِ الخبير الذي يحتاجه العمل.'
    if who not in EXPERTS:
        return
    rest, hit = said, []
    for n in sorted(names, key=len, reverse=True):
        t = re.sub(rf'(?<!\w){re.escape(n)}(?!\w)', ' ', rest)
        hit, rest = hit + [n] * (t != rest), t
    if len(hit) > 1:
        return f"براندان في طلب واحد: {'، '.join(hit)}. لكل براند خبير وحده."
    rest = re.sub(r'"[^"]*"|«[^»]*»', ' ', rest)   # a quoted claim or a work's name is not our opinion
    if who == 'researcher' and (m := LEADING.search(rest)):
        return f'«{m[0]}» يطلب من الباحث جواباً محدداً. اكتبه سؤالاً مفتوحاً، ومعه القرار الذي ينتظره.'
    if who in ('reviewer', 'fact-checker') and (m := OPINION.search(rest)):
        return f'«{m[0]}» رأي أو توقع. أعطه البراند والعمل فقط، أو الادعاء وحده، حتى يحكم بنفسه.'


def seat(d, text, runs):
    """Work done in another's chair is work nobody checked. No agent_id means the main conversation: the manager."""
    main, who = not d.get('agent_id'), d.get('agent_type')
    if not main and who not in EXPERTS:
        return
    if runs:
        for pat, owner in ((r'agency\.py\W+saw\b|agency\.py\W+verdict\b.*?\breview\s+(pass|fail)\b', 'reviewer'), (r'agency\.py\W+fact\s+judge\b|agency\.py\W+verdict\b.*?\bfacts\s+(pass|fail)\b', 'fact-checker')):
            if re.search(pat, text, re.S) and (main or who != owner):
                return f'هذا الحكم لـ {owner} وحده. استدعه وأعطه البراند والعمل فقط.'
    elif main and d.get('tool_name') in ('Write', 'Edit', 'NotebookEdit'):
        for pat, owner in SEATS:
            if re.search(rf'brands/(?!_template/)[^/]+/{pat}', text):
                return f'هذا الملف شغل {owner}. استدعه، ولا تكتبه من محادثة المدير.'


def judge(d):
    i, tool = d.get('tool_input') or {}, d.get('tool_name')
    if spends(tool, i):
        return MINE
    if tool in ('Agent', 'Task'):
        return briefing(i, [b.name for h in homes('', d.get('cwd')) if (h / 'brands').exists() for b in (h / 'brands').iterdir() if b.is_dir() and b.name != '_template'])
    text = '\n'.join(str(i[k]) for k in ('file_path', 'notebook_path', 'path', 'pattern', 'glob', 'command') if i.get(k)).replace('\\ ', ' ').replace('\\', '/')
    runs = tool in ('Bash', 'PowerShell')
    if 'secrets.env' in text:
        return 'ملف المفاتيح يكتبه صاحب الوكالة بنفسه، ولا يقرأه أحد. الأدوات تأخذ منه ما تحتاجه وحدها.'
    if 'agency.db' in text and (tool in ('Write', 'Edit') or (runs and WRITES.search(text))):
        return 'الأرقام والموافقات تتغير عن طريق tools/agency.py فقط.'
    if runs and 'owner_words' in text and 'select' not in text.lower():
        return 'كلمات صاحب الوكالة تُحفظ آلياً فقط.'
    if why := seat(d, text, runs):
        return why
    whole, places = text, list(homes(text, d.get('cwd')))
    for h in places:
        text = whole
        for o in places:   # a path inside another copy of the agency is that copy's business
            if o.resolve() != h.resolve():
                p = o.as_posix()
                text = text.replace(p + '/', '\0/').replace('/' + p[0].lower() + p[2:] + '/', '\0/')
        text = re.sub(r'\0/[^"\'|;&\n]*', '', text)
        names = [b.name for b in (h / 'brands').iterdir() if b.is_dir() and b.name != '_template'] if (h / 'brands').exists() else []
        hit = [n for n in names if re.search(rf'brands/{re.escape(n)}(?=[/"\'\s*]|$)', text)]
        if runs:   # a command of ours names the brand as a plain word
            hit += [n for n in names if n not in hit and re.search(r'agency\.py|find\.py', text) and re.search(rf'(?<=[\s"\'=]){re.escape(n)}(?=[\s"\']|$)', text)]
        if len(names) > 1 and tool in ('Grep', 'Bash', 'PowerShell') and re.search(r'brands/?(\*|["\'\s]|$)', text) and not re.match(r'\s*(ls|dir)\b', text) and not hit:
            return 'هذا يفتح ملفات كل البراندات معاً. حدّد مجلد براند واحد.'
        if len(set(hit)) > 1:
            return 'براندان في خطوة واحدة. كل براند وحده.'
        if hit:
            lock = h / 'data' / 'locks' / re.sub(r'\W', '', d.get('agent_id') or d.get('session_id') or 'x')
            mine = lock.read_text(encoding='utf-8') if lock.exists() else None
            if mine and mine != hit[0] and mine in names:
                return f'هذه المحادثة تعمل على براند «{mine}»، فلا تفتح ملفات «{hit[0]}». لكل براند محادثة أو خبير خاص به.'
            lock.parent.mkdir(parents=True, exist_ok=True)
            lock.write_text(hit[0], encoding='utf-8')
        if tool in ('Write', 'Edit', 'NotebookEdit') or runs:
            for b, folder in set(re.findall(r'brands/([^/\n"\']+)/content/([^/\n"\']+)/(?:project|out)\b', text)):
                con = core.db(h)
                ps = [p for p in con.execute('SELECT * FROM posts WHERE brand=?', (b,)) if fnmatch.fnmatchcase(p['folder'], folder)]   # the name may be written with a star
                why = next((w for p in ps if (w := gates.gate(con, p, 'produce', h))), []) if ps else ['هذا العمل غير مسجّل. أنشئه بالأمر work new.']
                if why:
                    return 'لا يبدأ الإنتاج: ' + ' '.join(why) + ' المسودات والاتجاهات مكانها مجلد directions، وهي حرة.'


def main():
    d = json.loads(sys.stdin.buffer.read().decode('utf-8'))
    if d.get('hook_event_name') != 'PreToolUse':
        return remember(d)
    why = judge(d)
    if why:
        sys.stdout.buffer.write(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny', 'permissionDecisionReason': why}}, ensure_ascii=False).encode('utf-8'))


if __name__ == '__main__':
    main()
