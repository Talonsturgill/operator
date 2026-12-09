#!/usr/bin/env python3
"""Check and save one LinkedIn draft for Talon's yes. This script never publishes.

    python3 linkedin/scripts/draft.py --self-test
    python3 linkedin/scripts/draft.py sync
    python3 linkedin/scripts/draft.py next
    python3 linkedin/scripts/draft.py check --folder /mnt/project-files/linkedin/post-2 --direction swiss-grid --theme L2
    python3 linkedin/scripts/draft.py save  --folder /mnt/project-files/linkedin/post-2 --direction swiss-grid --theme L2 --date 2026-12-06

A draft folder holds
    caption.txt            the post text
    (no first_comment.txt) a personal post carries no sources comment and no source list, so a
                           first_comment.txt in the folder turns the check red
    evidence.json          quotes with sources for every number, and the news the post breaks down
                           as items with an https url and a published date
    carousel/slide-NN.png  9 to 12 pages, 1080 by 1350
    carousel/slides.txt    every word printed on the slides, one slide a line
    carousel/<title>.pdf   the same pages as one PDF, 1080 by 1350 points, with a Title
    carousel/render.py     the script that drew it (any .py files are fine)

`save` writes draft.json with status awaiting_approval and logs the cover in the art log, so the
next draft avoids its look. Publishing happens only after Talon says yes, outside this repo's
scripts.

A scheduled run has no shared folder, so its draft lives in a private preview page (preview.py)
and the repo keeps only a pointer to it:

    python3 linkedin/scripts/draft.py record  --folder <draft folder> --artifact <page url>
    python3 linkedin/scripts/draft.py mark    --date <YYYY-MM-DD> --status posted \
            --post-url <url> --request-id <id> --caption-file <caption.txt>
    python3 linkedin/scripts/draft.py mark    --date <YYYY-MM-DD> --status declined --note "<why>"

`record` adds the draft to state/linkedin/drafts.json (date, theme, direction, page, status, never
the caption, because the repo is public and the draft is not). `mark` closes it, and a posted
draft goes into state/linkedin/posts.json with its caption. `sync` still copies posted.json from
draft folders in the shared folder, for drafts made there.
"""
import os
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
                  'opening repeats', 'reuses', 'number not found', 'evidence has no',
                  'one-sentence paragraph', 'line break inside', 'too many paragraphs')
# The lenses in WRITING_PLAN.md. A post names one, and a lens may not repeat within two posts.
LENSES = ('L1', 'L2', 'L3', 'L4', 'L5', 'L6')
STORY_WINDOW = 12   # the same news source may not anchor two posts within this many posts or drafts


def load(path, default):
    p = Path(path)
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default


def config():
    return load(STATE / 'config.json', {})


def drafts_root():
    """The shared folder when this session has it, otherwise a local folder that lasts the run."""
    root = Path(config().get('drafts_root') or DEFAULT_DRAFTS)
    if root.parent.exists():
        return root
    return Path(os.environ.get('LINKEDIN_DRAFTS') or Path.home() / 'linkedin-drafts')


def project_of(evidence):
    """Which of Talon's projects the story comes from, read from the evidence sources."""
    counts = {}
    for e in evidence or []:
        m = re.search(r'Talonsturgill/([\w.-]+)', str(e.get('source', '')))
        if not m:
            continue
        name = m.group(1).lower()
        key = 'texas' if 'texas' in name else 'alaska' if 'alaska' in name else name
        counts[key] = counts.get(key, 0) + 1
    return max(counts, key=counts.get) if counts else ''


def story_of(evidence):
    """The news the post breaks down, the first outside source in its evidence."""
    urls = copy_gate.source_urls(evidence)
    return urls[0] if urls else ''


def records():
    return load(STATE / 'drafts.json', [])


def folders(root):
    out = []
    for p in Path(root).glob('post-*'):
        m = re.fullmatch(r'post-(\d+)', p.name)
        if p.is_dir() and m:
            out.append((int(m.group(1)), p))
    return [p for _, p in sorted(out)]


def next_folder(root):
    have = folders(root)
    n = int(have[-1].name.split('-')[1]) if have else 0
    dates = {p.get('date') for p in load(STATE / 'posts.json', [])} | {r.get('date') for r in records()}
    n = max(n, len(dates - {None})) + 1
    return Path(root) / ('post-%d' % n)


def waiting(root):
    """Drafts saved but neither posted nor turned down."""
    out = []
    for f in folders(root):
        d = load(f / 'draft.json', None)
        if d and not (f / 'posted.json').exists() and d.get('status') == 'awaiting_approval':
            out.append(dict(d, folder=str(f)))
    seen = {d.get('date') for d in out}
    for r in records():
        if r.get('status') == 'awaiting_approval' and r.get('date') not in seen:
            out.append(dict(r, folder=''))
    return out


