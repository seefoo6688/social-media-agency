"""The maker's eyes: turns pages into images and measures them, and lays any finished file out so it can be judged.

python tools/shoot.py page.html [more.html] --kind carousel --out <work>/out      pages -> 01.jpg, 02.jpg..., measured, plus one sheet
python tools/shoot.py film.mp4 --kind reel --out <folder>                         a film -> moments, cuts, and what the app covers
python tools/shoot.py a.jpg b.jpg --out <folder>                                  finished images -> the sheet only

One HTML file is one image, or holds several: each element with data-page is an image.
Intended on purpose? data-ok="the reason" on the element: it is then reported, and does not stop the work.
It measures what can be measured. It does not know whether the picture is beautiful.
"""
import argparse, hashlib, io, json, re, subprocess, sys, tempfile
from pathlib import Path

SIZE = {'reel': (1080, 1920), 'story': (1080, 1920), 'video': (1920, 1080), 'carousel': (1080, 1350), 'image': (1080, 1350)}
APP = {'reel': (.14, .35, .06), 'story': (.14, .20, .06)}   # top, bottom, sides that the app draws over
FILM, PICTURE = {'.mp4', '.mov', '.webm'}, {'.png', '.jpg', '.jpeg', '.webp'}

TEXTS = r"""(root) => {
  const R = root.getBoundingClientRect(), out = [], AR = /[\u0620-\u064A\u066E-\u06D3]/, blocks = new Map();
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  let n, k = 0;
  while (n = w.nextNode()) {
    const t = n.textContent.replace(/\s+/g, ' ').trim(), el = n.parentElement;
    if (!t || !el || el.closest('script,style,title,noscript') || !el.checkVisibility({opacityProperty: true, visibilityProperty: true})) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    const rects = [...r.getClientRects()].filter(b => b.width > 1 && b.height > 1);
    if (!rects.length) continue;
    const cs = getComputedStyle(el), svg = el.closest('svg');
    let size = parseFloat(cs.fontSize);
    if (svg && el.getScreenCTM) { const m = el.getScreenCTM(); size *= Math.hypot(m.a, m.b); }
    let b = el; while (b !== root && b.parentElement && !svg && getComputedStyle(b).display.startsWith('inline')) b = b.parentElement;
    if (!blocks.has(b)) blocks.set(b, blocks.size);
    // the letters fill the middle of the line box: Arabic fonts carry tall empty space above and below
    const band = rects.map(q => { const c = q.top + q.height / 2, h = Math.min(q.height, size * 1.05); return [q.left - R.left, c - h / 2 - R.top, q.width, h]; });
    let cut = false;
    for (let a = el; a && a !== root.parentElement; a = a.parentElement) {
      const s = getComputedStyle(a); if (s.overflowX === 'visible' && s.overflowY === 'visible') continue;
      const q = a.getBoundingClientRect();
      if (band.some(([x, y, ww, h]) => x + R.left < q.left - 3 || x + R.left + ww > q.right + 3 || y + R.top < q.top - 3 || y + R.top + h > q.bottom + 3)) cut = true;
    }
    el.setAttribute('data-shoot', k);
    out.push({i: k++, text: t.slice(0, 60), arabic: AR.test(t), lone: AR.test(t) && [...t.replace(/[\u064B-\u065F]/g, '')].length === 1 && cs.display !== 'inline',
      size, spacing: parseFloat(cs.letterSpacing) || 0, rtl: cs.direction === 'rtl', family: cs.fontFamily.split(',')[0].replace(/["']/g, '').trim(),
      block: blocks.get(b), band, cut, ok: (el.closest('[data-ok]') || {dataset: {}}).dataset.ok || ''});
  }
  return {w: R.width, h: R.height, x: R.left + scrollX, y: R.top + scrollY, texts: out, canvas: !!root.querySelector('canvas'),
    dead: [...root.querySelectorAll('img')].filter(i => !i.complete || !i.naturalWidth).map(i => i.getAttribute('src') || '؟')};
}"""
# three pictures of the same page: as it is, without its letters, and only its letters
NO_INK = "*{color:transparent!important;-webkit-text-fill-color:transparent!important;-webkit-text-stroke-color:transparent!important;caret-color:transparent!important}svg text,svg tspan{fill:transparent!important;stroke:transparent!important}[data-shoot-clip]{background:none!important}"
ONLY_INK = "html,body{background:#fff!important}*,*::before,*::after{background:transparent!important;border-color:transparent!important;box-shadow:none!important;text-shadow:none!important;color:#000!important;-webkit-text-fill-color:#000!important;filter:none!important;opacity:1!important;mix-blend-mode:normal!important;backdrop-filter:none!important;mask:none!important}img,canvas,video,picture{visibility:hidden!important}svg *:not(text):not(tspan):not(g){fill:none!important;stroke:none!important}svg text,svg tspan{fill:#000!important}"


