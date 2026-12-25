"""The ground everything stands on: where files live, the database, and reading a brand, a work or a table.
HOME is where a brand's data lives. ENGINE is this system's own folder. Read them as core.HOME, never by copy: tests move them."""
import csv, hashlib, io, json, os, re, sqlite3
from datetime import datetime
from pathlib import Path

ENGINE = Path(__file__).resolve().parent.parent
HOME = Path(os.environ.get('AGENCY_HOME') or ENGINE)
LOOK = ['template', 'visual_language', 'vibe', 'colors', 'font', 'sound', 'characters', 'opening', 'ask', 'topic', 'creative_key']   # ask: what it requests, and whether the price shows
KINDS = {'reel': 'ريل', 'video': 'فيديو طويل', 'carousel': 'كاروسيل', 'story': 'ستوري', 'image': 'صورة'}
STYLES = ['قصة', 'شرح', 'تجربة المنتج', 'كواليس', 'جواب', 'مقارنة', 'تفاعل', 'زبون', 'رأي', 'موقف', 'عرض', 'آخر']   # the way of telling: a closed list, so that results can be counted
SCHEMA = '''
CREATE TABLE IF NOT EXISTS brands(name TEXT PRIMARY KEY, kind TEXT, autonomy INTEGER DEFAULT 1, created TEXT);
CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY, brand TEXT NOT NULL REFERENCES brands(name), slug TEXT NOT NULL, folder TEXT,
  platform TEXT DEFAULT 'instagram', kind TEXT, topic TEXT, creative_key TEXT, template TEXT, visual_language TEXT, vibe TEXT, colors TEXT,
  font TEXT, sound TEXT, characters TEXT, opening TEXT, length_s REAL, trial INTEGER DEFAULT 0, paid INTEGER DEFAULT 0, idea_source TEXT,
  ig_id TEXT, url TEXT, posted_at TEXT, created TEXT, UNIQUE(brand, slug));
CREATE TABLE IF NOT EXISTS choices(id INTEGER PRIMARY KEY, brand TEXT NOT NULL, post_id INTEGER, shown TEXT, suggest TEXT, reason TEXT, basis TEXT,
  confidence INTEGER, made_at TEXT, picked TEXT, picked_at TEXT);
CREATE TABLE IF NOT EXISTS approvals(id INTEGER PRIMARY KEY, brand TEXT NOT NULL, post_id INTEGER, what TEXT, answer TEXT, words TEXT, word_id INTEGER,
  amount REAL, currency TEXT, version TEXT, at TEXT);
CREATE TABLE IF NOT EXISTS owner_words(id INTEGER PRIMARY KEY, at TEXT, session TEXT, kind TEXT, question TEXT, text TEXT);
CREATE TABLE IF NOT EXISTS verdicts(id INTEGER PRIMARY KEY, brand TEXT NOT NULL, post_id INTEGER, kind TEXT, passed INTEGER, why TEXT, version TEXT, at TEXT);
CREATE TABLE IF NOT EXISTS claims(id INTEGER PRIMARY KEY, brand TEXT NOT NULL, post_id INTEGER, claim TEXT, verdict TEXT, source TEXT, proof TEXT, note TEXT, until TEXT, at TEXT, fixed TEXT);
CREATE TABLE IF NOT EXISTS predictions(id INTEGER PRIMARY KEY, brand TEXT NOT NULL, post_id INTEGER, metric TEXT, at_least REAL, chance INTEGER,
  reason TEXT, made_at TEXT, actual REAL, hit INTEGER, judged_at TEXT);
CREATE TABLE IF NOT EXISTS metrics(id INTEGER PRIMARY KEY, brand TEXT NOT NULL, post_id INTEGER, read_at TEXT, age_h REAL, source TEXT, views INTEGER,
  viewers INTEGER, likes INTEGER, comments INTEGER, shares INTEGER, saves INTEGER, skip_rate REAL, avg_watch_s REAL, follows INTEGER,
  messages INTEGER, orders INTEGER);
CREATE TABLE IF NOT EXISTS competitors(id INTEGER PRIMARY KEY, brand TEXT NOT NULL, account TEXT, url TEXT, topic TEXT, posted_at TEXT, seen_at TEXT,
  views INTEGER, likes INTEGER, comments INTEGER, paid INTEGER, note TEXT);
CREATE TABLE IF NOT EXISTS funnel(id INTEGER PRIMARY KEY, brand TEXT NOT NULL, post_id INTEGER, at TEXT, opened INTEGER, installed INTEGER,
  first_result INTEGER, paid INTEGER);
CREATE TABLE IF NOT EXISTS account(id INTEGER PRIMARY KEY, brand TEXT NOT NULL REFERENCES brands(name), at TEXT, days INTEGER, followers INTEGER,
  gained INTEGER, viewers INTEGER, visits INTEGER, messages INTEGER, orders INTEGER, source TEXT);
CREATE TABLE IF NOT EXISTS lessons(id INTEGER PRIMARY KEY, brand TEXT, text TEXT, hits INTEGER DEFAULT 1, misses INTEGER DEFAULT 0, source TEXT,
  created TEXT, review_at TEXT, dropped TEXT);
CREATE TABLE IF NOT EXISTS ideas(id INTEGER PRIMARY KEY, brand TEXT NOT NULL REFERENCES brands(name), text TEXT NOT NULL, why TEXT, send TEXT, bold INTEGER DEFAULT 0,
  state TEXT DEFAULT 'new', reason TEXT, post_id INTEGER, created TEXT);
CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY, brand TEXT NOT NULL REFERENCES brands(name), post_id INTEGER, asker TEXT, text TEXT NOT NULL, at TEXT, answer TEXT, closed TEXT);
CREATE TABLE IF NOT EXISTS bags(id INTEGER PRIMARY KEY, brand TEXT NOT NULL, post_id INTEGER, expert TEXT, parts TEXT, chars INTEGER, at TEXT);
CREATE TABLE IF NOT EXISTS templates(brand TEXT NOT NULL, name TEXT, post_id INTEGER, look TEXT, created TEXT, PRIMARY KEY(brand, name));
'''


