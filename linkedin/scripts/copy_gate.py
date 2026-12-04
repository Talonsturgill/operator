#!/usr/bin/env python3
"""Copy gate for Talon's personal LinkedIn posts.

A post goes out only if this gate passes. It checks the owner's writing rules,
the slop phrases LinkedIn now buries, privacy lines, grounding of every number
in the evidence file, and repetition against the posts already published.

    python3 linkedin/scripts/copy_gate.py --self-test
    python3 linkedin/scripts/copy_gate.py --caption caption.txt --evidence evidence.json \
        --posts state/linkedin/posts.json

Exit 0 means pass. Any failure prints one line per problem and exits 1.
The self-test feeds known-bad copy and requires every rule to go red, because
a gate that has never been seen to fail proves nothing.
"""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

MAX_WORDS = 129          # owner rule: captions under 130 words
MIN_OPENING_CHARS = 250  # owner rule: first 250+ characters are one paragraph

BANNED_CHARS = {
    '—': 'em dash', '–': 'en dash', '‒': 'figure dash', '―': 'horizontal bar',
    ';': 'semicolon', ':': 'colon',
}

# Phrases that read as generated or as engagement bait. Matched case-insensitively on word edges.
SLOP = [
    'delve', 'game changer', 'game-changer', 'unlock', 'unleash', 'leverage', 'landscape',
    'revolutionize', 'revolutionise', 'transformative', 'cutting-edge', 'cutting edge', 'seamless',
    'seamlessly', 'robust', 'synergy', 'paradigm', 'supercharge', 'in today\'s', 'fast-paced',
    'let that sink in', 'here\'s the thing', 'the future of', 'excited to', 'thrilled to',
    'humbled', 'hot take', 'buckle up', 'stop scrolling', 'agree?', 'thoughts?', 'what do you think',
    'comment below', 'drop a', 'like and share', 'repost if', 'game plan', 'deep dive', 'tapestry',
    'elevate', 'empower', 'harness the power', 'at the end of the day', 'move the needle',
    'ai-powered', 'next-level', 'next level', 'mind-blowing', 'insane', 'crushing it',
    'content automation', 'writer-critic', 'critic-editor', 'writer critic editor', 'adversarial loop',
    'adversarial', 'thought leader', 'thought leadership', 'nobody is talking about',
    'no one is talking about', 'i\'ll say it', 'unpopular opinion', 'rethink',
]

# Owner rule: never the word "pattern" in any form.
BANNED_WORD_STEMS = [r'pattern\w*']

# Owner rule: never the construction "it's not X, it's Y" and its close relatives.
CONTRAST = [
    r"\b(it'?s|it is|this is|that'?s|that is)\s+not\s+[^.!?\n]{1,80}?[,.]\s*(it'?s|it is|this is|that'?s|that is)\b",
    r"\b(isn'?t|wasn'?t|aren'?t)\s+[^.!?\n]{1,80}?[,.]\s*(it'?s|it is|they'?re|it was)\b",
    r"\bnot\s+just\s+[^.!?\n]{1,80}?,?\s*but\b",
    r"\bless\s+about\s+[^.!?\n]{1,80}?\s+(and\s+)?more\s+about\b",
]

# Never in a public post. Work, clients, pay and private life stay out.
PRIVATE = [
    'redhawk', 'transform labs', 'transformlabs', 'transformos', 'general rv', 'client', 'clients',
    'salary', 'paycheck', '1099', 'my boss', 'my employer', 'girlfriend', 'my family', 'my mom',
    'my dad', 'diagnos', 'therapy', 'rent', 'landlord', 'georgetown', 'winter park', 'yoshi',
]

# Readers build with AI but have never seen these projects. Names from inside them lose
# the reader in the first line, so these never reach a post.
JARGON = [
    'harness', 'gate', 'gates', 'ask box', 'county questions', 'ledger', 'dossier', 'corpus',
    'n=', 'retriev', 'gold set', 'ownership map',
]
MAX_COMMAS_PER_100_WORDS = 5   # owner rule: about 10 percent fewer commas than natural

ALLOWED_URL_HOSTS = ('texasaidocket.com', 'alaskaaihq.com', 'github.com/talonsturgill')

NUMBER = re.compile(r'(?<![\w.])\$?\d[\d,]*(?:\.\d+)?%?')
URL = re.compile(r'https?://\S+|\b[\w-]+\.(?:com|org|net|io|ai|dev|app)\b\S*', re.I)


def is_emoji(ch):
    cp = ord(ch)
    if cp in (0x200D, 0xFE0F):
        return True
    if 0x1F000 <= cp <= 0x1FAFF or 0x2600 <= cp <= 0x27BF or 0x2B00 <= cp <= 0x2BFF:
        return True
    return unicodedata.category(ch) == 'So'


