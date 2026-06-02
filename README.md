# Operator

This repository is the memory for the Operator routine, a daily strategic brief that runs as a fresh Claude Code session on Anthropic cloud. Each run reads the state in this repo, does its work, and writes state back so the next run is sharper than the last.

## What is here

* operator-routine.md. The full routine prompt. Paste its contents into the prompt field when you create the Routine in Claude Code.
* state/operator/seen.json. The dedup ledger. Starts empty. The routine appends every item it surfaces so it never repeats itself.
* state/operator/runway.json. Your November 2026 relocation target and milestones. Edit milestones as they change.
* state/operator/outreach-log.json. Relationship targets with last touch dates and cadence. Seeded with your current Alaska contacts.
* state/operator/content-served.json. Content angles already pitched. Starts empty.

## Wire it up

1. Create a new Routine in Claude Code and attach this repo.
2. Connect Gmail and GitHub.
3. Set a scheduled trigger, weekday, around 6am your local time.
4. Paste the contents of operator-routine.md into the prompt field.
5. Run it once manually to seed state, check the Gmail draft, then let it run.

## Maintaining state

The routine commits state changes after every run. If you ever see it repeat itself, the commit step is failing and that is the first thing to check. Judge the system on the action the brief drives, not on the brief itself.