class Stop(Exception):
    """A refusal, said in plain Arabic."""


def now():
    return datetime.now().isoformat(timespec='seconds')


def db(home=None):
    p = Path(home or HOME) / 'data' / 'agency.db'
    p.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(p, timeout=15)
    con.row_factory = sqlite3.Row
    con.executescript('PRAGMA foreign_keys=ON;' + SCHEMA)
    # paid_at: when money was first put behind a post. saved_at: when we learned the number. form_why: why this form fits the idea. last_views: who reached a story's last frame
    for t, c, k in (('posts', 'paid_at', 'TEXT'), ('posts', 'ask', 'TEXT'), ('metrics', 'saved_at', 'TEXT'), ('posts', 'style', 'TEXT'), ('posts', 'form_why', 'TEXT'),
                    ('ideas', 'kind', 'TEXT'), ('ideas', 'style', 'TEXT'), ('ideas', 'form_why', 'TEXT'), ('metrics', 'replies', 'INTEGER'), ('metrics', 'last_views', 'INTEGER'), ('questions', 'to_owner', 'INTEGER DEFAULT 0'),
                    ('posts', 'due', 'TEXT'), ('posts', 'planned_at', 'TEXT'), ('posts', 'publishing', 'TEXT')):   # due: when it goes out. planned_at: when that was written. publishing: sent to Instagram, answer not known yet
        if c not in {r[1] for r in con.execute(f'PRAGMA table_info({t})')}:
            con.execute(f'ALTER TABLE {t} ADD COLUMN {c} {k}')
            con.commit()
    return con


def put(con, table, **v):
    cur = con.execute(f"INSERT INTO {table}({','.join(v)}) VALUES({','.join('?' * len(v))})", list(v.values()))
    con.commit()
    return cur.lastrowid


def one(con, q, *a):
    return con.execute(q, a).fetchone()


def brand_dir(name, home=None):
    return Path(home or HOME) / 'brands' / name


def need_brand(con, name):
    b = one(con, 'SELECT * FROM brands WHERE name=?', name)
    if not b:
        raise Stop(f'لا يوجد براند باسم «{name}». أنشئه أولاً: brand new "{name}" --kind ...')
    return b


def need_post(con, brand, slug):
    need_brand(con, brand)
    p = one(con, 'SELECT * FROM posts WHERE brand=? AND (slug=? OR folder=?)', brand, slug, slug)
    if not p:
        raise Stop(f'لا يوجد عمل باسم «{slug}» عند «{brand}».')
    return p


def work_dir(p, home=None):
    return brand_dir(p['brand'], home) / 'content' / p['folder']


def read_json(path):
    """Experts write these by hand: a broken one is named in plain words, not thrown as a crash."""
    t = path.read_text(encoding='utf-8-sig', errors='replace').strip() if path.exists() else ''
    try:
        v = json.loads(t) if t else {}
    except json.JSONDecodeError as e:
        raise Stop(f'{path.parent.name}/{path.name} مكتوب بشكل خاطئ في السطر {e.lineno}. أصلحه.')
    if not isinstance(v, dict):
        raise Stop(f'{path.parent.name}/{path.name} يجب أن يكون خانات وقيماً بين {{ }}.')
    return v


