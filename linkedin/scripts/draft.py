#!/usr/bin/env python3
"""Check and save one LinkedIn draft for Talon's yes. This script never publishes.

    python3 linkedin/scripts/draft.py --self-test
    python3 linkedin/scripts/draft.py sync
    python3 linkedin/scripts/draft.py next
    python3 linkedin/scripts/draft.py check --folder /mnt/project-files/linkedin/post-2 --direction swiss-grid --theme 2
    python3 linkedin/scripts/draft.py save  --folder /mnt/project-files/linkedin/post-2 --direction swiss-grid --theme 2 --date 2026-12-06

A draft folder holds
    caption.txt            the post text
    evidence.json          quotes with sources for every number
    carousel/slide-NN.png  9 to 12 pages, 1080 by 1350
    carousel/slides.txt    every word printed on the slides, one slide a line
    carousel/<title>.pdf   the same pages as one PDF, 1080 by 1350 points, with a Title
    carousel/render.py     the script that drew it (any .py files are fine)

`save` writes draft.json with status awaiting_approval and logs the cover in the art log, so the
next draft avoids its look. Publishing happens only after Talon says yes, outside this repo's
scripts, and whoever publishes writes posted.json into the folder. `sync` copies posted folders
into state/linkedin/posts.json so the next run knows what went out.
"""
import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import art_gate  # noqa: E402
import copy_gate  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / 'state' / 'linkedin'
DEFAULT_DRAFTS = Path('/mnt/project-files/linkedin')
PAGES = (9, 12)
SIZE = (1080, 1350)
SLIDE_NAME = re.compile(r'^slide-(\d{2})\.png$')
# Caption rules that make no sense for a few words on a slide.
NOT_FOR_SLIDES = ('too long', 'opening paragraph', 'too many commas', 'question used',
                  'opening repeats', 'reuses', 'number not found', 'evidence has no')


def load(path, default):
    p = Path(path)
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default


def config():
    return load(STATE / 'config.json', {})


def drafts_root():
    return Path(config().get('drafts_root') or DEFAULT_DRAFTS)


def folders(root):
    out = []
    for p in Path(root).glob('post-*'):
        m = re.fullmatch(r'post-(\d+)', p.name)
        if p.is_dir() and m:
            out.append((int(m.group(1)), p))
    return [p for _, p in sorted(out)]


def next_folder(root):
    have = folders(root)
    n = int(have[-1].name.split('-')[1]) + 1 if have else 1
    return Path(root) / ('post-%d' % n)


def waiting(root):
    """Drafts saved but neither posted nor turned down."""
    out = []
    for f in folders(root):
        d = load(f / 'draft.json', None)
        if d and not (f / 'posted.json').exists() and d.get('status') == 'awaiting_approval':
            out.append(dict(d, folder=str(f)))
    return out


def slide_text_problems(text):
    probs = []
    for p in copy_gate.check(text):
        if not p.startswith(NOT_FOR_SLIDES):
            probs.append('slide text, ' + p)
    return probs


