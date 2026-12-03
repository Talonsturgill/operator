# Talon's personal LinkedIn

One post every three days on Talon Sturgill's personal LinkedIn profile, about the multi-agent systems Talon builds. Each post is written from what actually happened in Talon's repos that week and carries a piece of artwork made for that post alone.

Posting is switched off. Runs draft and report until `state/linkedin/config.json` has `posting_enabled` set to true, which happens only on Talon's say so.

## How it works

A Claude Code routine runs every three days with this repo attached and follows `ROUTINE.md`.

1. It reads Talon's recent commits, merged pull requests, run records and bug records across the Texas AI Docket and Alaska AI repos, what reached people on the brand accounts, and Talon's own words in Talon's Claude sessions.
2. It picks one story and a theme that did not run in the last two posts.
3. It writes the caption and runs `scripts/copy_gate.py`, which enforces Talon's writing rules, blocks insider words a business owner would not know, blocks slop phrases and private topics, and requires every number to be quoted in an evidence file.
4. It picks an art direction the art gate allows from `art_directions.json`, writes a brand new render script, and runs `scripts/art_gate.py`, which refuses a repeated direction, medium, palette or composition and compares the image against the last six posts.
5. `scripts/publish.py` re-runs both gates and posts to Talon's personal profile through Upload-Post with `target_linkedin_page_id=personal`.
6. It commits the post record, the art log and a thumbnail so the next run can avoid both.

Both gates test themselves first by feeding known-bad input and requiring a red result. CI runs those self-tests on every change.

## Schedule

Cron `0 14 */3 * *`, 8 AM Central on every third day of the month. The run also refuses to post within two days of the last post, so the month boundary never produces back-to-back posts.

## Where it runs

The routine needs the Claude cloud environment that already holds the Upload-Post network secret for the brand pipelines, plus the GitHub and Upload-Post connectors and session search. Without the secret the publisher cannot reach Upload-Post and the run reports that.

## Files

| Path | What |
|---|---|
| `ROUTINE.md` | The routine prompt |
| `WRITING_PLAN.md` | Voice, themes, rules and the stranger test |
| `art_directions.json` | 28 distinct art directions |
| `scripts/copy_gate.py` | Caption gate with self-test |
| `scripts/art_gate.py` | Artwork gate with self-test |
| `scripts/publish.py` | Gated publisher to the personal profile |
| `renders/` | One render script per published post |
| `../state/linkedin/` | Config, post record, art log and thumbnails |
