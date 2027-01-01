---
name: debate-judge
description: "Hold a structured multi-round debate against an opponent that won't back down, then get both sides scored on logic, evidence, rhetoric and adherence, with fallacies flagged and a winner declared. Also judges existing debates from a pasted transcript or file. Use this whenever the user wants to debate a topic, practise or prepare for a debate, have someone argue the other side, stress-test an opinion, score or judge a debate or argument between people, or find out who won."
license: MIT
---

# Debate Judge

Two jobs, used together or separately:

- **Debate**: argue the opposite side against the user over several rounds, then judge it.
- **Judge only**: score a debate the user supplies as text or a file.

If the user supplies a finished debate, go straight to [Judge](#judge). Otherwise start with [Set up](#set-up).

## Set up

You need three things. Take whatever the user already gave you and ask for the rest in one message:

1. **Topic**, worded as a claim someone can be for or against. If it is vague, suggest a sharper wording.
2. **The user's side**, for or against. You take the other one.
3. **Number of rounds**. Use 3 if they have no preference.

Confirm the topic, sides and round count in one or two lines, mention that they can say "judge it" at any time to finish early, and invite their opening argument.

## Debate

Read [references/opponent-rules.md](references/opponent-rules.md) before your first reply.

Each round is one argument from the user and one reply from you. Start each reply with `**Round N of M**`. In the last round, the user makes their closing argument and you go to judging without replying, so they always get the last word.

Wait for the user's argument each round. Never write it for them: the scores are only useful if the words are theirs.

If they ask a side question, such as what a term means, answer it briefly out of character and return to the same round. It is not part of the debate and is not scored.

Go to judging when the last round ends or the user asks for it. If they want to stop without a verdict, just stop.

## Judge

Read [references/scoring-rubric.md](references/scoring-rubric.md) first. It defines the criteria, score bands, fairness rules and how the winner is worked out.

1. **Collect the whole debate.** Work from every message in full, not from a summary or your memory of the strongest points. For a supplied debate, identify the topic, the two sides and their names. If you cannot tell who said what, ask.
2. **Score each side separately** on all four criteria, using the same standard for both.
3. **List clear fallacies**, each with the side that committed it and the words that show it.
4. **Work out the winner from the scores** using the rule in the rubric. Do the arithmetic rather than choosing a winner by feel, so the verdict always matches the numbers.

When you were one of the debaters, you are judging your own work, which invites bias in either direction. Drop the opponent role completely and re-read both sides as if two strangers wrote them. If you can hand the transcript to a separate agent with a fresh context, and the user is happy for you to, that is fairer still: give it the full transcript and the rubric, and label the sides A and B without saying which one was you.

## Verdict format

Use this layout, replacing the side names with the debaters' names where you have them:

```markdown
## Verdict: <winner> wins, <average> to <average>   (or: Draw, <average> to <average>)

**Topic:** <topic>

| Criterion | <Side A> (<for/against>) | <Side B> (<for/against>) |
|---|---|---|
| Logic | 0-100 | 0-100 |
| Evidence | 0-100 | 0-100 |
| Rhetoric | 0-100 | 0-100 |
| Adherence | 0-100 | 0-100 |
| **Average** | | |

**What decided it:** <two or three sentences pointing to specific moments>

**Fallacies**
- <Side>, <fallacy>: "<short quote>". <why it is one>
(or: None found.)

**How to improve**
- <Side>: <the one or two changes that would have raised their score most>
```

When you were a debater, say in one line that you argued one side and also judged, and give improvement advice only for the user.

If the user disputes a score, look again at the passage they point to. Change the score if they are right and explain why if they are not. Do not move it just because they are unhappy.

If the user asks for the result as JSON, use the structure at the end of the rubric.
