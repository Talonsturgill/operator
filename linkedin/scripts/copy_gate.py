#!/usr/bin/env python3
"""Copy gate for Talon's personal LinkedIn posts.

A post goes out only if this gate passes. It checks the owner's writing rules,
the slop phrases LinkedIn now buries, privacy lines, grounding of every number
in the evidence file, the news the post breaks down (a real outside source
published in the last week), self-promotion the owner ruled out, the layout (a few
real paragraphs of two or more sentences, no links or source lists), and repetition
against the posts already published.

    python3 linkedin/scripts/copy_gate.py --self-test
    python3 linkedin/scripts/copy_gate.py --caption caption.txt --evidence evidence.json \
        --posts state/linkedin/posts.json --today 2026-12-09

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
# Owner rule, Dec 9 2026: "so much spacing looks very like AI slop. I want my post to look like a human
# wrote it." A post is a few real paragraphs, each of two or more sentences, with no line break inside one.
MIN_SENTENCES_PER_PARAGRAPH = 2
MAX_PARAGRAPHS = 4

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

# Owner rule, Dec 9 2026. The personal profile is thought leadership on what is happening in AI.
# A post never introduces or names Talon's projects and never tells readers that agents find,
# pick, write or publish stories or posts, because that reads as AI content pumped at them.
SELF_PROMO = [
    'personal project', 'side project', 'texas ai docket', 'texasaidocket', 'alaska ai', 'alaskaaihq',
    'my publication', 'my pipeline', 'my newsroom', 'my agents', 'my bots', 'my website',
    'my channels', 'my content', 'my posts', 'my brand', 'my startup',
]
AGENTS_MAKE_CONTENT = re.compile(
    r'\b(agents?|bots?|ai|models?|pipelines?)\b[^.!?\n]{0,60}?\b(hunt|find|pick|choose|write|draft|post|publish'
    r'|produce|generate|make|cover|lead)\w*\b[^.!?\n]{0,40}?\b(stor(?:y|ies)|posts?|headlines?|videos?|content'
    r'|articles?|carousels?)\b')

# Owner rule, Dec 9 2026: "I'm a personal thought leader. not a company page citing sources." A personal post
# holds no link and no source list, and no sources comment goes under it. The evidence file stays as the
# private grounding for every number. The brand pages keep their own first-comment sources rule.
SOURCE_LINE = re.compile(r'^\s*(sources?|via|references?|links?)\b', re.I | re.M)
OWN_HOSTS = ('texasaidocket.com', 'alaskaaihq.com', 'github.com/talonsturgill', 'claude.ai')
NEWS_MAX_AGE_DAYS = 7    # a post breaks down something that happened in the last week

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


def news_items(evidence):
    """Evidence items that come from an outside source with a link, not from Talon's own work."""
    out = []
    for e in evidence or []:
        url = str(e.get('url', ''))
        if url.startswith('https://') and e.get('quote') and not any(h in url.lower() for h in OWN_HOSTS):
            out.append(e)
    return out


def news_problems(evidence, today):
    """The post must break down something real that happened in the last week, read at its source."""
    import datetime as dt
    day = dt.date.fromisoformat(str(today))
    fresh = []
    for e in news_items(evidence):
        try:
            pub = dt.date.fromisoformat(str(e.get('published', ''))[:10])
        except ValueError:
            continue
        if 0 <= (day - pub).days <= NEWS_MAX_AGE_DAYS:
            fresh.append(e)
    if not news_items(evidence):
        return ['evidence has no outside source with an https url, the post must break down real AI news']
    if not fresh:
        return ['no outside source was published in the %d days before %s, the news is stale'
                % (NEWS_MAX_AGE_DAYS, today)]
    return []


def source_urls(evidence):
    seen = []
    for e in news_items(evidence):
        if e['url'] not in seen:
            seen.append(e['url'])
    return seen


def ngrams(text, n=5):
    toks = [w.lower().strip(".,'’") for w in words(text)]
    return {' '.join(toks[i:i + n]) for i in range(len(toks) - n + 1)}


def sentences(paragraph):
    return [x for x in re.split(r'(?<=[.!?])\s+', paragraph.strip()) if x.strip()]