def light(a):
    import numpy as np
    c = a.astype('float32') / 255
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return c @ np.array([.2126, .7152, .0722], 'float32')


def readable(shown, bare, ink, t, scale=1):
    """How far the letters stand from what is really behind them, at their weakest tenth. None: no letters found there."""
    import numpy as np
    got = []
    for x, y, w, h in t['band']:
        s = np.s_[max(0, int(y)):int(y + h) + 1, max(0, int(x)):int(x + w) + 1]
        m = ink[s].max(axis=2) < 70
        if m.any():
            a, b = light(shown[s][m]), light(bare[s][m])
            got.append((np.maximum(a, b) + .05) / (np.minimum(a, b) + .05))
    return float(np.percentile(np.concatenate(got), 10)) if got else None


def judge(m, shown, bare, ink, fonts, kind, first):
    """-> what stops, what deserves a look."""
    W, H, stop, look = m['w'], m['h'], [], []
    unit = W / 1080 if kind != 'video' else H / 1080

    def say(level, t, what):
        (look if t['ok'] else level).append(f"«{t['text']}»: {what}" + (f" (مقصود: {t['ok']})" if t['ok'] else ''))

    for i, t in enumerate(m['texts']):
        near = m['texts'][i + 1] if i + 1 < len(m['texts']) else None
        if t['arabic'] and abs(t['spacing']) > .01:
            say(stop, t, 'letter-spacing على كلام عربي يفصل حروفه. اجعله 0.')
        if t['lone'] and near and near['lone']:
            say(stop, t, 'كل حرف في عنصر وحده، فتنفصل الحروف. حرّك الكلمة كاملة.')
        if t['arabic'] and not t['rtl']:
            say(look, t, 'اتجاهه ليس rtl، فقد تقع النقطة والأرقام في غير مكانها.')
        out = any(x < -2 or y < -2 or x + w > W + 2 or y + h > H + 2 for x, y, w, h in t['band'])
        if out or t['cut']:
            say(stop, t, 'خارج الصورة.' if out else 'مقطوع بحافة صندوقه.')
        c = None if out else readable(shown, bare, ink, t)
        big = t['size'] >= 60 * unit
        if c is not None and c < 1.2:
            say(stop, t, 'لا يظهر: مغطى، أو بلون ما خلفه.')
        elif c is not None and c < (3 if big else 4.5):
            say(stop if c < 2.5 else look, t, f"تباينه مع ما خلفه {c:.1f}، والمطلوب {'3' if big else '4.5'}.")
        if t['size'] < 28 * unit:
            say(look, t, f"حجمه {t['size']:.0f}، وأقل من {28 * unit:.0f} يصعب على الهاتف.")
        if kind in APP and not out:
            top, bottom, side = APP[kind]
            if any(y < H * top or y + h > H * (1 - bottom) or x < W * side - 1 or x + w > W * (1 - side) + 1 for x, y, w, h in t['band']):
                say(look, t, 'تحت أزرار التطبيق أو كلامه.')
        elif kind in ('carousel', 'image') and first and any(x < W * .035 or x + w > W * .965 for x, y, w, h in t['band']) and not out:
            say(look, t, 'قريب من الطرف، ويُقص في صفحة الحساب.')
        for f in fonts.get(t['i'], []):
            if t['arabic'] and not f['isCustomFont']:
                say(look, t, f"رُسم بخط الجهاز ({f['familyName']}) لا بملف خط من المشروع. المطلوب: {t['family']}.")
                break
        for o in m['texts'][i + 1:]:
            if o['block'] == t['block']:
                continue
            for x, y, w, h in t['band']:
                if any(min(x + w, a + c2) - max(x, a) > 4 and min(y + h, b + d) - max(y, b) > .22 * min(h, d) for a, b, c2, d in o['band']):
                    say(stop, t if t['ok'] else o, f"يتداخل مع «{(o if not t['ok'] else t)['text'] if t['ok'] else t['text']}».")
                    break
    stop += [f'صورة لم تُفتح: {s}' for s in m['dead']]
    if m['canvas']:
        look.append('فيها canvas: الكلام المرسوم داخله لا يُقاس، فانظر إليه بنفسك.')
    return list(dict.fromkeys(stop)), list(dict.fromkeys(look))


