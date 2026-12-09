#!/usr/bin/env python3
"""Build a private preview page for one LinkedIn draft, and rebuild its PDF from that page.

The scheduled run has no shared folder, so it publishes this page as a private artifact and posts
the link for Talon's yes. The page carries everything the publisher needs, and nothing here sends,
uploads or publishes anything.

    python3 linkedin/scripts/preview.py build  --folder <draft folder> --out <preview dir>
    python3 linkedin/scripts/preview.py unpack --html <index.html> --out <dir>
    python3 linkedin/scripts/preview.py verify --dir <dir holding caption.txt, draft.json, carousel.pdf>
    python3 linkedin/scripts/preview.py --self-test

build writes
    index.html            one self-contained page, the caption and every slide inlined, and the
                          draft's record (caption, title, checksums) in a JSON block
    draft/carousel.pdf    the PDF to post, the draft's own when it fits in one read (under 4 MB),
                          otherwise rebuilt from the slides on the page
    draft/caption.txt     the caption, byte for byte
    draft/first_comment.txt  the sources, posted as the first comment right after the post
    draft/draft.json      status, date, theme, direction, title, slide count, sha256 of both files
    draft/evidence.json   the quotes behind every number
    draft/slides.txt      every word on the slides
unpack rebuilds caption.txt, draft.json and carousel.pdf from index.html alone, for when only the
page could be published. verify checks the caption and PDF against the sha256 in draft.json, so
what gets posted is exactly what Talon saw.
"""
import base64
import hashlib
import io
import re
import argparse
import html
import json
import shutil
import sys
import tempfile
from pathlib import Path

from PIL import Image

QUALITY = 92
SIZE = (1080, 1350)
MAX_READ = 3_900_000    # one artifact file read returns at most 4 MiB


