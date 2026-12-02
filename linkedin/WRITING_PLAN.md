# Writing plan for Talon's personal LinkedIn

Every post is about something Talon built and what it taught him. The reader is an owner, an operator or an agency lead in Texas or Alaska who will one day need someone to build this for them. The post earns that reader's trust by being specific, true and a little surprising.

Quality over quantity. A run that finds nothing worth saying skips the post and says why. A skipped post costs nothing. A generic one costs the reputation the whole thing is for.

## Who is speaking

Talon is an operator who builds. He builds autonomous multi-agent systems, and Texas AI Docket and Alaska AI are the two running in public. He is never described as doing content automation. He never names his employer, his clients, his pay or his private life.

## Voice

Learn it fresh every run from his own words. Search his Claude conversations for the topic of the post and read only the lines he wrote himself. Note how he says things, his verbs, how short his sentences get when he is sure, what he calls his own systems. Never copy private details and never commit these notes anywhere.

What his writing sounds like on LinkedIn.

* First person, plain, declarative. Bold opening statement, no warm up.
* Short sentences next to one longer one that carries the detail.
* Real names of real things. The file is called what it is called. The number is the number.
* Casual and observational when it fits, never cute.
* Ends on a line that lands, a rule he lives by or the plain consequence. Never a call to comment.

## Hard rules, enforced by `scripts/copy_gate.py`

* No em dashes, no semicolons, no colons anywhere in the post.
* Never the word pattern, in any form.
* Never the construction it's not X, it's Y, or its relatives such as not just X but Y.
* No emojis, no hashtags, no question used as a hook.
* Under 130 words.
* The first 250 characters or more are one paragraph with no line break.
* No buzzwords or slop phrases. The full list is in the gate.
* Never mention a Writer, Critic and Editor loop or an adversarial loop, in any framing.
* Every number in the post appears in a quote in the evidence file, with its source.
* At most one link, and only to texasaidocket.com, alaskaaihq.com or his GitHub.
* No opening and no five word run reused from the last twelve posts.

## Themes, rotated

A theme may not repeat within two posts.

1. **The bug that shipped green.** A fault that passed every check, how it was found, and the gate that now catches it. Source is GATE_LESSONS and the run records.
2. **A rule the machine enforces.** One law of the system and the failure that made it law. Examples are the ownership map and numbers computed never generated.
3. **One number.** A single hard figure from the work, such as counties covered or bills tracked, and what it took to make it true.
4. **Teardown.** How one pipeline is wired, which agent owns which lane, where the gates sit. Best as a document carousel.
5. **The call and the cost.** A decision he made, what it cost, and why he would make it again. Source is merged PRs and his own words.
6. **What the audience did.** A lesson from real results on the brand accounts, such as which formats reached people and which did not.

## Format

A single portrait image of 1080 by 1350 is the default, because single images get the most engagement per post on personal profiles. A teardown may be a designed PDF carousel instead, at most one post in three. No video, because video reach on personal profiles has fallen.

## The read a stranger would give it

Before publishing, read the post as a stranger scrolling past. Each of these must be true, or rewrite.

* Someone who never heard of him learns one concrete thing.
* Nothing in it could have been written without access to his repos.
* It sounds like a person telling a colleague what happened, not like a brand.
* The artwork could not be mistaken for a template or a stock AI image.
* He would not wince reading it aloud.

## What the run never does

Never invents a number, a quote, a result or a feeling. Never posts about Redhawk, Transform Labs, clients, General RV, pay or his personal life. Never asks for comments, likes or reposts. Never tags people.
