"""A photographic picture from OpenAI's image model, through the owner's own Pi (their server, their key; we never see it).
python tools/picture.py --prompt "..." --out <work>/project/assets/x.png [--size 1024x1536] [--from photo.png ...] [--cut] [--model gpt-image-2.6-sunburst]
python tools/picture.py --split sheet.png --out <folder>      every separate thing on a transparent sheet becomes its own trimmed file: 1.png, 2.png... row by row
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).parent
CLI = Path(os.environ.get('APPDATA', '')) / 'npm/node_modules/@earendil-works/pi-coding-agent/dist/bundle/cli.js'


def split(sheet, out):
    import numpy as np
    from PIL import Image
    from scipy import ndimage as N
    im = Image.open(sheet)
    if im.mode != 'RGBA':
        sys.exit('هذه الورقة بلا خلفية شفافة: اصنعها مع --cut.')
    a = np.asarray(im)[..., 3] > 25
    lab, n = N.label(N.binary_dilation(a, iterations=4))
    size = N.sum(a, lab, range(1, n + 1))
    box = [(b, i + 1) for i, b in enumerate(N.find_objects(lab)) if size[i] > a.size / 4000]   # smaller is dust
    box.sort(key=lambda x: x[0][0].start)
    rows = []   # things whose heights overlap stand in one row
    for b in box:
        if rows and b[0][0].start < rows[-1][0]:
            rows[-1][1].append(b)
        else:
            rows.append([(b[0][0].start + b[0][0].stop) / 2, [b]])
    out.mkdir(parents=True, exist_ok=True)
    px, k = np.asarray(im), 0
    for _, row in rows:
        for b, i in sorted(row, key=lambda x: x[0][1].start):
            k += 1
            one = px[b].copy(); one[..., 3] = np.where(lab[b] == i, one[..., 3], 0)
            Image.fromarray(one).save(out / f'{k}.png')
            print(f'{k}.png  {one.shape[1]}x{one.shape[0]}')


def light(files, d):
    """Heavy references are sent as fine JPEGs of the same size: three full PNGs at once broke the line. Transparent ones stay."""
    from PIL import Image
    out = []
    for i, f in enumerate(files):
        if f.stat().st_size > 1_000_000:
            im = Image.open(f)
            if 'A' not in im.getbands():
                f = Path(d) / f'{i}.jpg'
                im.convert('RGB').save(f, quality=94, subsampling=0)
        out.append(str(f.resolve()))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--prompt'); p.add_argument('--split', type=Path, help='ورقة أشياء شفافة نفصلها'); p.add_argument('--out', required=True, type=Path)
    p.add_argument('--size', default='1024x1536', help='1024x1280 بوست، 1024x1536 طولي، 1536x1024 عرضي، 1024x1024 مربع')
    p.add_argument('--from', dest='source', nargs='*', default=[], type=Path, help='صور حقيقية نبني عليها')
    p.add_argument('--cut', action='store_true', help='خلفية شفافة')
    p.add_argument('--model', default='gpt-image-2.6-sunburst'); p.add_argument('--quality', default='high')
    a = p.parse_args()
    if a.split:
        return split(a.split, a.out)
    if not a.prompt:
        p.error('--prompt')
    if not CLI.exists():
        sys.exit('برنامج Pi غير موجود على هذا الجهاز.')
    if gone := [str(f) for f in a.source if not f.is_file()]:
        sys.exit('صورة غير موجودة: ' + '، '.join(gone))
    if a.out.exists():
        sys.exit(f'الملف موجود: {a.out}. اختر اسماً آخر، حتى لا تضيع نسخة.')
    a.out.parent.mkdir(parents=True, exist_ok=True)
    t = time.time()
    with tempfile.TemporaryDirectory() as d:
        job, res = Path(d) / 'job.json', Path(d) / 'result.json'
        job.write_text(json.dumps({'prompt': a.prompt, 'model': a.model, 'size': a.size, 'quality': a.quality, 'cut': a.cut, 'out': str(a.out.resolve()), 'from': light(a.source, d), 'result': str(res)}, ensure_ascii=False), encoding='utf-8')
        try:
            subprocess.run([shutil.which('node') or 'node', str(CLI), '-p', '--no-session', '-e', str(HERE / 'picture.ts'), 'x'], cwd=d, stdin=subprocess.DEVNULL, capture_output=True, timeout=300, env={**os.environ, 'PICTURE_JOB': str(job)})
        except subprocess.TimeoutExpired:
            sys.exit('لم يصل جواب خلال 5 دقائق. قد تكون الصورة صُنعت عند الخادم: لا تكرر فوراً.')
        r = json.loads(res.read_text(encoding='utf-8')) if res.exists() else {'error': 'Pi لم يشغّل الأداة'}
    if r.get('error'):
        sys.exit('لم تُصنع الصورة: ' + r['error'])
    print(f'{a.out.as_posix()}  ({time.time() - t:.0f} ثانية)  اكتبها في media.csv: المصدر OpenAI {a.model}، واملأ وسم الذكاء في post.json إذا بدت حقيقية.')


if __name__ == '__main__':
    main()