def read_rows(path):
    """A table as rows, without the empty ones."""
    if not path.exists():
        return []
    raw = path.read_bytes()
    try:
        t = raw.decode('utf-8-sig')
    except UnicodeDecodeError:   # saved by Excel on an Arabic Windows
        t = raw.decode('cp1256', errors='replace')
    r = csv.DictReader(io.StringIO(t, newline=''))
    if path.name == 'facts.csv' and t.strip() and not {'claim', 'verdict'} <= {(n or '').strip() for n in r.fieldnames or []}:
        raise Stop(f'{path.parent.name}/facts.csv: السطر الأول يجب أن يكون claim,source,date,verdict,note')
    return [x for x in r if any((v or '').strip() for v in x.values() if isinstance(v, str))]


FACTS = ['claim', 'source', 'date', 'verdict', 'note', 'proof', 'until']   # proof: the sentence found in the source. until: the last day it stays true
JUDGED = ['صحيح', 'خاطئ', 'مضلل', 'بلا دليل']


def expired(r, day=None):
    """A price or an offer is true until a day. Read on the day it goes out, not the day it was checked."""
    u = (r.get('until') or '').strip()
    return bool(u) and u < (day or now()[:10])


def proven(r):
    return (r.get('verdict') or '').strip() == 'صحيح' and bool((r.get('proof') or '').strip()) and bool((r.get('source') or '').strip())


def going_out(d):
    """The day the work is meant to be seen, if it was written as a date and is still ahead."""
    m = re.search(r'\d{4}-\d\d-\d\d', str(read_json(d / 'post.json').get('when') or ''))
    return max(m[0], now()[:10]) if m else now()[:10]


def words_version(p, home=None):
    """Fingerprint of the words alone, before anything is made of them."""
    d = work_dir(p, home)
    if not (d / 'script.md').exists():
        return None
    post = read_json(d / 'post.json')
    t = '\n'.join([(d / 'script.md').read_text(encoding='utf-8-sig', errors='replace'), str(post.get('caption') or ''), str(post.get('on_phone') or '')])
    return 'words:' + hashlib.sha256(re.sub(r'\s+', ' ', t).strip().encode()).hexdigest()[:16]


def version(p, home=None):
    """Fingerprint of the finished files and the caption. Any change means: check, review and approve again."""
    d = work_dir(p, home)
    files = sorted(f for f in (d / 'out').rglob('*') if f.is_file()) if (d / 'out').exists() else []
    if not files:
        return None
    h = hashlib.sha256()
    for f in files + [x for x in [d / 'post.json'] if x.exists()]:
        h.update(f.relative_to(d).as_posix().encode())
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


def cold_look(con, p):
    """What the reviewer wrote before reading anything about this version. A verdict closes it: the next judge looks again."""
    r = one(con, "SELECT * FROM verdicts WHERE post_id=? AND kind IN ('saw', 'review') AND version=? ORDER BY id DESC LIMIT 1", p['id'], version(p))
    return r if r and r['kind'] == 'saw' else None


def form(kind, style):
    """The form and the way of telling, in the words the program counts. The Arabic name of a form is accepted."""
    kind = next((k for k, ar in KINDS.items() if kind == ar), kind)
    if kind and kind not in KINDS:
        raise Stop('نوع العمل واحد من: ' + '، '.join(f'{k} ({ar})' for k, ar in KINDS.items()))
    if style and style not in STYLES:
        raise Stop('طريقة الحكي واحدة من: ' + '، '.join(STYLES))
    return kind, style


def form_line(r):
    """How a work or an idea will be made, for people."""
    return (KINDS.get(r['kind'], 'النوع لم يُختر') + (f"، {r['style']}" if r['style'] else '')) if r['kind'] or r['style'] else 'النوع لم يُختر'


def need_idea(con, brand, i):
    r = one(con, 'SELECT * FROM ideas WHERE id=? AND brand=?', i, brand)
    if not r:
        raise Stop(f'لا توجد فكرة برقم {i} عند «{brand}».')
    return r


def idea_line(i):
    return f"- {i['id']}: {i['text']}{' [جريئة]' if i['bold'] else ''} [{form_line(i)}{'، لأن: ' + i['form_why'] if i['form_why'] else ''}] (من: {i['why']}" + (f". يرسلها: {i['send']}" if i['send'] else '') + ')'


def question_line(q):
    return f"- رقم {q['id']}، من {q['asker'] or '؟'}{'، لصاحب الوكالة' if q['to_owner'] else ''}، {q['at'][:10]}: {q['text']}"


DAYS = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']


def when(at):
    t = datetime.fromisoformat(at)
    return f'{DAYS[t.weekday()]} {t:%Y-%m-%d %H:%M}'


LATE = 3   # hours. Later than that, the moment it was chosen for has passed


def text(p, n=None):
    return p.read_text(encoding='utf-8-sig').strip() if p.exists() else ''
