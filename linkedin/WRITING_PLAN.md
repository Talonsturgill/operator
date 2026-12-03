# Writing plan for Talon's personal LinkedIn

Every post is about something Talon built and what it taught Talon, told so that someone who has never written a line of code gets it on the first read.

Quality over quantity. A run that finds nothing worth saying skips the post and says why. A skipped post costs nothing. A generic or insider post costs the reputation the whole thing is for.

## Who reads it

Owners of small and medium businesses, and people who work in state and local government. They are smart and busy. They have never seen Talon's repos, they do not know what a test, a pipeline or a prompt is, and they do not care how the system is wired. They care about what AI did to a real business or a real public service, what it cost or nearly cost, and what they should do differently with the AI tools they are buying or being sold.

The first post draft failed this reader. It opened on a file name inside a repo and used words like harness, ask box and county questions. Every rule below exists so that never happens again.

## Who is speaking

Talon is an operator who builds AI systems that run on their own, and Texas AI Docket and Alaska AI are the two running in public. Talon is never described as doing content automation, and never names an employer, a client, pay or anything private.

## How a post is built

Studied in December 2026 from top posts by Ruben Hassid, Allie K. Miller, Ethan Mollick, Justin Welsh, and the AI failure stories that broke out of the tech world, such as the Replit agent that reported everything passed while most of the app was broken, and PocketOS losing 90 days of bookings in 9 seconds.

1. **The first 140 characters carry the whole story.** That is where mobile cuts off with See more. Say what happened and why it matters, in words the reader lives with. "For a week, the AI system I built told me each morning everything was working. It was wrong the whole time." works. "There is a file in my repo called" does not.
2. **Open on the moment, never the machinery.** A person, a week, a wrong answer, a cost. Leave the tension open so the reader has to keep going.
3. **Translate every technical fact into what it did to people.** "The retriever dropped the county block" becomes "it stopped reading that county's records". "Tests passed" becomes "it told me everything was working".
4. **One or two hard numbers, said simply.** "58 of 61 counties", "about 1 in 20". Never a decimal the reader has to decode, never a metric name.
5. **Own it as I.** Talon built it, Talon missed it, Talon fixed it. A specific admitted mistake earns trust. A vague one reads as a press release.
6. **One clear stance a reader could argue with.** For example, "AI lies until you enforce it."
7. **Hand the reader one thing to do with their own AI tools.** Then stop.
8. **End on a line that lands.** A plain rule or an image, such as "A warning light you've never seen turn on is a sticker." Never a question to the audience and never a call to comment, because LinkedIn now demotes that.

## Voice

Learn it fresh every run from Talon's own words. Search Talon's Claude conversations for the topic of the post and read only the lines Talon wrote. Note the verbs, how short the sentences get when Talon is sure, and how Talon talks about this work out loud. Talon talks plainly and bluntly, which is the register to write in. Never copy private details and never commit these notes anywhere.

* First person, plain, declarative. Bold opening statement, no warm up.
* Short sentences, with one longer one that carries the detail.
* Sounds like Talon telling a business owner over coffee what happened.
* Casual when it fits, never cute.

## Hard rules, enforced by `scripts/copy_gate.py`

* No em dashes, no semicolons, no colons anywhere in the post.
* Never the word pattern, in any form.
* Never the construction it's not X, it's Y, or its relatives such as not just X but Y.
* No emojis, no hashtags, no question used as a hook.
* Under 130 words.
* The first 250 characters or more are one paragraph with no line break.
* No buzzwords or slop phrases. The full list is in the gate.
* No insider words a business owner would not know, such as harness, repo, pipeline, prompt, gate or baseline. The full list is in the gate.
* Never mention a Writer, Critic and Editor loop or an adversarial loop, in any framing.
* Every number in the post appears in a quote in the evidence file, with its source.
* At most one link, and only to texasaidocket.com, alaskaaihq.com or Talon's GitHub.
* No opening and no five word run reused from the last twelve posts.

## The plain-language test, done by the run itself

The gate catches words. It cannot catch a sentence that only an engineer would follow. So before a caption is drafted for Talon, read it sentence by sentence as the owner of a ten-person HVAC company, then as a county clerk. For every sentence, ask whether that person understands it without help and would care. Rewrite any sentence that fails. Then read the whole thing aloud. If any part sounds like a report, a product page or a robot, rewrite it.

Record the result in the report for each run, one line per reader, saying what they take away.

## Themes, rotated

A theme may not repeat within two posts. Every theme is told as what happened and what it means for a business, never as how the system is built.

1. **The AI that said all was well.** A time Talon's system reported success while something was broken, how it came out, and what Talon now does so it can't happen quietly again.
2. **A rule Talon makes the AI follow.** One thing the system is never allowed to do, such as make up a number, and the mistake that made it a rule.
3. **One number.** A single hard figure from the work, such as how many Texas AI projects are tracked, and what it took to make it true.
4. **What it actually takes.** What running AI every day in public really involves, told as the work and the hours, for someone deciding whether to buy or build.
5. **The call and the cost.** A decision Talon made, what it cost, and why Talon would make it again.
6. **What people actually read.** A lesson from real results on the Texas and Alaska accounts, such as what reached people and what did not.

## Format

A single portrait image of 1080 by 1350 is the default, because single images get the most engagement per post on personal profiles. A designed PDF carousel may be used at most one post in three. No video, because video reach on personal profiles has fallen. Words on the artwork follow the same plain-language rules as the caption.

## The read a stranger would give it

Before publishing, read the post as a stranger scrolling past. Each of these must be true, or rewrite.

* Someone who never heard of Talon gets the story from the first two lines.
* It holds one true detail nobody else could have written.
* It sounds like a person telling a colleague what happened, never like a brand.
* The artwork could not be mistaken for a template or a stock AI image.
* Talon would not wince reading it aloud.

## What the run never does

Never invents a number, a quote, a result or a feeling. Never posts about Redhawk, Transform Labs, clients, General RV, pay or Talon's personal life. Never asks for comments, likes or reposts. Never tags people.
