#!/usr/bin/env python3
"""Build one WordPress upload zip per publishing wave (the waves of category_mapping.xlsx).

Usage: python3 tools/make_wave_zips.py [--waves A-B | --wave N] [output dir]
       (default: every wave, into wave_zips/ in your Windows Downloads folder)

Each wave zip holds one folder per talk, in publishing order:
    wave-03.zip
      11_gita_escape_cycle_of_rebirth/en.md, hi.md, assets/hero.jpg ...
      12_surrendering_to_guru/en.md, hi.md, assets/hero.jpg ...
The importer plugin (3.3.0 or later) imports each folder as one talk (English and Hindi posts,
linked as translations) with only that folder's images, so one upload in wp-admin imports the
whole wave. Each folder is exactly the talk's own zip from make_post_zip.py.

A talk is left out (and listed) when tools/verify_seo_fix.py fails for it, as publish_wordpress.sh
does. A manifest (wave-NN.txt) next to each zip lists the talks, their English and Hindi slugs and the
YouTube video, so the video's description can be given the blog's link once the wave is published.
--manifests-only rewrites the manifests without rebuilding the zips.
"""
import argparse
import os
import subprocess
import sys
import tempfile
import zipfile

TOOLS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
from make_post_zip import downloads, video  # noqa: E402
from wave_order import waves  # noqa: E402


def verified(talk):
    r = subprocess.run([sys.executable, os.path.join(TOOLS, 'verify_seo_fix.py'), talk],
                       capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip().splitlines()[-3:]


def talk_zip(talk, tmp):
    """The talk's own zip from make_post_zip.py, as {name: bytes}."""
    r = subprocess.run([sys.executable, os.path.join(TOOLS, 'make_post_zip.py'), talk, tmp],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or r.stdout.strip())
    path = r.stdout.strip().splitlines()[-1]
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n) for n in z.namelist()}
    os.remove(path)
    return files


def slug_of(md):
    for line in md.decode('utf-8').splitlines():
        if line.startswith('slug:'):
            return line.split(':', 1)[1].strip().strip('"')
    return '?'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out', nargs='?', help='output dir (default: wave_zips/ in your Windows Downloads folder)')
    ap.add_argument('--wave', type=int)
    ap.add_argument('--waves', help='A-B')
    ap.add_argument('--manifests-only', action='store_true', help='write the wave-NN.txt files only')
    a = ap.parse_args()
    lo, hi = 1, 10 ** 6
    if a.wave:
        lo = hi = a.wave
    if a.waves:
        lo, hi = (int(x) for x in a.waves.split('-'))
    out = a.out or os.path.join(downloads(), 'wave_zips')
    os.makedirs(out, exist_ok=True)

    by_wave = {}
    for w, order, talk in waves():
        if lo <= w <= hi:
            by_wave.setdefault(w, []).append((order, talk))

    left_out = []
    with tempfile.TemporaryDirectory() as tmp:
        for w, talks in sorted(by_wave.items()):
            name = f'wave-{w:02d}'
            manifest = [f'# {name}: folder | English slug | Hindi slug | YouTube video']
            path = os.path.join(out, name + '.zip')
            count = 0
            if a.manifests_only:
                for order, talk in sorted(talks):
                    folder = f'{order:03d}_{talk}'
                    files = talk_zip(talk, tmp)
                    manifest.append(f'{folder} | {slug_of(files["en.md"])} | {slug_of(files["hi.md"])} | {(video(talk) or ("-",))[0]}')
                open(os.path.join(out, name + '.txt'), 'w', encoding='utf-8').write('\n'.join(manifest) + '\n')
                print(os.path.join(out, name + '.txt'))
                continue
            with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
                for order, talk in sorted(talks):
                    ok, why = verified(talk)
                    if not ok:
                        left_out.append(f'{name} {talk}: verify_seo_fix.py fails: {" / ".join(why)}')
                        continue
                    folder = f'{order:03d}_{talk}'
                    files = talk_zip(talk, tmp)
                    for n, data in files.items():
                        z.writestr(f'{folder}/{n}', data)
                    manifest.append(f'{folder} | {slug_of(files["en.md"])} | {slug_of(files["hi.md"])} | {(video(talk) or ("-",))[0]}')
                    count += 1
            open(os.path.join(out, name + '.txt'), 'w', encoding='utf-8').write('\n'.join(manifest) + '\n')
            size = os.path.getsize(path) / 1e6
            print(f'{path}  {count} talk(s), {size:.1f} MB')
    for line in left_out:
        print('Left out:', line, file=sys.stderr)


if __name__ == '__main__':
    main()
