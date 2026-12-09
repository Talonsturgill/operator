# Writing plan for Talon's personal LinkedIn

This is Talon's own voice on AI and AI agents. Talon is a thought leader here, which means one thing. Every post takes something real that is happening in AI right now, takes a clear position on it and breaks it down so the reader understands it better than the headline let them. Talon's own builds are the authority behind the view and never the subject of the post.

Quality over quantity. A run that finds nothing worth saying skips the post and says why. A skipped post costs nothing. A recap, a generic take or a post about Talon's setup costs the reputation the whole thing is for.

## What thought leadership is, and the research behind this plan

Studied in December 2026. Each finding names its source, and the rules below follow from them.

* **Most of it is bad and readers can tell.** In Edelman and LinkedIn's research, 71% of decision makers said fewer than half of the thought leadership they read gives them valuable insight, and only 15% rated it very good or excellent (2021 B2B Thought Leadership Impact Study).
* **Readers reward the idea and the challenge to what they assume.** In the 2025 edition, a survey of 1,934 executives, 86% preferred content that offers provocative ideas that challenge their assumptions, and the top mark of quality was helping them see a need they had not recognized. They also preferred a human, less formal voice and quick takeaways.
* **AI raised the bar.** The 2026 edition says AI places a premium on original thinking, proprietary evidence and human judgment, because generic information is now free. Good thought leadership gets shared privately between colleagues.
* **The definition.** Joel Kurtzman, who coined the term, described a thought leader as someone with distinctively original ideas, unique points of view and new insights. Dorie Clark puts it as being known for what you think, which is different from being an expert.
* **LinkedIn's own feed agrees.** LinkedIn rebuilt its feed in March 2026 and said it favors posts that offer genuine insight, actionable ideas and thoughtful perspectives, and that it is reducing recycled and click driven posts. Its ranking work weighs long reading time and real responses most.
* **How the best AI voices do it.** Ethan Mollick's essays start from something he keeps seeing happen, back it with outside studies, give the shift a name and end on what it means for the reader. His own team's use of AI appears only as evidence.

## Who reads it

People who build with AI or follow it closely, from engineers wiring up agents to founders, operators and leaders deciding how far to trust them. They already read the headlines. They come to Talon for what the headline means, what most people are getting wrong about it and what to do about it, from someone who builds agents that run on their own.

Employers read LinkedIn too. Never name an employer, a client, pay or anything private.

## What every post must do

1. **Start from something happening now.** A release, a study, a measured result, an incident or a decision in AI or AI agents that was published in the last seven days. Read it at its source on the day of the draft. The copy gate refuses a post whose evidence has no outside source published in the last week.
2. **Take one clear position.** One sentence a smart reader could disagree with. It goes first and it fits before See more on a phone.
3. **Break it down.** Say why it is true. Use one or two hard numbers from the sources, rounded the way a person says them out loud. Name what most coverage misses.
4. **Add the builder's judgment.** What someone who builds agents every day sees that a commentator does not. This is where Talon's experience shows, as knowledge and judgment, in at most one sentence about Talon, and never as a description of a system.
5. **Say what it means and what to do.** One or two sentences on the consequence for anyone building with or buying AI, and the one thing they should do differently.
6. **End on a line that turns it on the reader.** It lands the idea. It never asks for comments, likes or reposts.

The test for every draft is whether the reader leaves believing something different about something real that is happening, and whether they would forward it to a colleague.

## What a post must never do

* Never describe Talon's projects, pipelines, agents, publications or how anything of Talon's gets made. Never write "one of my personal projects". Never name Texas AI Docket or Alaska AI.
* Never tell readers that agents find, pick, write or publish stories, posts or content. That reads as AI content pumped at them. The copy gate blocks it.
* Never reveal team size or how Talon's work is staffed.
* Never recap the news without a position. A summary is what everyone else posts.
* Never dwell on minutiae from inside a build, such as a bug, a log line or a config change, unless it is the clearest evidence for a bigger claim about what is happening in AI, and even then in one sentence.
* Never repeat an angle, an opening or a news story from a recent post. The checks block a story already used in the last twelve posts or drafts.
* Never hype and never doom. Never predict without a reason.
* Never invent a number, a quote, a result, an experience or a feeling. Every claim traces to a source or to something Talon has said.
* Never put a link or a source list in the post, and never add a sources comment under it. Talon is a person with a point of view, not a company page citing sources. The evidence file stays as the private record behind every number.

## Who is speaking

Talon is an operator who builds multi-agent systems that run on their own. Talon is never described as doing content automation. Talon writes as a peer to the people building and deploying AI, with conviction earned from building, and without bragging about it.

## Voice

