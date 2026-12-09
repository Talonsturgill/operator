# Talon's personal LinkedIn

Drafts for Talon Sturgill's personal LinkedIn profile, thought leadership on AI and AI agents. Each draft takes something that happened in AI in the last week, takes a clear position on it and breaks it down, and carries a PDF carousel made for that post alone.

Nothing posts on its own. A run saves the draft and stops. The draft goes out only after Talon says yes to that exact caption and carousel, as `PUBLISH_ON_YES.md` describes.

## How it works

A Claude Code routine runs every three days with this repo attached and follows `ROUTINE.md`.

1. It records any approved drafts that have since gone out, then reads the last week of AI news at its sources and Talon's own words in Talon's Claude sessions.
2. It picks one story and a lens that did not run in the last two posts or in a draft still waiting, and a story no recent post used.
3. It writes the caption as a few real paragraphs and runs `scripts/copy_gate.py`, which enforces Talon's writing rules, blocks slop phrases, private topics, self-promotion, one-sentence paragraphs, and links or source lists in the post, requires fresh outside news, and requires every number to be quoted in an evidence file.
4. It picks an art direction the art gate allows from `art_directions.json`, writes a brand new render script and builds a 9 to 12 page carousel, as PNG pages and one PDF.
5. `scripts/draft.py save` checks the folder (caption, evidence, page count and size, PDF pages and title, the words on the slides, and the cover against the last six posts), marks it awaiting approval and logs the cover art. It has no network code and cannot post.
6. It commits the post record and art log so the next run can avoid both, and reports the draft for Talon's yes.

The gates test themselves first by feeding known-bad input and requiring a red result. CI runs those self-tests on every change and fails if any script in `linkedin/scripts` gains a publish call.

## Drafts

Each draft is built in a `post-N/` folder with `caption.txt`, `evidence.json`, `draft.json` and `carousel/`, under `/mnt/project-files/linkedin/` when the session has that folder and in the run's own home folder otherwise. `preview.py build` turns it into a private preview page, the only place a scheduled run's draft lives, and `state/linkedin/drafts.json` lists each page without its caption, because this repo is public. When a draft goes out, `PUBLISH_ON_YES.md` verifies the files against the page and `draft.py mark` adds the post to `state/linkedin/posts.json`.

## Schedule

Every third day. A run refuses to draft within two days of the last post.

## Files

| Path | What |
|---|---|
| `ROUTINE.md` | The routine prompt, draft only |
| `PUBLISH_ON_YES.md` | How a draft is published after Talon's yes |
| `WRITING_PLAN.md` | What thought leadership is, voice, lenses, rules and the stranger test |
| `art_directions.json` | 29 distinct art directions |
| `scripts/copy_gate.py` | Caption gate with self-test |
| `scripts/art_gate.py` | Artwork gate with self-test |
| `scripts/draft.py` | Draft checker and saver with self-test, never publishes |
| `../state/linkedin/` | Config, post record, art log and thumbnails |