def words(text):
    return re.findall(r"[A-Za-z0-9$%][A-Za-z0-9$%.,'’-]*", text)


def norm_number(token):
    return token.replace(',', '').lstrip('$').rstrip('%').rstrip('.')


def evidence_text(evidence):
    """Evidence is a list of {source, quote}. Only quotes count as grounding."""
    parts = []
    for item in evidence:
        quote = item.get('quote', '')
        source = item.get('source', '')
        if quote and source:
            parts.append(quote)
    return '\n'.join(parts)


INTRO = [r'personal projects?\b', r'\btracks? ai (decisions|projects)', r'texas ai docket',
         r'alaska[ .]?ai\b', r'\bmy (public )?website\b']


def introduces_project(text):
    low = text.lower()
    return any(re.search(rx, low) for rx in INTRO)


def ngrams(text, n=5):
    toks = [w.lower().strip(".,'’") for w in words(text)]
    return {' '.join(toks[i:i + n]) for i in range(len(toks) - n + 1)}


def check(caption, evidence=None, posts=None):
    problems = []
    text = caption.replace('\r\n', '\n').strip()
    low = text.lower()

    for ch, name in BANNED_CHARS.items():
        if ch in text:
            problems.append('banned character, ' + name)
    if any(is_emoji(ch) for ch in text):
        problems.append('emoji present')
    if '#' in text:
        problems.append('hashtag present')

    count = len(words(text))
    if count > MAX_WORDS:
        problems.append('too long, %d words (max %d)' % (count, MAX_WORDS))

    first_para = text.split('\n', 1)[0]
    if len(first_para) < MIN_OPENING_CHARS:
        problems.append('opening paragraph is %d characters before a line break (needs %d)'
                        % (len(first_para), MIN_OPENING_CHARS))
    first_sentence = re.split(r'(?<=[.!?])\s', text, maxsplit=1)[0]
    if first_sentence.rstrip().endswith('?') or '?' in text[:MIN_OPENING_CHARS]:
        problems.append('question used as the hook')

    for stem in BANNED_WORD_STEMS:
        if re.search(r'\b' + stem + r'\b', low):
            problems.append('banned word, pattern')
    for rx in CONTRAST:
        if re.search(rx, low):
            problems.append("banned construction, it's not X it's Y")
            break
    for phrase in SLOP:
        if re.search(r'(?<![\w-])' + re.escape(phrase) + r'(?![\w-])', low):
            problems.append('slop phrase, ' + phrase)
    for term in PRIVATE:
        if re.search(r'(?<![\w-])' + re.escape(term), low):
            problems.append('private or work term, ' + term)

    for term in JARGON:
        tail = r'(?![\w-])' if term[-1].isalpha() and term not in ('retriev', 'orchestrat') else ''
        if re.search(r'(?<![\w-])' + re.escape(term) + tail, low):
            problems.append('insider word from inside the project, ' + term)
    commas = text.count(',')
    if count and commas * 100.0 / count > MAX_COMMAS_PER_100_WORDS:
        problems.append('too many commas, %d in %d words (max %d per 100)' % (commas, count, MAX_COMMAS_PER_100_WORDS))

    urls = URL.findall(text)
    if len(urls) > 1:
        problems.append('more than one link')
    for u in urls:
        if not any(h in u.lower() for h in ALLOWED_URL_HOSTS):
            problems.append('link to a site that is not the owner\'s, ' + u)

    if evidence is not None:
        grounded = evidence_text(evidence)
        ev_numbers = {norm_number(t) for t in NUMBER.findall(grounded)}
        ev_low = grounded.lower()
        for token in NUMBER.findall(text):
            n = norm_number(token)
            if n and n not in ev_numbers and n not in ev_low:
                problems.append('number not found in evidence quotes, ' + token)
        if not grounded.strip():
            problems.append('evidence has no quotes with sources')

    if posts and introduces_project(text):
        last = [p for p in posts if p.get('caption')][-1:]
        if last and introduces_project(last[0]['caption']):
            problems.append('introduces the project again right after the %s post did' % last[0].get('date', '?'))

    if posts:
        opening = ' '.join(w.lower() for w in words(text)[:8])
        mine = ngrams(text)
        for post in posts[-12:]:
            old = post.get('caption', '')
            if not old:
                continue
            if ' '.join(w.lower() for w in words(old)[:8]) == opening:
                problems.append('opening repeats an earlier post, ' + post.get('date', '?'))
            shared = mine & ngrams(old)
            if len(shared) >= 3:
                problems.append('reuses %d five-word runs from the %s post' % (len(shared), post.get('date', '?')))
    return problems


