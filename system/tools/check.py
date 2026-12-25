"""The machine half of the check before publishing. It finds technical faults and missing papers.
It says nothing about meaning or taste: the reviewer and the owner judge those with their eyes.
"""
import hashlib, json, re, subprocess
from pathlib import Path

import core
import shoot
from core import read_json, read_rows as rows

VIDEO, IMAGE, AUDIO = {'.mp4', '.mov', '.webm'}, {'.png', '.jpg', '.jpeg', '.webp'}, {'.wav', '.mp3', '.ogg', '.m4a', '.flac', '.aac'}
SHAPES = {'reel': [(1080, 1920)], 'story': [(1080, 1920)], 'video': [(1920, 1080), (1080, 1920)], 'carousel': [(1080, 1350), (1080, 1440), (1080, 1080)], 'image': [(1080, 1350), (1080, 1440), (1080, 1080)]}


def sh(*a):
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.stdout + r.stderr


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def front(f):
    """Is the index of the film before the film? Instagram asks for it. Reads only the names of the boxes."""
    with open(f, 'rb') as h:
        while len(b := h.read(8)) == 8:
            n, name = int.from_bytes(b[:4], 'big'), b[4:]
            if name in (b'moov', b'mdat'):
                return name == b'moov'
            if n == 1:
                n = int.from_bytes(h.read(8), 'big') - 8
            if n < 8:
                return True
            h.seek(n - 8, 1)
    return True


def meta(f, info, v, dur, stop):
    """What Instagram accepts for reels and stories (its publishing page, read December 2026)."""
    n = f.name
    a = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    top, low = (int(x) for x in v.get('avg_frame_rate', '30/1').split('/'))
    fps = top / low if low else 30
    if v['codec_name'] not in ('h264', 'hevc') or not v.get('pix_fmt', 'yuv420p').startswith(('yuv420p', 'yuvj420p')) or (a and a['codec_name'] != 'aac') or (a and int(a.get('sample_rate', 48000)) > 48000):
        stop.append(f"{n}: ترميز لا يقبله إنستغرام ({v['codec_name']}، {v.get('pix_fmt')}{'، ' + a['codec_name'] + ' ' + str(a.get('sample_rate')) if a else ''}). المطلوب: h264 و yuv420p و aac حتى 48000.")
    if not 22.9 <= fps <= 60.1:
        stop.append(f'{n}: {fps:.0f} صورة في الثانية، والمسموح من 23 إلى 60.')
    if dur < 3:
        stop.append(f'{n}: طوله {dur:.1f} ثانية، وأقل المسموح 3.')
    if f.stat().st_size > 300e6:
        stop.append(f'{n}: أكبر من 300 ميغابايت.')
    if f.suffix.lower() in ('.mp4', '.mov') and not front(f):
        stop.append(f'{n}: فهرس الفيديو في آخره. أعد لفه: ffmpeg -i in.mp4 -c copy -movflags +faststart out.mp4')


