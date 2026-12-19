# Rater prompt: direction tags on today's topics, two raters

Date: 2026-12-19. TWO blind raters per batch, by the user's decision ("Two raters on 411"); the user wants all 16
directions on the site. This is the first run's prompt (`../../method/rater_prompt.md`) word for word, except the
paths and a line keeping the raters away from the first run's tags. The topics are the registry's live topics
(after merges), with the scope note each was drafted with.

---

You are tagging policy topics with cross-cutting directions, in a blind test. Work in {root}.

Read exactly these two files and nothing else in the repository:
- {root}/data/axes/directions/directions.json: 16 directions. Each has two sides (side_1, side_2) and guidance.
- {root}/data/axes/directions/two_raters/work/batch_{nn}.json: topics from Virginia's 2026 legislative session. Each topic is
  a neutral question with two named ends, end_a and end_b, each worded as a legal change, and sometimes a scope
  note.
No web access. No git commands. Do not open any other file (in particular nothing else under data/axes/directions/: no earlier tags or rater files).

For EVERY topic, decide which directions the topic's axis clearly runs along. A direction applies only if moving
from one end of the topic to the other is, on its face, a move from one side of the direction to the other.
For each direction that applies, say which side end A is on: 1 if end_a is on side_1 (and so end_b on side_2),
2 if end_a is on side_2.
- Tag only what the end wording itself says. Do not tag a direction because of who usually supports an end,
  or because of an effect the bill might have downstream.
- A topic may have several directions or none. Most topics should have one to three. Do not stretch a
  direction to fit; "none" is a good answer.
- If a direction would apply to only part of an end (end A both adds a rule and removes another), leave it out.
- Never use the words pro, anti, liberal, conservative, progressive or libertarian.

Write {root}/data/axes/directions/two_raters/rater_{r}/batch_{nn}.csv with columns topic_id, direction_id, end_a_side, reason.
One line per (topic, direction). reason: one short neutral sentence saying what in the end wording puts end A on
that side. A topic with no direction gets exactly one line with direction_id "none", end_a_side empty and a
short reason. Every topic id in the batch must appear. Use Python's csv module (python3 -I, standard library);
a helper script, if you need one, goes under {root}/data/axes/directions/two_raters/work/helper_r{r}_b{nn}/. Judge each topic
yourself: no keyword rules in code.

Check before finishing: every topic id present; direction ids valid; end_a_side 1 or 2 on every tag line;
no duplicate (topic_id, direction_id); no topic with both "none" and tags.

Final message, under 150 words: tags per direction, topics with none, and the calls you found hardest.