GOOD = (
    "For a week, the AI system I built told me each morning everything was working. It was wrong the whole "
    "time. My public website tracks AI projects across Texas and answers people's questions. When someone "
    "asked about construction in their county, it quietly stopped reading that county's records, in 58 of 61 "
    "counties.\n\n"
    "Its daily checkup only graded the average, which barely moved. Underneath, those answers went from using "
    "the right records every time to about 1 in 20.\n\n"
    "AI lies until you enforce it. Now every new check has to catch the real failure before I trust it. If an "
    "AI tool in your business says all is well, make it prove it can catch something first.\n\n"
    "A warning light you've never seen turn on is a sticker."
)
GOOD_EVIDENCE = [{
    'source': 'Talonsturgill/TexasAIDocket knowledge/shared/GATE_LESSONS.md lesson 73',
    'quote': 'A whole family of questions went dark for a week. Fifty eight of sixty one (58 of 61) county '
             'construction questions. construction n=61 sent 4.9% (about 1 in 20).',
}]


def self_test():
    failures = []

    def must_fail(label, caption, evidence=GOOD_EVIDENCE, posts=None, expect=None):
        found = check(caption, evidence, posts)
        hit = [p for p in found if expect is None or expect in p]
        if not hit:
            failures.append('gate stayed green on ' + label)

    good = check(GOOD, GOOD_EVIDENCE)
    if good:
        failures.append('known-good post failed, ' + '; '.join(good))
    must_fail('em dash', GOOD.replace('barely moved.', 'barely moved \u2014 mostly.'), expect='em dash')
    must_fail('semicolon', GOOD.replace('barely moved.', 'barely moved; it slid.'), expect='semicolon')
    must_fail('colon', GOOD.replace('barely moved.', 'barely moved: it slid.'), expect='colon')
    must_fail('pattern', GOOD.replace('a sticker', 'a pattern'), expect='pattern')
    must_fail('contrast', GOOD.replace("A warning light you've never seen turn on is a sticker.",
                                       "It's not a warning light, it's a sticker."), expect='construction')
    must_fail('emoji', GOOD + ' \U0001F680', expect='emoji')
    must_fail('question hook', 'Ever wonder why tests lie? ' + GOOD, expect='question')
    must_fail('short opening', 'Short.\n\n' + GOOD, expect='opening paragraph')
    must_fail('length', GOOD + (' more words here' * 30), expect='too long')
    must_fail('slop', GOOD.replace('quietly stopped', 'seamlessly stopped'), expect='slop')
    must_fail('private', GOOD.replace('My public website', 'My Redhawk website'), expect='private')
    must_fail('ungrounded number', GOOD.replace('58 of 61', '57 of 61'), expect='number not found')
    must_fail('foreign link', GOOD + ' https://example.com/x', expect='link to a site')
    must_fail('hashtag', GOOD + ' #AI', expect='hashtag')
    must_fail('repeat', GOOD, posts=[{'date': '2026-12-02', 'caption': GOOD}], expect='repeats')
    must_fail('loop reference', GOOD.replace('the AI system I built', 'the adversarial loop I built'), expect='slop')
    must_fail('insider word', GOOD.replace('daily checkup', 'test harness'), expect='insider word')
    must_fail('commas', GOOD.replace('It was wrong the whole time.', 'It was, frankly, wrong, again, and again, the whole time.'), expect='commas')
    must_fail('insider word, ask box', GOOD.replace("answers people's questions", 'has an ask box'), expect='insider word')
    must_fail('project intro twice in a row', GOOD.replace('My public website', 'One of my personal projects'),
              posts=[{'date': '2026-12-02', 'caption': 'One of my personal projects is a team of agents.'}],
              expect='introduces the project')
    if check(GOOD.replace('My public website tracks AI projects across Texas and', 'It'),
             GOOD_EVIDENCE, [{'date': '2026-12-02', 'caption': 'One of my personal projects is a team of agents.'}]):
        failures.append('caption with no project intro failed after a post that had one')
    if failures:
        print('SELF-TEST FAILED')
        for f in failures:
            print(' -', f)
        return 1
    print('self-test passed, %d red cases and 2 green cases' % 20)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--self-test', action='store_true')
    ap.add_argument('--caption')
    ap.add_argument('--evidence')
    ap.add_argument('--posts')
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.caption or not a.evidence:
        ap.error('--caption and --evidence are required')
    st = self_test()
    if st:
        return st
    caption = Path(a.caption).read_text(encoding='utf-8')
    evidence = json.loads(Path(a.evidence).read_text(encoding='utf-8'))
    posts = json.loads(Path(a.posts).read_text(encoding='utf-8')) if a.posts else []
    problems = check(caption, evidence, posts)
    if problems:
        print('COPY GATE RED')
        for p in problems:
            print(' -', p)
        return 1
    print('COPY GATE GREEN, %d words' % len(words(caption)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