def record(folder, artifact):
    """Point the repo at a saved draft's private preview page. Never stores the caption."""
    d = load(Path(folder) / 'draft.json', None)
    if not d or d.get('status') != 'awaiting_approval':
        return ['%s has no saved draft, run save first' % folder]
    if not str(artifact).startswith('https://claude.ai/'):
        return ['the preview page must be a claude.ai link, got %s' % artifact]
    recs = [r for r in records() if r.get('date') != d['date']]
    recs.append({'date': d['date'], 'theme': d.get('theme', ''), 'direction': d.get('direction', ''),
                 'project': d.get('project', ''), 'story': d.get('story', ''), 'artifact': artifact,
                 'status': 'awaiting_approval'})
    (STATE / 'drafts.json').write_text(json.dumps(recs, indent=2) + '\n', encoding='utf-8')
    return []


def mark(date, status, post_url=None, request_id=None, caption_file=None, note=None):
    recs = records()
    hit = [r for r in recs if r.get('date') == date]
    if not hit:
        return ['no recorded draft dated %s' % date]
    r = hit[0]
    if status == 'declined':
        r.update(status='declined', note=note or '')
    elif status == 'posted':
        if not (post_url and request_id and caption_file):
            return ['posted needs --post-url, --request-id and --caption-file']
        posts = load(STATE / 'posts.json', [])
        if post_url not in {p.get('post_url') for p in posts}:
            posts.append({'date': date, 'theme': r.get('theme', ''), 'direction': r.get('direction', ''),
                          'project': r.get('project', ''), 'story': r.get('story', ''),
                          'artifact': r.get('artifact', ''),
                          'caption': Path(caption_file).read_text(encoding='utf-8').strip(),
                          'post_url': post_url, 'request_id': request_id, 'approved_as_is': True})
            (STATE / 'posts.json').write_text(json.dumps(posts, indent=2) + '\n', encoding='utf-8')
        r.update(status='posted', post_url=post_url)
    else:
        return ['status must be posted or declined']
    (STATE / 'drafts.json').write_text(json.dumps(recs, indent=2) + '\n', encoding='utf-8')
    return []


def slide_text_problems(text):
    probs = []
    for p in copy_gate.check(text):
        if not p.startswith(NOT_FOR_SLIDES):
            probs.append('slide text, ' + p)
    return probs


def check_folder(folder, direction, theme, posts, log, thumbs, root, today=None):
    import datetime as dt
    today = today or dt.date.today().isoformat()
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
    problems += copy_gate.check(caption, evidence, posts, today)
    if (folder / 'first_comment.txt').exists():
        problems.append('first_comment.txt is present, a personal post carries no sources comment, delete it')
    if str(theme) not in LENSES:
        problems.append('theme must be one of the lenses %s in WRITING_PLAN.md, got %r' % (', '.join(LENSES), theme))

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

    own = load(folder / 'draft.json', {}).get('date')
    if own:
        log = [e for e in log if e.get('date') != own]
    if slides:
        problems += ['cover art, ' + p for p in art_gate.check(slides[0], direction, log, thumbs)]

    project = project_of(evidence)
    others = [d for d in waiting(root) if Path(d['folder']) != folder and d.get('date') != own]
    before = [(p.get('date', '?'), p.get('project')) for p in posts[-1:]]
    before += [(d.get('date', '?'), d.get('project')) for d in others]
    for when, used in before:
        if project and used == project:
            problems.append('the story comes from the %s project again, like the %s post or draft, rotate to '
                            'another project' % (project, when))
            break

    story = story_of(evidence)
    earlier = [(p.get('date', '?'), p.get('story')) for p in posts[-STORY_WINDOW:]]
    earlier += [(r.get('date', '?'), r.get('story')) for r in records()[-STORY_WINDOW:] if r.get('date') != own]
    for when, used in earlier:
        if story and used == story:
            problems.append('the %s post or draft already broke down %s, find new news' % (when, story))
            break

    recent = [p.get('theme') for p in posts[-2:]] + [d.get('theme') for d in waiting(root)
                                                     if Path(d['folder']) != folder]
    if theme and str(theme) in [str(t) for t in recent if t]:
        problems.append('theme %s was used in the last two posts or a draft still waiting' % theme)
    return problems