def check_folder(folder, direction, theme, posts, log, thumbs, root):
    folder = Path(folder)
    problems = []
    cap = folder / 'caption.txt'
    ev = folder / 'evidence.json'
    car = folder / 'carousel'
    if not cap.exists():
        return ['caption.txt is missing']
    if not ev.exists():
        return ['evidence.json is missing']
    caption = cap.read_text(encoding='utf-8').strip()
    try:
        evidence = json.loads(ev.read_text(encoding='utf-8'))
    except ValueError:
        return ['evidence.json is not valid JSON']
    problems += copy_gate.check(caption, evidence, posts)

    slides = sorted(p for p in car.glob('slide-*.png') if SLIDE_NAME.match(p.name)) if car.exists() else []
    if not PAGES[0] <= len(slides) <= PAGES[1]:
        problems.append('carousel has %d slide PNGs, needs %d to %d' % (len(slides), PAGES[0], PAGES[1]))
    for i, s in enumerate(slides, 1):
        if s.name != 'slide-%02d.png' % i:
            problems.append('slides are not numbered 01 upward without gaps, found ' + s.name)
            break
    for s in slides:
        with Image.open(s) as im:
            if im.size != SIZE:
                problems.append('%s is %dx%d, needs %dx%d' % ((s.name,) + im.size + SIZE))

    pdfs = list(car.glob('*.pdf')) if car.exists() else []
    if len(pdfs) != 1:
        problems.append('carousel needs exactly one PDF, found %d' % len(pdfs))
    else:
        try:
            import pypdf
            r = pypdf.PdfReader(str(pdfs[0]))
            if len(r.pages) != len(slides):
                problems.append('PDF has %d pages but there are %d slide PNGs' % (len(r.pages), len(slides)))
            for n, page in enumerate(r.pages, 1):
                w, h = round(float(page.mediabox.width)), round(float(page.mediabox.height))
                if (w, h) != SIZE:
                    problems.append('PDF page %d is %dx%d points, needs %dx%d' % ((n, w, h) + SIZE))
                    break
            title = (r.metadata or {}).get('/Title') or ''
            if not str(title).strip():
                problems.append('PDF has no Title, LinkedIn shows it in the feed')
            else:
                problems += ['PDF title, ' + p for p in slide_text_problems(str(title))]
        except Exception as e:  # unreadable PDF
            problems.append('PDF cannot be read, %s' % e)

    words = car / 'slides.txt'
    if not words.exists():
        problems.append('carousel/slides.txt is missing, list every word printed on the slides')
    else:
        lines = [l for l in words.read_text(encoding='utf-8').splitlines() if l.strip()]
        if slides and len(lines) != len(slides):
            problems.append('slides.txt has %d lines for %d slides, one line a slide' % (len(lines), len(slides)))
        problems += slide_text_problems('\n'.join(lines))
        ev_low = copy_gate.evidence_text(evidence).lower()
        ev_numbers = {copy_gate.norm_number(t) for t in copy_gate.NUMBER.findall(ev_low)}
        for token in copy_gate.NUMBER.findall('\n'.join(lines)):
            n = copy_gate.norm_number(token)
            if n and n not in ev_numbers and n not in ev_low:
                problems.append('slide number not found in evidence quotes, ' + token)

    if slides:
        problems += ['cover art, ' + p for p in art_gate.check(slides[0], direction, log, thumbs)]

    recent = [p.get('theme') for p in posts[-2:]] + [d.get('theme') for d in waiting(root)
                                                     if Path(d['folder']) != folder]
    if theme and str(theme) in [str(t) for t in recent if t]:
        problems.append('theme %s was used in the last two posts or a draft still waiting' % theme)
    return problems


def save(folder, direction, theme, date, posts, root):
    folder = Path(folder)
    problems = check_folder(folder, direction, theme, posts, load(STATE / 'art_log.json', []),
                            STATE / 'thumbs', root)
    if problems:
        return problems
    pdf = next((folder / 'carousel').glob('*.pdf'))
    art_gate.record(folder / 'carousel' / 'slide-01.png', direction, date,
                    STATE / 'art_log.json', STATE / 'thumbs')
    (folder / 'draft.json').write_text(json.dumps({
        'status': 'awaiting_approval', 'date': date, 'theme': str(theme), 'direction': direction,
        'pdf': str(pdf), 'title': pdf.stem.replace('-', ' '),
    }, indent=2) + '\n', encoding='utf-8')
    return []


def sync(root):
    posts = load(STATE / 'posts.json', [])
    seen = {p.get('post_url') for p in posts}
    added = 0
    for f in folders(root):
        posted = load(f / 'posted.json', None)
        if not posted or posted.get('post_url') in seen:
            continue
        d = load(f / 'draft.json', {})
        posts.append({'date': posted.get('date') or d.get('date'), 'theme': d.get('theme', ''),
                      'direction': d.get('direction', ''), 'folder': f.name,
                      'caption': (f / 'caption.txt').read_text(encoding='utf-8').strip(),
                      'post_url': posted.get('post_url'), 'request_id': posted.get('request_id'),
                      'approved_as_is': bool(posted.get('approved_as_is'))})
        seen.add(posted.get('post_url'))
        added += 1
    (STATE / 'posts.json').write_text(json.dumps(posts, indent=2) + '\n', encoding='utf-8')
    return added


