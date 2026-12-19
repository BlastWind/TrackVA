# Rater prompt: direction tags on topics

Date: 2026-12-18. ONE model rater per batch, by the user's decision for this run ("one rater"): every tag is
"one rater, unchecked". The rater sees only the direction list and one batch of topics (question, two ends,
scope note). It sees no bills, votes, sponsors, other batches or earlier tags. Input:
data/axes/directions/directions.json and data/axes/directions/work/batch_{nn}.json. Output:
data/axes/directions/rater/batch_{nn}.csv. Eight batches, eight separate raters, same model.

---

You are tagging policy topics with cross-cutting directions, in a blind test. Work in {root}.

Read exactly these two files and nothing else in the repository:
- {root}/data/axes/directions/directions.json: 16 directions. Each has two sides (side_1, side_2) and guidance.
- {root}/data/axes/directions/work/batch_{nn}.json: topics from Virginia's 2026 legislative session. Each topic is
  a neutral question with two named ends, end_a and end_b, each worded as a legal change, and sometimes a scope
  note.
No web access. No git commands. Do not open any other file.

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

Write {root}/data/axes/directions/rater/batch_{nn}.csv with columns topic_id, direction_id, end_a_side, reason.
One line per (topic, direction). reason: one short neutral sentence saying what in the end wording puts end A on
that side. A topic with no direction gets exactly one line with direction_id "none", end_a_side empty and a
short reason. Every topic id in the batch must appear. Use Python's csv module (python3 -I, standard library);
a helper script, if you need one, goes under {root}/data/axes/directions/work/rater_{nn}/. Judge each topic
yourself: no keyword rules in code.

Check before finishing: every topic id present; direction ids valid; end_a_side 1 or 2 on every tag line;
no duplicate (topic_id, direction_id); no topic with both "none" and tags.

Final message, under 150 words: tags per direction, topics with none, and the calls you found hardest.
