"""Are the sides of a sheet really one object? Measures what the eye forgives and a 3D build does not.
python tools/views.py <sheet.png> [--names front,left,back,right] [--out <folder>]     sheet on white or transparent; each side is saved cut out, same height, same baseline
Stops (exit 1) on a side that differs, and says which one and how: only that side is made again, with the good ones as --from.
"""
import argparse, sys
from pathlib import Path


def sides(sheet, n):
    import numpy as np
    from PIL import Image
    from scipy import ndimage as N
    a = np.asarray(Image.open(sheet).convert('RGBA')).copy()
    if a[..., 3].min() > 250:   # white ground: only the white that touches the edge is ground
        lab, _ = N.label((a[..., :3].min(2) > 238))
        edge = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
        a[..., 3] = np.where(np.isin(lab, [i for i in edge if i]), 0, 255)
    m = a[..., 3] > 128
    lab, k = N.label(N.binary_dilation(m, iterations=3))
    big = sorted(range(1, k + 1), key=lambda i: -int((m & (lab == i)).sum()))[:n]
    out = []
    for i in big:
        s = m & (lab == i); y, x = np.where(s)
        px = a[y.min():y.max() + 1, x.min():x.max() + 1].copy(); px[..., 3] = np.where(s[y.min():y.max() + 1, x.min():x.max() + 1], px[..., 3], 0)
        out.append((x.min(), y.min(), px))
    return [(t, p) for _, t, p in sorted(out, key=lambda v: v[0])]


def rows(p, k=100):
    """Width of the outline and mean colour in each hundredth of the height."""
    import numpy as np
    h = p.shape[0]; w, c = [], []
    for i in range(k):
        b = p[i * h // k:(i + 1) * h // k]; s = b[..., 3] > 128
        w.append(s.sum(1).mean() / h); c.append(b[s][:, :3].mean(0) if s.any() else [0, 0, 0])
    return np.array(w), np.array(c, float)


def shift(a, b, most=8):
    """How far b's bands of colour sit above or below a's, in hundredths of the height."""
    import numpy as np
    def d(s):
        x, y = (a[s:], b[:len(b) - s]) if s >= 0 else (a[:s], b[-s:])
        return np.abs(x - y).mean()
    return min(range(-most, most + 1), key=lambda s: (d(s), abs(s)))


def judge(sheet, names):
    import numpy as np
    v = sides(sheet, len(names)); bad = []
    if len(v) != len(names):
        return v, [f'وجدت {len(v)} جهات بدل {len(names)}']
    h = np.array([p.shape[0] for _, p in v]); top = np.array([t for t, _ in v]); ref = np.median(h)
    r = {n: rows(p) for n, (_, p) in zip(names, v)}; first = names[0]
    for n, hh, t in zip(names, h, top):
        if abs(hh / ref - 1) > .03:
            bad.append(f'{n}: طوله يختلف {100 * (hh / ref - 1):+.0f}%')
        s = shift(r[first][1], r[n][1])
        if abs(s) > 3:
            bad.append(f'{n}: أجزاؤه أعلى أو أنزل من {first} بنحو {abs(s)}% من الطول')
    for a, b in (('front', 'back'), ('left', 'right')):   # opposite sides share one outline
        if a in r and b in r:
            d = np.abs(r[a][0] - r[b][0]).mean() / r[a][0].mean()
            print(f'{a} / {b}: فرق المحيط {100 * d:.1f}%')
            if d > .10:
                bad.append(f'{b}: محيطه لا يطابق {a} (فرق {100 * d:.0f}%)')
    if 'left' in r and 'right' in r:   # the two profiles wear the same colours at the same height, band by band
        c = np.abs(r['left'][1] - r['right'][1]).max(1).reshape(20, -1).mean(1)
        print(f'left / right: أكبر فرق لون {c.max():.0f} من 255')
        if c.max() > 35:
            bad.append(f'left أو right: اللون مختلف عند {5 * int(c.argmax())}% من الطول نزولاً. إن كان الشيء على جهة واحدة فعلاً (جيب، ساعة) فهو سليم')
    print('الأطوال:', ' '.join(f'{n}={x}' for n, x in zip(names, h)))
    return v, bad


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('sheet', type=Path); p.add_argument('--names', default='front,left,back,right'); p.add_argument('--out', type=Path)
    a = p.parse_args(); names = a.names.split(',')
    v, bad = judge(a.sheet, names)
    if a.out and len(v) == len(names):
        from PIL import Image
        a.out.mkdir(parents=True, exist_ok=True); H = max(p.shape[0] for _, p in v)
        for n, (_, px) in zip(names, v):
            im = Image.fromarray(px); im.resize((round(im.width * H / im.height), H), Image.LANCZOS).save(a.out / f'{n}.png')
    print('\n'.join('يوقف: ' + b for b in bad) or 'الجهات متطابقة بالقياس. انظر للوجه واليدين بعينك.')
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