def self_test():
    import tempfile
    fails = []
    good_cap = copy_gate.GOOD
    good_ev = copy_gate.GOOD_EVIDENCE
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        def build(name, pages=10, size=SIZE, pdf_pages=None, title='A plain title', words=None):
            f = tmp / name
            (f / 'carousel').mkdir(parents=True)
            (f / 'caption.txt').write_text(good_cap, encoding='utf-8')
            (f / 'evidence.json').write_text(json.dumps(good_ev), encoding='utf-8')
            ims = []
            for i in range(1, pages + 1):
                im = Image.new('RGB', size, (20 * i % 255, 90, 160))
                im.save(f / 'carousel' / ('slide-%02d.png' % i))
                ims.append(im.resize(SIZE))
            n = pdf_pages if pdf_pages is not None else pages
            ims[0].save(f / 'carousel' / 'deck.pdf', save_all=True, append_images=ims[1:n],
                        resolution=72, title=title)
            lines = words if words is not None else ['page ' + chr(96 + i) for i in range(1, pages + 1)]
            (f / 'carousel' / 'slides.txt').write_text('\n'.join(lines), encoding='utf-8')
            return f

        thumbs = tmp / 'thumbs'
        def run(f, theme='1', posts=()):
            return check_folder(f, 'swiss-grid', theme, list(posts), [], thumbs, tmp)

        if run(build('post-1')):
            fails.append('a good draft went red, ' + '; '.join(run(tmp / 'post-1')))
        if not run(build('post-2', pages=8)):
            fails.append('an 8 page carousel passed')
        if not run(build('post-3', size=(1080, 1080))):
            fails.append('square slides passed')
        if not run(build('post-4', pdf_pages=9)):
            fails.append('a PDF missing a page passed')
        if not run(build('post-5', title='')):
            fails.append('a PDF with no title passed')
        bad_words = ['page ' + chr(96 + i) for i in range(1, 10)] + ['the key pattern', 'one more']
        if not any('slide text' in p for p in run(build('post-6', words=bad_words))):
            fails.append('a banned word on a slide passed')
        if not run(build('post-7'), theme='1', posts=[{'theme': '1', 'caption': 'x'}]):
            fails.append('a repeated theme passed')
        f8 = build('post-8')
        (f8 / 'caption.txt').write_text(good_cap.replace('.', ';', 1), encoding='utf-8')
        if not run(f8):
            fails.append('a caption with a semicolon passed')
        if next_folder(tmp).name != 'post-9':
            fails.append('next folder is %s, expected post-9' % next_folder(tmp).name)
    src = Path(__file__).read_text(encoding='utf-8')
    banned = ['upload' + x for x in ('-post.com', 'post.com', '_photos', '_document')] + ['url' + 'lib', 'cu' + 'rl']
    if any(b in src.split('def self_test')[0].lower() for b in banned):
        fails.append('draft.py contains a network or publish call')
    if fails:
        print('SELF-TEST FAILED')
        for f in fails:
            print(' -', f)
        return 1
    print('self-test passed, 8 red cases and 1 green case')
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--self-test', action='store_true')
    ap.add_argument('cmd', nargs='?', choices=['next', 'check', 'save', 'sync', 'waiting'])
    ap.add_argument('--folder')
    ap.add_argument('--direction')
    ap.add_argument('--theme', default='')
    ap.add_argument('--date')
    ap.add_argument('--root')
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    root = Path(a.root) if a.root else drafts_root()
    if a.cmd == 'next':
        print(next_folder(root))
        return 0
    if a.cmd == 'waiting':
        print(json.dumps(waiting(root), indent=2))
        return 0
    if a.cmd == 'sync':
        print('synced %d posted drafts' % sync(root))
        return 0
    if a.cmd in ('check', 'save'):
        if not (a.folder and a.direction):
            ap.error('--folder and --direction are required')
        if copy_gate.self_test() or art_gate.self_test() or self_test():
            print('BLOCKED, a gate failed its own self-test')
            return 1
        posts = load(STATE / 'posts.json', [])
        if a.cmd == 'check':
            problems = check_folder(a.folder, a.direction, a.theme, posts,
                                    load(STATE / 'art_log.json', []), STATE / 'thumbs', root)
        else:
            if not a.date:
                ap.error('--date is required for save')
            problems = save(a.folder, a.direction, a.theme, a.date, posts, root)
        if problems:
            print('DRAFT RED')
            for p in problems:
                print(' -', p)
            return 1
        print('DRAFT GREEN' if a.cmd == 'check' else 'DRAFT SAVED, awaiting Talon\'s yes')
        return 0
    ap.error('choose a command or --self-test')


if __name__ == '__main__':
    sys.exit(main())
