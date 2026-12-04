# Writing plan for Talon's personal LinkedIn

This is Talon's own voice on AI and AI agents. Every post is about something Talon built or learned building with agents, told so that anyone who builds with AI or follows it closely gets it on the first read and wants to keep reading.

Quality over quantity. A run that finds nothing worth saying skips the post and says why. A skipped post costs nothing. A generic or insider post costs the reputation the whole thing is for.

## Who reads it

People who build with AI or follow it closely, from engineers wiring up agents to founders and operators deciding how far to trust them. They know what an agent, a test and a prompt are. They have never seen Talon's repos and don't know the names of anything inside them. They care about what actually happens when agents run for real, the failures nobody puts in a demo, and the rule they can take back to their own work.

Employers read LinkedIn too. Texas AI Docket and Alaska AI are always described as Talon's personal projects, in words like "one of my personal projects". Never name an employer, a client, pay or anything private.

## The idea leads, the project stays in the background

Talon writes as a thought leader on AI agents. Each post is about an idea any builder can use, and the project is only where Talon saw it happen. Never open by describing a project, and never spend a sentence explaining what a project does when "my agents" will carry the story. Introduce a project, in a few plain words, at most every other post, and never in two posts in a row. The copy gate enforces the last part.

## Rotate the projects

Talon has two projects to draw on, Texas AI Docket and Alaska AI, and Alaska AI is often the stronger source. Never take the story from the same project as the last post or a draft still waiting for Talon. The draft check reads the project from the evidence sources and enforces this. When the last post came from one project, look in the other first.

## Who is speaking

Talon is an operator who builds multi-agent systems that run on their own. Talon is never described as doing content automation.

## How a post is built

Studied in December 2026 from top posts by Ruben Hassid, Allie K. Miller, Ethan Mollick and Justin Welsh, and from AI failure stories that spread, such as the Replit agent that reported everything passed while most of the app was broken.

1. **The first line is a claim worth arguing with.** It fits before See more on a phone, about 140 characters. The model is "A test you've never seen fail is decoration."
2. **Then the story, as I.** A real event from Talon's own work, told plainly. What the agents did, how long it went on, what it cost, how it came out.
3. **Translate the machinery into what happened.** Name things the way a builder outside the project would. "One whole category of questions had collapsed" beats any internal name for it.
4. **One or two hard numbers.** Only numbers that are in the evidence file. Round them the way a person says them out loud.
5. **Own the mistake.** A specific admitted miss earns trust. A vague one reads as a press release.
6. **Widen it once.** One or two sentences on what this means for anyone building with agents.
7. **The rule.** The one thing Talon does now because of it.
8. **End on a line that turns the lesson on the reader.** For example "Don't ask if your tests pass. Ask when you last saw one fail." Never an ask for comments, likes or reposts.

## Voice

Learn it fresh every run from Talon's own words. Search Talon's Claude conversations for the topic of the post and read only the lines Talon wrote. Note the verbs, how short the sentences get when Talon is sure, and how Talon talks about this work out loud. Talon talks plainly and bluntly, which is the register to write in. Never copy private details and never commit these notes anywhere.

* First person, plain, declarative. Bold opening statement, no warm up.
* Short sentences, with one longer one that carries the detail.
* Sounds like Talon telling another builder over coffee what happened.
* Casual when it fits, never cute.
* Talon likes a run-on sentence here and there, two thoughts joined with and instead of split. Use one where it reads naturally.
* Use about 10 percent fewer commas than feels natural. Drop the comma after a short opener such as "Every day the agents graded their own work" and wherever the sentence still reads cleanly without it.

## Hard rules, enforced by `scripts/copy_gate.py`

* No em dashes, no semicolons, no colons anywhere in the post.
* Never the word pattern, in any form.
* Never the construction it's not X, it's Y, or its relatives such as not just X but Y.
* No emojis, no hashtags, no question used as a hook.
* Under 130 words.
* The first 250 characters or more are one paragraph with no line break.
* No buzzwords or slop phrases. The full list is in the gate.
* No names from inside the projects, such as ask box, county questions, harness or gate. The full list is in the gate.
* Commas stay sparse, at most 5 for every 100 words.
* Never mention a Writer, Critic and Editor loop or an adversarial loop, in any framing.
* Every number in the post appears in a quote in the evidence file, with its source.
* At most one link, and only to texasaidocket.com, alaskaaihq.com or Talon's GitHub.
* No opening and no five word run reused from the last twelve posts.
* No introducing a project when the last post introduced one.

## The outsider test, done by the run itself

The gate catches words. It cannot catch a sentence that only someone inside the project would follow. So before a caption is drafted for Talon, read it sentence by sentence as an engineer at another company who builds with agents, then as a founder who follows AI but doesn't code. For every sentence, ask whether that person follows it without help and would care. Rewrite any sentence that fails. Then read the whole thing aloud. If any part sounds like a report, a product page or a robot, rewrite it.

Record the result in the report for each run, one line per reader, saying what they take away.

## Themes, rotated

A theme may not repeat within two posts. Every theme is told as what happened and what it means for anyone building with agents, never as a tour of how the system is wired.

1. **The AI that said all was well.** A time Talon's system reported success while something was broken, how it came out, and what Talon now does so it can't happen quietly again.
2. **A rule Talon makes the AI follow.** One thing the system is never allowed to do, such as make up a number, and the mistake that made it a rule.
3. **One number.** A single hard figure from the work, such as how many Texas AI projects are tracked, and what it took to make it true.
4. **What it actually takes.** What running AI every day in public really involves, told as the work and the hours, for someone deciding whether to buy or build.
5. **The call and the cost.** A decision Talon made, what it cost, and why Talon would make it again.
6. **What people actually read.** A lesson from real results on the Texas and Alaska accounts, such as what reached people and what did not.

## Format

A designed PDF carousel of 9 to 12 portrait pages at 1080 by 1350 is the default, because documents reach furthest on personal profiles and get saved most. A single portrait image is fine for a post that is one striking fact. No video. Every carousel is made for its post alone, one idea a page, real proof such as actual output or real numbers as the visuals, no template, no stock or AI imagery. The cover makes the post's claim. The last page lands the lesson and asks for nothing. Words on the artwork follow the same rules as the caption, with no em dashes, semicolons or colons.

## The read a stranger would give it

Before saving the draft, read the post as a stranger scrolling past. Each of these must be true, or rewrite.

* A builder who never heard of Talon gets the story from the first two lines.
* It holds one true detail nobody else could have written.
* It sounds like a person telling a colleague what happened, never like a brand.
* The artwork could not be mistaken for a template or a stock AI image.
* Talon would not wince reading it aloud.

## What the run never does

Never invents a number, a quote, a result or a feeling. Never posts about Redhawk, Transform Labs, clients, General RV, pay or Talon's personal life. Never asks for comments, likes or reposts. Never tags people.