def save(folder, direction, theme, date, posts, root):
    folder = Path(folder)
    problems = check_folder(folder, direction, theme, posts, load(STATE / 'art_log.json', []),
                            STATE / 'thumbs', root, date)
    if problems:
        return problems
    pdf = next((folder / 'carousel').glob('*.pdf'))
    art_gate.record(folder / 'carousel' / 'slide-01.png', direction, date,
                    STATE / 'art_log.json', STATE / 'thumbs')
    (folder / 'draft.json').write_text(json.dumps({
        'status': 'awaiting_approval', 'date': date, 'theme': str(theme), 'direction': direction,
        'project': project_of(load(folder / 'evidence.json', [])), 'story': story_of(load(folder / 'evidence.json', [])),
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
                      'project': d.get('project') or project_of(load(f / 'evidence.json', [])),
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
    global STATE
    outer_state = STATE
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        STATE = tmp / 'state'
        STATE.mkdir()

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
        def run(f, theme='L1', posts=()):
            return check_folder(f, 'swiss-grid', theme, list(posts), [], thumbs, tmp, copy_gate.GOOD_TODAY)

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
        if not run(build('post-7'), theme='L1', posts=[{'theme': 'L1', 'caption': 'x'}]):
            fails.append('a repeated theme passed')
        if project_of(good_ev) and not any('rotate' in p for p in run(
                build('post-7b'), theme='L3', posts=[{'theme': 'L5', 'project': project_of(good_ev), 'caption': 'x'}])):
            fails.append('a story from the same project as the last post passed')
        if not any('lenses' in p for p in run(build('post-7c'), theme='3')):
            fails.append('a theme outside the lenses passed')
        f7d = build('post-7d')
        (f7d / 'first_comment.txt').write_text('Sources\nhttps://example.org/a', encoding='utf-8')
        if not any('first_comment' in p for p in run(f7d)):
            fails.append('a draft with a sources comment passed')
        if not any('already broke down' in p for p in run(
                build('post-7e'), theme='L2', posts=[{'theme': 'L5', 'story': story_of(good_ev), 'caption': 'x'}])):
            fails.append('a draft on news an earlier post already broke down passed')
        f8 = build('post-8')
        (f8 / 'caption.txt').write_text(good_cap.replace('.', ';', 1), encoding='utf-8')
        if not run(f8):
            fails.append('a caption with a semicolon passed')
        if next_folder(tmp).name != 'post-9':
            fails.append('next folder is %s, expected post-9' % next_folder(tmp).name)
        real_state = outer_state
        try:
            STATE.mkdir(exist_ok=True)
            f9 = build('post-9')
            if not record(f9, 'https://claude.ai/artifact/x'):
                fails.append('record accepted a folder with no saved draft')
            (f9 / 'draft.json').write_text(json.dumps({'status': 'awaiting_approval', 'date': '2026-01-09',
                                                       'theme': 'L4', 'direction': 'swiss-grid'}))
            if not record(f9, 'https://example.com/x'):
                fails.append('record accepted a page off claude.ai')
            if record(f9, 'https://claude.ai/artifact/x'):
                fails.append('record refused a saved draft')
            if 'caption' in (STATE / 'drafts.json').read_text():
                fails.append('drafts.json holds a caption')
            if not any(w.get('artifact') for w in waiting(tmp / 'empty')):
                fails.append('a recorded draft is not listed as waiting')
            if not run(build('post-10'), theme='L4'):
                fails.append('a theme waiting in drafts.json passed')
            if next_folder(tmp / 'empty').name != 'post-2':
                fails.append('next folder ignores recorded drafts')
            if not mark('2026-01-09', 'posted'):
                fails.append('mark posted without a post url passed')
            if mark('2026-01-09', 'posted', 'https://www.linkedin.com/feed/update/u', 'r1',
                    str(f9 / 'caption.txt')):
                fails.append('mark posted refused a full record')
            posts = load(STATE / 'posts.json', [])
            if len(posts) != 1 or posts[0]['caption'] != good_cap.strip() or waiting(tmp / 'empty'):
                fails.append('a posted draft did not move into posts.json')
        finally:
            STATE = real_state
    src = Path(__file__).read_text(encoding='utf-8')
    banned = ['upload' + x for x in ('-post.com', 'post.com', '_photos', '_document')] + ['url' + 'lib', 'cu' + 'rl']
    if any(b in src.split('def self_test')[0].lower() for b in banned):
        fails.append('draft.py contains a network or publish call')
    if fails:
        print('SELF-TEST FAILED')
        for f in fails:
            print(' -', f)
        return 1
    print('self-test passed, 20 red cases and 3 green cases')
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--self-test', action='store_true')
    ap.add_argument('cmd', nargs='?', choices=['next', 'check', 'save', 'sync', 'waiting', 'record', 'mark'])
    ap.add_argument('--folder')
    ap.add_argument('--direction')
    ap.add_argument('--theme', default='')
    ap.add_argument('--date')
    ap.add_argument('--root')
    ap.add_argument('--artifact')
    ap.add_argument('--status')
    ap.add_argument('--post-url')
    ap.add_argument('--request-id')
    ap.add_argument('--caption-file')
    ap.add_argument('--note')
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
    if a.cmd in ('record', 'mark'):
        if a.cmd == 'record':
            problems = record(a.folder, a.artifact or '')
        else:
            problems = mark(a.date, a.status, a.post_url, a.request_id, a.caption_file, a.note)
        for p in problems:
            print(' -', p)
        print('RED' if problems else 'RECORDED')
        return 1 if problems else 0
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