def pages(files, out, kind, size, png=False):
    """HTML -> images. Gives [(image, stops, looks)]."""
    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright
    done, n = [], 0
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=['--allow-file-access-from-files', '--force-color-profile=srgb'])
        for f in files:
            page = b.new_page(viewport={'width': size[0], 'height': size[1]})
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e).split('\n')[0][:160]))
            page.goto(f.resolve().as_uri(), wait_until='load', timeout=30000)
            page.evaluate("document.fonts.ready.then(() => Promise.race([Promise.resolve(window.ready), new Promise(r => setTimeout(r, 15000))]))")   # a page that draws itself sets window.ready to a promise
            page.wait_for_timeout(250)
            page.evaluate("document.querySelectorAll('*').forEach(e => { if (getComputedStyle(e).webkitBackgroundClip === 'text') e.setAttribute('data-shoot-clip', '') })")
            roots = page.query_selector_all('[data-page]') or [page.query_selector('body')]
            whole = not page.query_selector('[data-page]')
            cdp = page.context.new_cdp_session(page)
            cdp.send('DOM.enable'); cdp.send('CSS.enable')
            for root in roots:
                m, n = root.evaluate(TEXTS), n + 1
                if whole:
                    m |= {'w': size[0], 'h': size[1]}
                box = {'x': 0 if whole else m['x'], 'y': 0 if whole else m['y'], 'width': size[0], 'height': size[1]}

                def snap(css=''):
                    tag = page.add_style_tag(content=css) if css else None
                    a = Image.open(io.BytesIO(page.screenshot(clip=box, full_page=not whole, animations='disabled'))).convert('RGB')
                    if tag:
                        tag.evaluate('e => e.remove()')
                    return a
                img = snap()
                bare, ink = snap(NO_INK), snap(ONLY_INK)
                fonts = {}
                top = cdp.send('DOM.getDocument', {'depth': 0})['root']['nodeId']
                for t in m['texts']:
                    node = cdp.send('DOM.querySelector', {'nodeId': top, 'selector': f"[data-shoot=\"{t['i']}\"]"})['nodeId']
                    fonts[t['i']] = cdp.send('CSS.getPlatformFontsForNode', {'nodeId': node})['fonts'] if node else []
                root.evaluate("r => r.querySelectorAll('[data-shoot]').forEach(e => e.removeAttribute('data-shoot'))")
                stop, look = judge(m, *(np.asarray(i) for i in (img, bare, ink)), fonts, kind, n == 1)
                if not whole and (abs(m['w'] - size[0]) > 1 or abs(m['h'] - size[1]) > 1):
                    stop.append(f"مقاس الصفحة {m['w']:.0f}×{m['h']:.0f}، والمطلوب {size[0]}×{size[1]}.")
                stop += [f'خطأ في الصفحة: {e}' for e in errors]
                name = f.stem if whole and out.name == 'directions' else f'{n:02d}' if len(files) * len(roots) > 1 else re.sub(r'\W+', '-', f.stem).strip('-') or '01'   # a sample is known by its card's name
                p = out / f"{name}.{'png' if png else 'jpg'}"
                img.save(p, **({} if png else {'quality': 95, 'subsampling': 0}))
                done.append((p, stop, look))
            page.close()
        b.close()
    return done