def paragraph_problems(text):
    """A few real paragraphs, each of two or more sentences. Blocks the one-line-per-paragraph layout
    and lines stacked under each other with single line breaks."""
    probs = []
    paras = [x for x in re.split(r'\n\s*\n', text) if x.strip()]
    if len(paras) > MAX_PARAGRAPHS:
        probs.append('too many paragraphs, %d (a post is a few real paragraphs, max %d)' % (len(paras), MAX_PARAGRAPHS))
    for i, para in enumerate(paras, 1):
        if '\n' in para.strip():
            probs.append('line break inside paragraph %d, write it as one block of sentences' % i)
        n = len(sentences(para))
        if n < MIN_SENTENCES_PER_PARAGRAPH:
            probs.append('one-sentence paragraph, paragraph %d needs %d or more sentences'
                         % (i, MIN_SENTENCES_PER_PARAGRAPH))
    return probs


def check(caption, evidence=None, posts=None, today=None):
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
    problems += paragraph_problems(text)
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

    for u in URL.findall(text):
        problems.append('link in the post text, a personal post carries no links or sources, ' + u)
    if SOURCE_LINE.search(text):
        problems.append('source list in the post, a personal post carries no sources')

    for term in SELF_PROMO:
        if re.search(r'(?<![\w-])' + re.escape(term), low):
            problems.append('self-promotion the owner ruled out, ' + term)
    for sentence in re.split(r'(?<=[.!?])\s+|\n+', low):
        m = AGENTS_MAKE_CONTENT.search(sentence)
        own = re.search(r"\b(i|i'm|i've|my|we|we're|our|me|us)\b", sentence)
        bare_count = re.match(r'\s*(six|five|four|three|two|\d+)\s+(research\s+)?agents?\b', sentence)
        if m and (own or bare_count):
            problems.append('tells readers AI makes the owner\'s content, ' + m.group(0))
            break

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
        if today:
            problems += news_problems(evidence, today)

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
    "Shoppers now trust AI agents more than their best friends and almost none of them let the agent pay. "
    "Accenture asked 25,590 people and 74% said they would trust a personal agent over their best friend to "
    "buy for them. Agents still handled under 0.5% of the holiday transactions at Adyen, a payments company "
    "that serves big retailers.\n\n"
    "The gap sits at the moment the agent spends the money. A third of shoppers would hand over the decision "
    "if they could approve the choice before the charge.\n\n"
    "Builders who want agents to act should spend the next year on that approval step. Make the yes easy and "
    "the rest follows."
)
GOOD_EVIDENCE = [
    {'source': 'Accenture, Talk to my AI agent', 'url': 'https://www.accenture.com/us-en/insights/consulting/talk-my-ai-agent',
     'published': '2026-06-11',
     'quote': 'surveyed a representative sample of 25,590 consumers in 16 countries. nearly three in four (74%) '
              'would trust a personal AI agent more than their best friend. one in three (32%) are ready to hand '
              'over purchase decisions'},
    {'source': 'Adyen, retail trends from Black Friday Cyber Monday 2026',
     'url': 'https://www.adyen.com/knowledge-hub/retail-trends-bfcm-2026', 'published': '2026-12-02',
     'quote': "agentic commerce accounted for less than 0.5% of all transactions on Adyen's platform."},
]
GOOD_TODAY = '2026-12-09'