def slides_of(folder):
    car = Path(folder) / 'carousel'
    return sorted(car.glob('slide-[0-9][0-9].png'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def jpegs(pngs, quality):
    out = []
    for p in pngs:
        b = io.BytesIO()
        Image.open(p).convert('RGB').resize(SIZE, Image.LANCZOS).save(b, 'JPEG', quality=quality, optimize=True)
        out.append(b.getvalue())
    return out


def bind(jpgs, title, out):
    pages = [Image.open(io.BytesIO(j)).convert('RGB') for j in jpgs]
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=72, title=title)
    return out


def build(folder, out):
    folder, out = Path(folder), Path(out)
    draft = json.loads((folder / 'draft.json').read_text(encoding='utf-8'))
    caption = (folder / 'caption.txt').read_text(encoding='utf-8')
    pngs = slides_of(folder)
    if not pngs:
        sys.exit('no slides in ' + str(folder))
    (out / 'draft').mkdir(parents=True, exist_ok=True)
    title = draft.get('title', 'LinkedIn draft')
    title = title[:1].upper() + title[1:]
    quality = QUALITY
    while True:   # the page holds every slide, so keep it inside one read
        jpgs = jpegs(pngs, quality)
        if sum(len(j) for j in jpgs) * 4 / 3 + 200_000 <= MAX_READ or quality <= 60:
            break
        quality -= 6
    pdf = out / 'draft' / 'carousel.pdf'
    own = list((folder / 'carousel').glob('*.pdf'))
    if len(own) == 1 and own[0].stat().st_size <= MAX_READ:
        shutil.copyfile(own[0], pdf)
        pdf_from = 'draft'
    else:
        bind(jpgs, title, pdf)
        pdf_from = 'slides on the page'
    shutil.copyfile(folder / 'caption.txt', out / 'draft' / 'caption.txt')
    for src, dst in ((folder / 'evidence.json', 'evidence.json'),
                     (folder / 'first_comment.txt', 'first_comment.txt'),
                     (folder / 'carousel' / 'slides.txt', 'slides.txt')):
        if src.exists():
            shutil.copyfile(src, out / 'draft' / dst)
    meta = {k: v for k, v in draft.items() if k != 'pdf'}
    comment = ''
    if (folder / 'first_comment.txt').exists():
        comment = (folder / 'first_comment.txt').read_text(encoding='utf-8')
    meta.update(title=title, slides=len(pngs), jpeg_quality=quality, pdf_from=pdf_from,
                caption_sha256=sha(out / 'draft' / 'caption.txt'), pdf_sha256=sha(pdf))
    if comment:
        meta['first_comment'] = comment
    (out / 'draft' / 'draft.json').write_text(json.dumps(meta, indent=1) + '\n', encoding='utf-8')
    record = json.dumps(dict(meta, caption=caption), ensure_ascii=True).replace('</', '<\\/')
    paras = ''.join('<p>%s</p>' % html.escape(p).replace('\n', '<br>')
                    for p in caption.strip().split('\n\n'))
    figs = ''.join('<img src="data:image/jpeg;base64,%s" alt="Slide %d">' % (base64.b64encode(j).decode(), i)
                   for i, j in enumerate(jpgs, 1))
    page = PAGE.replace('{TITLE}', html.escape(title)) \
               .replace('{DATE}', html.escape(meta.get('date', ''))) \
               .replace('{CAPTION}', paras).replace('{N}', str(len(pngs))) \
               .replace('{COMMENT}', ('<p class="fc"><b>First comment</b><br>%s</p>'
                                      % html.escape(comment.strip()).replace('\n', '<br>')) if comment else '') \
               .replace('{RECORD}', record).replace('{SLIDES}', figs)
    (out / 'index.html').write_text(page, encoding='utf-8')
    return out


def unpack(page, out):
    """Rebuild the draft from index.html alone."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    text = Path(page).read_text(encoding='utf-8')
    m = re.search(r'<script type="application/json" id="draft">(.*?)</script>', text, re.S)
    if not m:
        sys.exit('no draft record in ' + str(page))
    meta = json.loads(m.group(1))
    (out / 'caption.txt').write_text(meta.pop('caption'), encoding='utf-8')
    jpgs = [base64.b64decode(b) for b in re.findall(r'src="data:image/jpeg;base64,([A-Za-z0-9+/=]+)"', text)]
    if len(jpgs) != meta.get('slides'):
        sys.exit('expected %s slides, found %d' % (meta.get('slides'), len(jpgs)))
    bind(jpgs, meta['title'], out / 'carousel.pdf')
    if meta.get('pdf_from') == 'draft':   # the posted PDF will be the rebuilt one, so say so
        meta['pdf_from'] = 'slides on the page'
    meta['pdf_sha256'] = sha(out / 'carousel.pdf')
    (out / 'draft.json').write_text(json.dumps(meta, indent=1) + '\n', encoding='utf-8')
    return out


def verify(d):
    d = Path(d)
    meta = json.loads((d / 'draft.json').read_text(encoding='utf-8'))
    problems = []
    if sha(d / 'caption.txt') != meta.get('caption_sha256'):
        problems.append('caption differs from the one on the page')
    if sha(d / 'carousel.pdf') != meta.get('pdf_sha256'):
        problems.append('PDF differs from the one on the page')
    return problems


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}</title>
<style>
/* VOICE quiet proof sheet. IDEA a printer's proof handed over for sign-off.
   PICTURE the slides themselves, large. COLOUR paper and ink. TYPE Georgia.
   LAYOUT caption column, then the pages in a sideways scroller. */
:root{color-scheme:light dark;--bg:light-dark(#f4f1ea,#141312);--ink:light-dark(#1b1a19,#ece8e1);--mute:light-dark(#6b665f,#a39d94);--line:light-dark(#d9d3c7,#34312d)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Georgia,'Times New Roman',serif;overflow-x:clip}
main{max-width:1240px;margin:0 auto;padding:clamp(24px,4vw,56px) max(5vw,16px)}
h1{font-size:clamp(30px,4.4vw,48px);line-height:1.05;margin:0 0 6px;text-wrap:balance;font-weight:700}
.meta{color:var(--mute);font-size:14px;margin:0 0 28px}
.cap{max-width:62ch;border-left:2px solid var(--line);padding-left:20px;margin-bottom:36px}
.cap p{margin:0 0 14px}
.fc{color:var(--mute);font-size:15px;border-top:1px solid var(--line);padding-top:12px;overflow-wrap:anywhere}
.row{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:12px}
.row img{flex:none;width:min(78vw,420px);aspect-ratio:1080/1350;scroll-snap-align:start;border:1px solid var(--line);background:#fff}
nav{display:flex;gap:10px;margin:14px 0}
button{font:15px Georgia,serif;min-height:44px;padding:0 18px;border:1px solid var(--line);background:transparent;color:var(--ink);border-radius:6px;cursor:pointer}
button:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}
</style></head><body><main>
<h1>{TITLE}</h1>
<p class="meta">LinkedIn draft for {DATE}, {N} pages, waiting for your yes. Nothing has been posted.</p>
<div class="cap">{CAPTION}{COMMENT}</div>
<div class="row" id="row">{SLIDES}</div>
<script type="application/json" id="draft">{RECORD}</script>
<nav><button id="prev" type="button">Previous</button><button id="next" type="button">Next</button></nav>
</main>
<script>{const r=document.getElementById('row');const step=d=>{const w=r.querySelector('img')?.getBoundingClientRect().width||400;r.scrollBy({left:d*(w+16),behavior:'smooth'})};
document.getElementById('prev').onclick=()=>step(-1);document.getElementById('next').onclick=()=>step(1);
addEventListener('keydown',e=>{if(e.key==='ArrowLeft')step(-1);if(e.key==='ArrowRight')step(1)})}</script>
</body></html>
"""


def self_test():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        f = t / 'post-9'
        (f / 'carousel').mkdir(parents=True)
        (f / 'caption.txt').write_text('First paragraph & more </script>.\n\nSecond.', encoding='utf-8')
        (f / 'first_comment.txt').write_text('Sources\nhttps://example.org/a', encoding='utf-8')
        (f / 'draft.json').write_text(json.dumps({'status': 'awaiting_approval', 'date': '2026-12-07',
                                                  'theme': '3', 'direction': 'swiss-grid',
                                                  'title': 'a test title', 'pdf': '/x.pdf'}))
        ims = [Image.new('RGB', SIZE, (i * 20, 40, 60)) for i in range(1, 10)]
        for i, im in enumerate(ims, 1):
            im.save(f / 'carousel' / ('slide-%02d.png' % i))
        ims[0].save(f / 'carousel' / 'a-test-title.pdf', save_all=True, append_images=ims[1:],
                    resolution=72, title='A test title')
        out = build(f, t / 'pv')
        idx = (out / 'index.html').read_text(encoding='utf-8')
        assert 'First paragraph &amp; more &lt;/script&gt;.' in idx and idx.count('<img ') == 9, 'page content'
        assert (out / 'draft' / 'caption.txt').read_bytes() == (f / 'caption.txt').read_bytes(), 'caption bytes'
        assert (out / 'draft' / 'first_comment.txt').exists() and 'https://example.org/a' in idx, 'first comment'
        meta = json.loads((out / 'draft' / 'draft.json').read_text())
        assert meta['slides'] == 9 and 'pdf' not in meta and meta['pdf_from'] == 'draft', 'meta'
        assert sha(out / 'draft' / 'carousel.pdf') == sha(f / 'carousel' / 'a-test-title.pdf'), 'own pdf kept'
        assert not verify(out / 'draft'), 'verify a clean draft'
        (out / 'draft' / 'caption.txt').write_text('changed', encoding='utf-8')
        assert verify(out / 'draft'), 'verify missed a changed caption'
        u = unpack(out / 'index.html', t / 'un')
        assert (u / 'caption.txt').read_bytes() == (f / 'caption.txt').read_bytes(), 'unpacked caption'
        assert not verify(u), 'verify an unpacked draft'
        from pypdf import PdfReader
        r = PdfReader(str(u / 'carousel.pdf'))
        assert len(r.pages) == 9, 'page count'
        box = r.pages[0].mediabox
        assert (round(float(box.width)), round(float(box.height))) == SIZE, 'page size %s' % box
        assert r.metadata.title == 'A test title', 'title'
        bad = re.sub(r'<img [^>]*>', '', idx, count=1)
        (t / 'bad.html').write_text(bad, encoding='utf-8')
        try:
            unpack(t / 'bad.html', t / 'un2')
            raise AssertionError('unpack accepted a page missing a slide')
        except SystemExit:
            pass
    print('self-test passed, preview, unpack and verify')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', nargs='?', choices=['build', 'unpack', 'verify'])
    ap.add_argument('--folder')
    ap.add_argument('--html')
    ap.add_argument('--dir')
    ap.add_argument('--out')
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.cmd == 'build':
        print(build(a.folder, a.out))
    elif a.cmd == 'unpack':
        print(unpack(a.html, a.out))
    elif a.cmd == 'verify':
        problems = verify(a.dir)
        for p in problems:
            print(' -', p)
        print('MISMATCH' if problems else 'VERIFIED, caption and PDF match the page')
        return 1 if problems else 0
    else:
        ap.error('build, unpack, verify or --self-test')


if __name__ == '__main__':
    sys.exit(main())