def sheet(images, to, joined=False):
    """At the size of a phone, then grey and blurred: what a passer-by sees."""
    from PIL import Image, ImageFilter
    ims = []
    for f in images:
        try:
            ims.append(Image.open(f).convert('RGB'))
        except OSError:   # a broken file is reported by check, not here
            pass
    if not ims:
        return None
    w, gap, per = 360, 0 if joined else 14, 5
    small = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in ims]
    far = [i.convert('L').filter(ImageFilter.GaussianBlur(7)).convert('RGB').resize((w // 2, i.height // 2)) for i in small]
    lines = [r[k:k + per] for r in (small, far) for k in range(0, len(r), per)]
    all_ = Image.new('RGB', (max(sum(i.width + gap for i in l) for l in lines) + 28, sum(max(i.height for i in l) + 18 for l in lines) + 18), '#8a8a8a')
    y = 18
    for l in lines:
        x = 14
        for i in l:
            all_.paste(i, (x, y)); x += i.width + gap
        y += max(i.height for i in l) + 18
    all_.save(to, quality=90)
    return to


def film(f, to, kind='reel', name=None):
    """A film -> its moments with their second, both sides of each cut, and the part the app covers. -> (pictures, facts)"""
    from PIL import Image, ImageDraw, ImageFont
    to.mkdir(parents=True, exist_ok=True)
    run = lambda *a: subprocess.run([str(x) for x in a], capture_output=True, text=True, encoding='utf-8', errors='replace')
    info = json.loads(run('ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', f).stdout or '{}')
    if not info.get('streams'):
        return [], {}
    dur, W, H = float(info['format']['duration']), info['streams'][0]['width'], info['streams'][0]['height']
    cuts = [round(float(x), 2) for x in re.findall(r'pts_time:([\d.]+)', run('ffmpeg', '-hide_banner', '-nostats', '-i', f, '-vf', "scale=320:-2,select='gt(scene,0.28)',showinfo", '-an', '-f', 'null', '-').stderr)]
    font = ImageFont.load_default(22)
    w = 300 if H > W else 480
    with tempfile.TemporaryDirectory() as tmp:
        def at(ts):
            """Several moments with one decode each, opened near the moment: fast even in a long film."""
            jobs = []
            for k, t in enumerate(ts):
                p = Path(tmp) / f'{len(list(Path(tmp).iterdir()))}-{k}-{t:.3f}.png'
                jobs.append((t, p, subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, min(t, dur - .05)):.3f}', '-i', str(f), '-frames:v', '1', '-vf', f'scale={w}:-2', str(p)])))
                if len(jobs) % 8 == 0:
                    jobs[-1][2].wait()
            got = []
            for t, p, j in jobs:
                j.wait()
                if p.exists():
                    i = Image.open(p).convert('RGB'); i.load(); got.append((t, i))
            return got

        def lay(frames, per, file, mark=True):
            h = frames[0][1].height + (30 if mark else 0)
            s = Image.new('RGB', (per * (w + 8) + 8, -(-len(frames) // per) * (h + 8) + 8), 'white')
            d = ImageDraw.Draw(s)
            for k, (t, i) in enumerate(frames):
                x, y = 8 + k % per * (w + 8), 8 + k // per * (h + 8)
                s.paste(i, (x, y))
                if mark:
                    d.text((x + 4, y + i.height + 3), f'{t:.2f}s', fill='black', font=font)
            s.save(file, quality=88)
            return file
        name, made = name or f.stem, []
        count = min(18, max(6, int(dur) + 1))
        made.append(lay(at([0] + [dur * k / (count - 1) for k in range(1, count)]), 6, to / f'{name}-لقطات.jpg'))
        if cuts:
            made.append(lay(at([t for c in cuts[:12] for t in (max(0, c - .12), c + .02, c + .2)]), 6, to / f'{name}-قطعات.jpg'))
        if kind in APP:
            top, bottom, side = APP[kind]
            under = at([0, dur * .25, dur * .5, dur * .75, dur - .1])
            for _, i in under:
                d = ImageDraw.Draw(i, 'RGBA')
                for box in ((0, 0, i.width, i.height * top), (0, i.height * (1 - bottom), i.width, i.height), (0, i.height * top, i.width * side, i.height * (1 - bottom)), (i.width * (1 - side), i.height * top, i.width, i.height * (1 - bottom))):
                    d.rectangle(box, fill=(255, 0, 90, 90))
            made.append(lay(under, 5, to / f'{name}-تحت أزرار التطبيق.jpg'))
    return made, {'duration': dur, 'cuts': cuts}


def sha(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('files', nargs='+', type=Path); a.add_argument('--out', type=Path, required=True); a.add_argument('--kind', choices=list(SIZE), default='image')
    a.add_argument('--size', help='1080x1440'); a.add_argument('--png', action='store_true')
    a = a.parse_args(argv)
    if gone := [f for f in a.files if not f.is_file()]:
        sys.exit(f'لا يوجد ملف: {gone[0]}')
    size = tuple(int(x) for x in re.split(r'[x×]', a.size)) if a.size else SIZE[a.kind]
    aside = a.out.parent / 'review' if a.out.name in ('out', 'directions') else a.out   # those two hold only what others will see
    aside.mkdir(parents=True, exist_ok=True)
    html = [f for f in a.files if f.suffix.lower() in ('.html', '.htm')]
    pics, bad, open_ = [f for f in a.files if f.suffix.lower() in PICTURE], False, []
    if html:
        done = pages(html, a.out, a.kind, size, a.png)
        kept = aside / 'measure.json'
        old = json.loads(kept.read_text(encoding='utf-8')) if kept.exists() else {}
        kept.write_text(json.dumps(old | {sha(p): {'file': p.name, 'stop': s} for p, s, _ in done}, ensure_ascii=False, indent=1), encoding='utf-8')
        for p, stop, look in done:
            print(f"{p.as_posix()}: {'سليم بالقياس' if not stop + look else ''}")
            print('\n'.join([f'  يوقف: {x}' for x in stop] + [f'  للنظر: {x}' for x in look]), end='\n' if stop + look else '')
            bad |= bool(stop)
        pics += [p for p, _, _ in done]
    if pics:
        open_ += filter(None, [sheet(pics, aside / 'بحجم الهاتف.jpg', a.kind == 'carousel')])
    for f in (f for f in a.files if f.suffix.lower() in FILM):
        made, facts = film(f, aside, a.kind)
        open_ += made
        if facts:
            print(f"{f.name}: {facts['duration']:.1f} ثانية، القطعات: {'، '.join(map(str, facts['cuts'])) or 'لا شيء'}")
    print('افتحها وانظر:', '، '.join(p.as_posix() for p in open_))
    sys.exit(2 if bad else 0)


if __name__ == '__main__':
    main()