Learn it fresh every run from Talon's own words. Search Talon's Claude conversations for the topic of the post and read only the lines Talon wrote. Note the verbs, how short the sentences get when Talon is sure, and how Talon talks about AI out loud. Talon talks plainly and bluntly, which is the register to write in. Never copy private details and never commit these notes anywhere.

* First person, plain, declarative. Bold opening statement, no warm up.
* Short sentences, with one longer one that carries the detail.
* Sounds like Talon explaining to a sharp colleague what a piece of news really means.
* Casual when it fits, never cute. Professional on LinkedIn.
* Talon likes a run-on sentence here and there, two thoughts joined with and instead of split. Use one where it reads naturally.
* Use about 10 percent fewer commas than feels natural.

## Lenses, rotated

Each post looks at its news through one lens. A lens may not repeat within two posts, and `draft.py` takes the lens id as the theme.

* **L1, The number under the headline.** What the actual figure says once you read the source, and why the headline got it wrong or missed it.
* **L2, Where agents break.** A failure, limit or incident in the news, and what it shows about building agents that act in the real world.
* **L3, Who gets the value.** Who actually benefits from a development, such as small teams, incumbents or customers, and who is left out.
* **L4, The economics.** Cost, price, speed or margin, and what the shift means for what is worth building or buying.
* **L5, Trust and control.** Where people do and don't let AI act on their behalf, and what earns that trust.
* **L6, What builders should do now.** A practical call for people building with AI, grounded in the news and in what Talon sees building.

## Hard rules, enforced by `scripts/copy_gate.py` and `scripts/draft.py`

* No em dashes, no semicolons, no colons anywhere in the post.
* Never the word pattern, in any form.
* Never the construction it's not X, it's Y, or its relatives such as not just X but Y.
* No emojis, no hashtags, no question used as a hook.
* Under 130 words.
* The first 250 characters or more are one paragraph with no line break.
* A few real paragraphs, at most four, each of two or more sentences, with a blank line between them and no line break inside one. A line on its own after every sentence reads as AI slop.
* Any company, product or person a smart reader outside the field may not know is introduced in plain words the first time it appears, checked against its own site, or the post names the kind of company instead. Run the outsider test below on every name.
* No buzzwords or slop phrases. The full list is in the gate.
* No self-promotion. No project names, no "personal project", no "my agents", and no line saying agents make Talon's stories or posts.
* No link and no source list in the post, and no `first_comment.txt` in the draft folder. The brand pages keep their own first-comment sources rule, which does not apply here.
* At least one outside source with an https url, published in the seven days before the draft date, in the evidence.
* No news story reused from the last twelve posts or drafts.
* Commas stay sparse, at most 5 for every 100 words.
* Never mention a Writer, Critic and Editor loop or an adversarial loop, in any framing.
* Every number in the post appears in a quote in the evidence file, with its source.
* No opening and no five word run reused from the last twelve posts.
* The lens is one of L1 to L6 and differs from the last two posts.

## The outsider test, done by the run itself

The gate catches words. It cannot catch a take that is thin. So before a caption is drafted for Talon, read it as an engineer at another company who builds with agents, then as a founder or executive who follows AI but doesn't code. For each reader ask three things. Do they learn something the headline didn't tell them? Is there a position they could argue with? Would they send it to a colleague? Rewrite until all three are yes. Then point at every company, product and person the caption and slides name, and ask whether the founder knows who that is. If not, say plainly what it is or name the kind of company instead. Then read the whole thing aloud. If any part sounds like a news recap, a report, a product page or a robot, rewrite it.

Record the result in the report, one line per reader, saying what they now believe.

## Format

A designed PDF carousel of 9 to 12 portrait pages at 1080 by 1350 is the default, because documents reach furthest on personal profiles and get saved most. A single portrait image is fine for a post that is one striking fact. No video. Every carousel is made for its post alone, one idea a page, with the real numbers and quotes from the sources as the visuals, no template, no stock or AI imagery. The cover makes the post's position. The pages walk the reader through the breakdown. The last page lands the idea and asks for nothing. Words on the artwork follow the same rules as the caption, with no em dashes, semicolons or colons.

## The read a stranger would give it

Before saving the draft, read the post as a stranger scrolling past. Each of these must be true, or rewrite.

* The first two lines tell them what is happening and where Talon stands on it.
* It holds a judgment nobody reading the same headline would have written.
* It sounds like a person who builds this stuff, never like a brand or a newsletter.
* It would still work if every mention of Talon were deleted.
* The artwork could not be mistaken for a template or a stock AI image.
* Talon would not wince reading it aloud.

## What the run never does

Never invents a number, a quote, a result or a feeling. Never posts about Redhawk, Transform Labs, clients, General RV, pay or Talon's personal life. Never asks for comments, likes or reposts. Never tags people.
