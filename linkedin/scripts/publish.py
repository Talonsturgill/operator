#!/usr/bin/env python3
"""Publish one post to Talon's PERSONAL LinkedIn profile through the Upload-Post REST API.

    python3 linkedin/scripts/publish.py --caption caption.txt --image art.png --evidence evidence.json \
        --direction swiss-grid --date 2026-12-05 [--dry-run]

Order of operations, and every step can stop the post:
  1. state/linkedin/config.json must say posting_enabled true, or nothing is sent.
  2. The copy gate and the art gate must both be green.
  3. One POST to /api/upload_photos with target_linkedin_page_id=personal.
     Both Upload-Post profiles have a company Page pinned, and a pinned Page wins over an
     omitted target, so `personal` is required or the post lands on a brand Page.
  4. The receipt, the caption and the art log are written to state so the next run sees them.

Authentication. Like the brand pipelines, this runs in the Claude cloud environment whose
network secrets proxy injects the Upload-Post key for api.upload-post.com. This script never
reads, accepts or prints a key and sends no Authorization header.
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import art_gate  # noqa: E402
import copy_gate  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / 'state' / 'linkedin'
BASE = 'https://api.upload-post.com/api'


def load(path, default):
    p = Path(path)
    return json.loads(p.read_text()) if p.exists() else default


def fields_for(caption, config):
    return {
        'user': config['profile'],
        'platform[]': 'linkedin',
        'title': caption.split('\n', 1)[0][:200],
        'linkedin_description': caption,
        'target_linkedin_page_id': 'personal',
        'visibility': 'PUBLIC',
        'async_upload': 'false',
    }


def post(fields, image):
    args = ['curl', '--disable', '--silent', '--show-error', '--retry', '0', '--connect-timeout', '30',
            '--max-time', '180', '--proto', '=https', '--request', 'POST',
            '--header', 'Accept: application/json', '--write-out', '\n%{http_code}']
    for k, v in fields.items():
        args += ['--form-string', '%s=%s' % (k, v)]
    path = str(Path(image).resolve()).replace('\\', '\\\\').replace('"', '\\"')
    args += ['--form', 'photos[]=@"%s"' % path, BASE + '/upload_photos']
    r = subprocess.run(args, capture_output=True, text=True, timeout=190, check=False)
    if r.returncode:
        raise RuntimeError('transport failed with curl exit %d' % r.returncode)
    raw, code = r.stdout.rsplit('\n', 1)
    return int(code), json.loads(raw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--caption', required=True)
    ap.add_argument('--image', required=True)
    ap.add_argument('--evidence', required=True)
    ap.add_argument('--direction', required=True)
    ap.add_argument('--theme', default='')
    ap.add_argument('--date', default=datetime.now(timezone.utc).strftime('%Y-%m-%d'))
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    config = load(STATE / 'config.json', {})
    posts = load(STATE / 'posts.json', [])
    log = load(STATE / 'art_log.json', [])
    caption = Path(a.caption).read_text(encoding='utf-8').strip()
    evidence = json.loads(Path(a.evidence).read_text(encoding='utf-8'))

    if copy_gate.self_test() or art_gate.self_test():
        print('BLOCKED, a gate failed its own self-test')
        return 1
    problems = copy_gate.check(caption, evidence, posts)
    problems += art_gate.check(a.image, a.direction, log, STATE / 'thumbs')
    if a.theme and a.theme in [p.get('theme') for p in posts[-2:]]:
        problems.append('theme %s was used in one of the last two posts' % a.theme)
    if any(p.get('date') == a.date for p in posts):
        problems.append('a post was already published on ' + a.date)
    if problems:
        print('BLOCKED')
        for p in problems:
            print(' -', p)
        return 1

    fields = fields_for(caption, config or {'profile': 'default'})
    if a.dry_run or not config.get('posting_enabled'):
        print('DRAFT ONLY, posting is switched off' if not a.dry_run else 'DRY RUN')
        print(json.dumps({k: v for k, v in fields.items() if k != 'linkedin_description'}, indent=2))
        return 0

    code, resp = post(fields, a.image)
    ok = code in (200, 201, 202) and resp.get('success') is not False
    receipt = {'date': a.date, 'http': code, 'response': resp}
    if not ok:
        print('UPLOAD FAILED, HTTP %d' % code)
        print(json.dumps(resp)[:600])
        return 1
    art_gate.record(a.image, a.direction, a.date, STATE / 'art_log.json', STATE / 'thumbs')
    posts.append({'date': a.date, 'theme': a.theme, 'direction': a.direction, 'caption': caption,
                  'request_id': resp.get('request_id'),
                  'post_url': (resp.get('results', {}).get('linkedin', {}) or {}).get('url')})
    (STATE / 'posts.json').write_text(json.dumps(posts, indent=2) + '\n')
    print('PUBLISHED')
    print(json.dumps(receipt)[:600])
    return 0


if __name__ == '__main__':
    sys.exit(main())
