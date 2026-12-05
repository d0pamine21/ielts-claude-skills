# Markup Patterns

How to decide what to mark up in the essay, and which form to use.

## The three segment forms (recap)

- **Plain** — text passes through unchanged.
- **Tracked change** — `del` and/or `ins` with an optional comment. Use when there is a single concrete fix.
- **Comment-only** — text passes through, but a comment marker covers a span. Use when there's a problem worth flagging but no single replacement.

## When to use a tracked change

Use a tracked change for any fix you'd write in red pen on paper:

- Article errors: `a / an / the` insertion or removal
- Preposition errors: `at` vs `with`, `in` vs `on`, `of` vs `for`
- Subject–verb agreement: `release → releases`, `has → have`
- Verb form: `to traveling → to travel`, `be will → will be`
- Word form: `this suggest → this approach`, `wider → widened`
- Pluralisation / countability: `informations → information`, `a vast amount of emissions → vast amounts of emissions`
- Collocation: `doing cycling → cycling`, `traffic occurs fluently → traffic flows smoothly`
- Wrong word: `workforce → workplace`, `metros systems → motorway networks`
- Sentence fragments / connectors: `While, → ` (deletion), `Besides → Meanwhile`

Pair each tracked change with a short comment that explains the rule. Two sentences max. Format that works well: one sentence naming the rule, one sentence reinforcing the fix.

## When to use comment-only

Use comment-only when the problem isn't fixable with a single replacement:

- A topic sentence is too long or indirect → no single delete-and-replace will fix it; comment with a suggested rewrite in the comment text.
- A conclusion contradicts the introduction → the issue is a contradiction across paragraphs, not a single phrase. Mark the contradicting span and explain.
- An example is too vague to follow → flag the example and suggest a more concrete version in the comment.
- The whole paragraph is logically circular ("the number of women has similar percentages") → flag and explain restructuring in the comment, then optionally provide a tracked-change rewrite of the worst sentence inside the span.

Comment-only is also right when you want to call out something positive (rare) — but in a teacher's pass, save praise for the strengths section and use comments to surface problems.

## How many markups per paragraph

A Band 5 essay typically has dozens of errors. Marking every one is overwhelming and obscures the high-impact issues. Target ranges:

- Task 1: 6–10 tracked changes per paragraph; 1–2 comment-only spans per paragraph.
- Task 2: 8–15 tracked changes per paragraph; 1–2 comment-only spans per paragraph.

If you find yourself wanting to mark every other word, step back and pick the issues that would actually move the band. In order of priority:

1. Position/structure problems (Task 2 only) — comment-only.
2. Overview / data inconsistency (Task 1 only) — comment-only on the overview.
3. Sentence-level grammar that impedes meaning — tracked change.
4. Word-form / SV agreement errors — tracked change.
5. Inaccurate collocation that changes meaning — tracked change.
6. Repetition / register issues — tracked change or comment-only.

## Combining multiple fixes in one change

When a sentence has several errors that interact, prefer ONE larger tracked change with a comment that lists the fixes. Example:

Original: `"wider roads has left from Los Angeles to Bangkok a state of increasing congestions because of a lack of vehicles, no matter how roads are wider"`

Rewrite as a single change rather than five small ones:

```json
{
  "del": "wider roads has left from Los Angeles to Bangkok a state of increasing congestions because of a lack of vehicles, no matter how roads are wider",
  "ins": "cities such as Los Angeles and Bangkok continue to suffer growing congestion no matter how much their roads are widened, because the volume of private vehicles keeps rising",
  "comment": "Original is unreadable. Errors: 'wider roads has' (SV agreement); 'because of a lack of vehicles' contradicts your argument (you mean too MANY vehicles); 'no matter how roads are wider' (wrong comparative form)."
}
```

The student learns more from seeing the clean rewrite alongside an explanation than from five orphan corrections.

## What NOT to mark

- Style preferences that aren't band-relevant (e.g., personal preference of one synonym over another).
- Punctuation that's technically wrong but doesn't impede meaning (over-commaing, missing Oxford comma).
- Spelling of British vs American variants — both are accepted on IELTS.
- The student's name, the title, or the prompt (if reproduced).
- Anything you'd have to invent context to justify. If you can't articulate the rule, don't mark it.

## Tone of comments

Comments are read by a learner. Aim for:

- **Direct and short** — name the rule, name the fix.
- **No softening filler** ("Just a small thing", "You might consider"). The student knows it's a correction; the softening wastes their time.
- **No emojis, no exclamation marks.**
- **British or American English** — match the student's choice; don't switch on them.

Good: `"Preposition — figures stand 'at' a percentage, not 'with'."`

Bad: `"Hmm, I think maybe you might want to consider whether 'with' is the right preposition here — I'd probably go with 'at' personally but it depends!"`
