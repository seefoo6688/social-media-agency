"""python tests/run.py [name ...]     All tests, or some groups: python tests/run.py week facts
Each group runs in its own process, a few at a time. The ones that render video start first, so nobody waits for them at the end."""
import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLOW = ('studio', 'week', 'publish', 'forms')


def run(name):
    r = subprocess.run([sys.executable, '-B', '-m', 'unittest', f'test_{name}'], cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return name, r.returncode, r.stdout.decode('utf-8', 'replace')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    names, start, count, bad = sys.argv[1:] or sorted((f.stem[5:] for f in HERE.glob('test_*.py')), key=lambda n: (n not in SLOW, n)), time.time(), 0, []
    with ThreadPoolExecutor(min(6, max(2, (os.cpu_count() or 4) - 2))) as pool:
        for name, code, out in pool.map(run, names):
            count += next((int(l.split()[1]) for l in out.splitlines() if l.startswith('Ran ')), 0)
            if code:
                bad.append(name)
                print(f'--- {name}', out.strip(), sep='\n')
    print(f'{count} tests in {len(names)} groups, {time.time() - start:.0f}s: ' + (f"FAILED: {', '.join(bad)}" if bad else 'all OK'))
    sys.exit(bool(bad))