def self_test():
    failures = []
    reds = [0]

    def must_fail(label, caption, evidence=GOOD_EVIDENCE, posts=None, expect=None, today=GOOD_TODAY):
        reds[0] += 1
        found = check(caption, evidence, posts, today)
        hit = [p for p in found if expect is None or expect in p]
        if not hit:
            failures.append('gate stayed green on ' + label)

    good = check(GOOD, GOOD_EVIDENCE, None, GOOD_TODAY)
    if good:
        failures.append('known-good post failed, ' + '; '.join(good))
    must_fail('em dash', GOOD.replace('spends the money.', 'spends the money \u2014 mostly.'), expect='em dash')
    must_fail('semicolon', GOOD.replace('spends the money.', 'spends the money; it slid.'), expect='semicolon')
    must_fail('colon', GOOD.replace('spends the money.', 'spends the money: it slid.'), expect='colon')
    must_fail('pattern', GOOD.replace('the rest follows', 'the pattern follows'), expect='pattern')
    must_fail('contrast', GOOD.replace('Make the yes easy and the rest follows.',
                                       "It's not the model, it's the yes."), expect='construction')
    must_fail('emoji', GOOD + ' \U0001F680', expect='emoji')
    must_fail('question hook', 'Ever wonder why agents never pay? ' + GOOD, expect='question')
    must_fail('short opening', 'Short.\n\n' + GOOD, expect='opening paragraph')
    must_fail('length', GOOD + (' more words here' * 30), expect='too long')
    must_fail('slop', GOOD.replace('spend the next year', 'seamlessly spend the next year'), expect='slop')
    must_fail('private', GOOD.replace('Builders who want', 'Redhawk builders who want'), expect='private')
    must_fail('ungrounded number', GOOD.replace('25,590', '25,591'), expect='number not found')
    must_fail('any link', GOOD + ' https://www.adyen.com/x', expect='link in the post')
    must_fail('own link', GOOD + ' texasaidocket.com', expect='link in the post')
    must_fail('hashtag', GOOD + ' #AI', expect='hashtag')
    must_fail('repeat', GOOD, posts=[{'date': '2026-12-02', 'caption': GOOD}], expect='repeats')
    must_fail('loop reference', GOOD.replace('Builders who want', 'Adversarial builders who want'), expect='slop')
    must_fail('insider word', GOOD.replace('that approval step', 'that approval gate'), expect='insider word')
    must_fail('commas', GOOD.replace('spends the money.', 'spends, frankly, the money, again, and again, and again.'),
              expect='commas')
    must_fail('personal project', GOOD.replace('Builders who want', 'In one of my personal projects builders who want'),
              expect='self-promotion')
    must_fail('project name', GOOD.replace('Builders who want', 'At Alaska AI builders who want'), expect='self-promotion')
    must_fail('agents make the content', GOOD.replace('Make the yes easy and the rest follows.',
              'My research agents hunt AI stories every morning.'), expect='makes the owner')
    must_fail('agents pick the lead', GOOD.replace('Make the yes easy and the rest follows.',
              'Six agents pick which story can lead the day.'), expect='makes the owner')
    must_fail('no outside source', GOOD, evidence=[{'source': 'Talonsturgill/TexasAIDocket README',
              'quote': GOOD_EVIDENCE[0]['quote'] + ' ' + GOOD_EVIDENCE[1]['quote']}], expect='no outside source')
    must_fail('stale news', GOOD, today='2026-12-20', expect='stale')
    must_fail('one-sentence paragraphs', GOOD.replace('. A third', '.\n\nA third').replace(
        'step. Make', 'step.\n\nMake'), expect='one-sentence paragraph')
    must_fail('stacked lines', GOOD.replace('. A third', '.\nA third'), expect='line break inside')
    must_fail('too many paragraphs', GOOD + '\n\nOne more block here. It adds a second sentence.\n\n'
              'And another block. With two sentences.', expect='too many paragraphs')
    must_fail('source list', GOOD + ' Sources are Accenture and Adyen.\n\nSources. Accenture and Adyen.',
              expect='source list')
    if paragraph_problems('One sentence here. Then 0.5% of sales. Then a third.'):
        failures.append('a decimal inside a sentence split a paragraph')
    if check(GOOD.replace('Make the yes easy and the rest follows.',
                          'OpenAI says its agents can now write and publish posts.'), GOOD_EVIDENCE, None, GOOD_TODAY):
        failures.append('news about other companies\' agents writing posts was blocked')
    if failures:
        print('SELF-TEST FAILED')
        for f in failures:
            print(' -', f)
        return 1
    print('self-test passed, %d red cases and 3 green cases' % reds[0])
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--self-test', action='store_true')
    ap.add_argument('--caption')
    ap.add_argument('--evidence')
    ap.add_argument('--posts')
    ap.add_argument('--today', help='YYYY-MM-DD, the draft date, so the news can be checked for age')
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
    import datetime as dt
    problems = check(caption, evidence, posts, a.today or dt.date.today().isoformat())
    if problems:
        print('COPY GATE RED')
        for p in problems:
            print(' -', p)
        return 1
    print('COPY GATE GREEN, %d words' % len(words(caption)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