def empty(f, black):
    """Moments where the whole screen is one colour. Black ones are found elsewhere; a cream or green one is just as empty."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-vf', 'fps=5,scale=36:36', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    n, flat = 36 * 36 * 3, []
    for i in range(len(r) // n):
        x = r[i * n:(i + 1) * n]
        flat.append(all(max(c) - min(c) <= 10 for c in (x[0::3], x[1::3], x[2::3])) and not any(a <= i / 5 <= a + b for a, b in black))
    out, start = [], None
    for i, on in enumerate(flat + [False]):
        if on and start is None:
            start = i
        elif not on and start is not None:
            if i - start >= 3:
                out.append((start / 5, (i - start) / 5))
            start = None
    return out


def video(f, kind, stop, look, review):
    info = json.loads(re.search(r'\{.*\}', sh('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f), re.S)[0])
    vs = [s for s in info.get('streams', []) if s['codec_type'] == 'video']
    if not vs:
        stop.append(f'{f.name}: الملف لا يفتح كفيديو.')
        return
    size, dur = (vs[0]['width'], vs[0]['height']), float(info['format']['duration'])
    if size not in SHAPES[kind]:
        stop.append(f'{f.name}: المقاس {size[0]}×{size[1]}، والمطلوب {SHAPES[kind][0][0]}×{SHAPES[kind][0][1]}.')
    if kind == 'story' and dur > 60.5:
        stop.append(f'{f.name}: طوله {dur:.0f} ثانية، والستوري حتى 60 ثانية. قسّمه إلى لوحات.')
    if kind == 'reel' and dur > 180:
        look.append(f'{f.name}: أطول من 3 دقائق، فلا يصل غالباً إلى ناس جدد.')
    if kind in ('reel', 'story'):
        meta(f, info, vs[0], dur, stop)
    if not any(s['codec_type'] == 'audio' for s in info['streams']):
        (look if kind == 'story' else stop).append(f'{f.name}: بلا صوت.')
    else:
        t = sh('ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true,silencedetect=n=-50dB:d=2', '-vn', '-f', 'null', '-')
        i, pk = re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', t), re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', t)
        if i and i[-1] in ('-inf', '-70.0'):
            stop.append(f'{f.name}: الصوت موجود لكنه صامت.')
        elif i and not -16.5 <= float(i[-1]) <= -12:
            look.append(f'{f.name}: مستوى الصوت {i[-1]} LUFS، وهدفنا ‎-14.')
        if pk and pk[-1] != '-inf' and float(pk[-1]) > -0.5:
            look.append(f'{f.name}: قمة الصوت {pk[-1]}، قد يتشوش.')
        small = re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', sh('ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'highpass=f=250,highpass=f=250,ebur128', '-vn', '-f', 'null', '-'))
        if i and small and '-inf' not in (i[-1], small[-1]) and float(i[-1]) > -60 and float(i[-1]) - float(small[-1]) > 8:
            look.append(f'{f.name}: أغلب الصوت غليظ جداً، فيضيع في سماعة الهاتف (ينخفض {float(i[-1]) - float(small[-1]):.0f} درجات بدونه).')
        if 'silence_start' in t:
            look.append(f"{f.name}: صمت طويل عند الثانية {re.search(r'silence_start: ([\d.]+)', t)[1]}. مقصود؟")
    t = sh('ffmpeg', '-hide_banner', '-nostats', '-i', f, '-vf', 'blackdetect=d=0.4:pix_th=0.06,freezedetect=n=-60dB:d=2.5', '-an', '-f', 'null', '-')
    black = [(float(s), float(d)) for s, d in re.findall(r'black_start:([\d.]+).*?black_duration:([\d.]+)', t)]
    for s, d in empty(f, black):
        look.append(f'{f.name}: شاشة فارغة بلون واحد عند الثانية {s:.1f} مدتها {d:.1f}. مقصودة؟')
    for s, d in black:
        stop.append(f'{f.name}: لقطة سوداء عند الثانية {float(s):.1f} مدتها {float(d):.1f}.')
    for s in re.findall(r'freeze_start: ([\d.]+)', t):
        look.append(f'{f.name}: الصورة ثابتة منذ الثانية {float(s):.1f}. مقصود؟')
    c = re.findall(r'crop=(\d+):(\d+)', sh('ffmpeg', '-hide_banner', '-nostats', '-i', f, '-vf', 'fps=2,cropdetect=limit=16:round=2', '-an', '-f', 'null', '-'))
    if c and (int(c[-1][0]) < size[0] * .97 or int(c[-1][1]) < size[1] * .97):
        look.append(f'{f.name}: قد يكون حوله إطار أسود.')
    return shoot.film(f, review, kind)[0]


def run(home, p, d):
    stop, look, sheet = [], [], []
    if p['kind'] not in SHAPES:
        return {'stop': ['نوع العمل لم يُختر بعد: work form.'], 'look': []}
    files = sorted(f for f in (d / 'out').rglob('*') if f.is_file()) if (d / 'out').exists() else []
    if not files:
        return {'stop': ['لا يوجد ملف نهائي في مجلد out.'], 'look': []}
    vids, imgs = [f for f in files if f.suffix.lower() in VIDEO], [f for f in files if f.suffix.lower() in IMAGE]
    for f in files:
        if f not in vids + imgs:
            look.append(f'ملف غريب في out: {f.name}')
    if p['kind'] in ('reel', 'video') and not vids:
        stop.append('هذا فيديو، ولا يوجد فيديو في out.')
    for f in vids:
        sheet += video(f, p['kind'], stop, look, d / 'review') or []
    sizes, measured = set(), read_json(d / 'review' / 'measure.json')
    pages = [f for f in (d / 'project').rglob('*.html') if 'node_modules' not in f.parts] if (d / 'project').exists() else []
    for f in imgs:
        m = re.search(r'(\d+)x(\d+)', sh('magick', 'identify', '-format', '%wx%h', f))
        if not m:
            stop.append(f'{f.name}: الصورة لا تفتح.')
            continue
        sizes.add((int(m[1]), int(m[2])))
        if not vids and (int(m[1]), int(m[2])) not in SHAPES[p['kind']]:
            stop.append(f'{f.name}: المقاس {m[0]} غير مناسب.')
        if f.stat().st_size > 8e6:
            look.append(f'{f.name}: أكبر من 8 ميغابايت، ولا يقبلها النشر الآلي.')
        if (got := measured.get(sha(f))):
            stop += [f'{f.name}: {x}' for x in got['stop']]
        elif pages and not vids:
            look.append(f'{f.name}: لم تخرج من shoot.py، فلم يُقس كلامها (تداخل، قطع، حروف مفصولة، تباين).')
    if len(sizes) > 1 and not vids:
        stop.append('الصور ليست بمقاس واحد.')
    if p['kind'] == 'carousel' and not 2 <= len(imgs + vids) <= 20:
        stop.append('الكاروسيل من 2 إلى 20 صورة.')
    script = (d / 'script.md').read_text(encoding='utf-8-sig') if (d / 'script.md').exists() else ''
    planned = {int(x) for x in re.findall(r'^\|\s*(\d+)\s*\|', script, re.M)}   # the first cell of the script's table is the image's number
    if p['kind'] in ('carousel', 'story') and planned and len(planned) != len(imgs + vids):
        stop.append(f'في النص {len(planned)} صور، وفي out {len(imgs + vids)}. ما الناقص أو الزائد؟')
    if p['kind'] == 'image' and len(imgs + vids) != 1:
        stop.append(f'نوع العمل صورة واحدة، وفي out {len(imgs + vids)} ملفات. إذا احتاجت الفكرة أكثر من صورة فهي كاروسيل (work form).')
    number = lambda f: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', f.stem)]
    if p['kind'] in ('carousel', 'story') and [f.name for f in sorted(imgs + vids, key=lambda f: f.name)] != [f.name for f in sorted(imgs + vids, key=lambda f: str([str(x).zfill(6) for x in number(f)]))]:
        stop.append('ترتيب الملفات سيختلط لأن 10 تأتي قبل 2. رقّمها 01، 02، 03.')
    if imgs and not vids:
        (d / 'review').mkdir(exist_ok=True)
        sheet += filter(None, [shoot.sheet(imgs, d / 'review' / 'بحجم الهاتف.jpg', p['kind'] == 'carousel')])

    post = read_json(d / 'post.json')
    if p['kind'] == 'story' and not str(post.get('on_phone') or '').strip():
        look.append('ستوري بلا شيء يضاف من الهاتف (on_phone). هل هو بلا تصويت أو سؤال أو رابط عن قصد؟')
    if p['kind'] != 'story' and not (post.get('caption') or '').strip():
        stop.append('لا يوجد نص للمنشور في post.json.')
    if len(post.get('hashtags') or []) > 5:
        look.append('أكثر من 5 هاشتاقات.')
    real = post.get('looks_real_and_made_by_ai')
    if real is None:
        stop.append('لم نجب في post.json: هل فيه شيء مصنوع بالذكاء ويبدو حقيقياً؟')
    elif real and not post.get('ai_label'):
        stop.append('فيه شيء مصنوع بالذكاء ويبدو حقيقياً، وبلا وسم الذكاء الاصطناعي.')

    for r in rows(d / 'facts.csv'):
        if (r.get('verdict') or '').strip() != 'صحيح':
            stop.append(f"معلومة لم تثبت: «{(r.get('claim') or '')[:80]}» ({(r.get('verdict') or 'بلا حكم').strip()})")
        elif not core.proven(r):
            stop.append(f"معلومة بلا مصدر، أو بلا الجملة التي تثبتها منه: «{(r.get('claim') or '')[:80]}»")
        elif core.expired(r, core.going_out(d)):
            stop.append(f"انتهى وقت صحتها: «{(r.get('claim') or '')[:80]}» (حتى {r['until']})")
    if not rows(d / 'facts.csv'):
        look.append('جدول الحقائق فارغ. هل العمل بلا أي معلومة أو رقم أو وعد؟')

    known = {Path(r['file']).name: r for r in rows(home / 'sounds' / 'licenses.csv')} | {Path(r['file']).name: r for r in rows(d / 'media.csv')}
    for r in rows(d / 'media.csv'):
        if re.search(r'eleven', ' '.join(str(v) for v in r.values()), re.I) and not re.search(r'مدفوع|paid', r.get('licence') or '', re.I):
            stop.append(f"{r['file']}: صوت ElevenLabs بلا خطة مدفوعة. المجاني للعينات فقط، ولا يُنشر لبراند.")
    proj = d / 'project'
    if proj.exists():
        for f in proj.rglob('*'):
            if 'node_modules' in f.parts or not f.is_file():
                continue
            if f.suffix.lower() in AUDIO or (f.suffix.lower() in IMAGE and 'assets' in f.parts):
                if not (known.get(f.name, {}).get('licence') or '').strip():
                    stop.append(f'{f.name}: بلا رخصة أو مصدر مكتوب في media.csv.')
    if vids and not rows(d / 'media.csv') and not (proj.exists() and any(f.suffix.lower() in AUDIO for f in proj.rglob('*'))) and any('Audio:' in sh('ffmpeg', '-hide_banner', '-i', f) for f in vids):
        look.append('في الفيديو صوت، ولا يوجد أي مصدر أو رخصة مكتوبة له في media.csv.')
    logos = [f for f in (home / 'brands' / p['brand'] / 'assets').glob('logo*') if f.is_file()]
    for f in logos:
        if f.suffix.lower() in IMAGE and sh('magick', 'identify', '-format', '%k', f).strip() == '1':
            stop.append(f'اللوغو المعتمد نفسه فارغ: {f.name}. اطلبه من صاحب البراند مرة أخرى.')
    true_logos = {sha(f) for f in logos}
    for f in (proj.rglob('*logo*') if proj.exists() else []):
        if f.is_file() and 'node_modules' not in f.parts and sha(f) not in true_logos:
            stop.append(f'{f.name}: ليس اللوغو المعتمد كما هو.')
    return {'stop': stop, 'look': look, 'sheet': '، '.join(f.as_posix() for f in sheet)}
