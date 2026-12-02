#!/usr/bin/env python3
"""Art gate for Talon's personal LinkedIn posts.

Owner rule: every post's artwork is bespoke and looks nothing like the one before it.
No template, no recurring palette, no shared frame, so nobody can tell a machine is posting.

    python3 linkedin/scripts/art_gate.py --self-test
    python3 linkedin/scripts/art_gate.py allowed --log state/linkedin/art_log.json
    python3 linkedin/scripts/art_gate.py check --image art.png --direction swiss-grid \
        --log state/linkedin/art_log.json --thumbs state/linkedin/thumbs
    python3 linkedin/scripts/art_gate.py record --image art.png --direction swiss-grid \
        --date 2026-12-05 --log state/linkedin/art_log.json --thumbs state/linkedin/thumbs

Windows. A direction may not repeat within the last 10 posts, its medium or composition within
the last 4, its palette family within the last 6. Then the rendered image is compared with the
thumbnails of the last 6 posts. Too close in color or in layout and the gate goes red.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent.parent
CATALOG = HERE / 'art_directions.json'
WINDOW = {'id': 10, 'medium': 4, 'composition': 4, 'palette': 6}
IMAGE_WINDOW = 6
MAX_COLOR_OVERLAP = 0.55   # histogram intersection in HSV, 1.0 is identical
MAX_LAYOUT_CORR = 0.60     # correlation of 32x32 luminance maps, 1.0 is identical
SIZE = (1080, 1350)


def catalog():
    return {d['id']: d for d in json.loads(CATALOG.read_text())['directions']}


def load_log(path):
    p = Path(path)
    return json.loads(p.read_text()) if p.exists() else []


def allowed(log, cat=None):
    cat = cat or catalog()
    out = []
    for d in cat.values():
        if blocked_by(d, log, cat) is None:
            out.append(d['id'])
    return out


def blocked_by(direction, log, cat):
    for key, n in WINDOW.items():
        recent = log[-n:]
        for entry in recent:
            prev = cat.get(entry['direction'], {'id': entry['direction']})
            if prev.get(key) == direction.get(key):
                return '%s %s was used within the last %d posts (%s)' % (
                    key, direction.get(key), n, entry.get('date', '?'))
    return None


def fingerprint(img):
    img = img.convert('RGB')
    hsv = np.asarray(img.resize((128, 160)).convert('HSV'), dtype=float)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    hist, _ = np.histogramdd(np.stack([h.ravel(), s.ravel(), v.ravel()], 1),
                             bins=(12, 4, 4), range=((0, 256), (0, 256), (0, 256)))
    hist = hist.ravel() / hist.sum()
    lum = np.asarray(img.convert('L').resize((32, 40)), dtype=float).ravel()
    lum = (lum - lum.mean()) / (lum.std() + 1e-6)
    return hist, lum


def similarity(a, b):
    ha, la = fingerprint(a)
    hb, lb = fingerprint(b)
    color = float(np.minimum(ha, hb).sum())
    layout = float(np.dot(la, lb) / len(la))
    return color, layout


def check(image_path, direction_id, log, thumbs_dir, cat=None):
    cat = cat or catalog()
    problems = []
    if direction_id not in cat:
        return ['unknown direction ' + direction_id]
    why = blocked_by(cat[direction_id], log, cat)
    if why:
        problems.append(why)
    img = Image.open(image_path)
    if img.size != SIZE:
        problems.append('image is %dx%d, needs %dx%d portrait' % (img.size + SIZE))
    for entry in log[-IMAGE_WINDOW:]:
        t = Path(thumbs_dir) / entry.get('thumb', '')
        if not entry.get('thumb') or not t.exists():
            continue
        color, layout = similarity(img, Image.open(t))
        if color > MAX_COLOR_OVERLAP:
            problems.append('colors too close to the %s post (%.2f)' % (entry.get('date', '?'), color))
        if layout > MAX_LAYOUT_CORR:
            problems.append('layout too close to the %s post (%.2f)' % (entry.get('date', '?'), layout))
    return problems


def record(image_path, direction_id, date, log_path, thumbs_dir):
    log = load_log(log_path)
    thumb = '%s-%s.png' % (date, direction_id)
    Path(thumbs_dir).mkdir(parents=True, exist_ok=True)
    Image.open(image_path).convert('RGB').resize((216, 270)).save(Path(thumbs_dir) / thumb)
    d = catalog()[direction_id]
    log.append({'date': date, 'direction': direction_id, 'medium': d['medium'],
                'palette': d['palette'], 'composition': d['composition'], 'thumb': thumb})
    Path(log_path).write_text(json.dumps(log, indent=2) + '\n')
    return log


def self_test():
    import tempfile
    fails = []
    cat = catalog()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        a = Image.new('RGB', SIZE, (242, 236, 226))
        a.paste((0, 120, 191), (80, 260, 1000, 560))
        a.paste((255, 72, 176), (120, 760, 960, 1080))
        a.save(tmp / 'a.png')
        b = Image.new('RGB', SIZE, (10, 30, 20))
        arr = (np.indices((SIZE[1], SIZE[0])).sum(0) % 37 < 6)
        b = Image.fromarray(np.where(arr[..., None], [60, 255, 120], [10, 30, 20]).astype('uint8'))
        b.save(tmp / 'b.png')
        log_path, thumbs = tmp / 'log.json', tmp / 'thumbs'
        record(tmp / 'a.png', 'riso-two-color', '2026-12-02', log_path, thumbs)
        log = load_log(log_path)
        if not check(tmp / 'a.png', 'riso-two-color', log, thumbs, cat):
            fails.append('same direction and same image passed')
        if not check(tmp / 'a.png', 'one-bit-dither', log, thumbs, cat):
            fails.append('a near copy of the last image passed under a new direction name')
        if not check(tmp / 'b.png', 'sumi-brush', [{'direction': 'ma-negative-space', 'date': 'x'}], thumbs, cat):
            fails.append('a repeated palette family passed')
        small = tmp / 's.png'
        Image.new('RGB', (1080, 1080), 'white').save(small)
        if not any('portrait' in p for p in check(small, 'swiss-grid', [], thumbs, cat)):
            fails.append('a square image passed')
        green = check(tmp / 'b.png', 'one-bit-dither', log, thumbs, cat)
        if green:
            fails.append('a different image and direction failed, ' + '; '.join(green))
        if 'riso-two-color' in allowed(log, cat):
            fails.append('allowed list offered the direction just used')
    if fails:
        print('SELF-TEST FAILED')
        for f in fails:
            print(' -', f)
        return 1
    print('self-test passed, 5 red cases and 1 green case')
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--self-test', action='store_true')
    ap.add_argument('cmd', nargs='?', choices=['allowed', 'check', 'record'])
    ap.add_argument('--image')
    ap.add_argument('--direction')
    ap.add_argument('--date')
    ap.add_argument('--log', default='state/linkedin/art_log.json')
    ap.add_argument('--thumbs', default='state/linkedin/thumbs')
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.cmd == 'allowed':
        for i in allowed(load_log(a.log)):
            d = catalog()[i]
            print('%s  |  %s' % (i, d['brief']))
        return 0
    if a.cmd == 'check':
        if self_test():
            return 1
        problems = check(a.image, a.direction, load_log(a.log), a.thumbs)
        if problems:
            print('ART GATE RED')
            for p in problems:
                print(' -', p)
            return 1
        print('ART GATE GREEN')
        return 0
    if a.cmd == 'record':
        record(a.image, a.direction, a.date, a.log, a.thumbs)
        print('recorded')
        return 0
    ap.error('choose a command or --self-test')


if __name__ == '__main__':
    sys.exit(main())
