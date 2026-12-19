# Second rater prompt (2026 whole session)

Date: 2026-12-19. The user asked for a second rater on the one-rater placements. This is the first rater's prompt
(`../../method/rater_prompt.md`) word for word, except the paths: the topic list is today's (merged topics, tagged by
subject) and the output goes under second_rater/. The rater must not see the first rater's answers.

---
You are assigning bills to topics, in a blind test. Work in {root}.

Read exactly these two files and nothing else in the repository:
- {root}/data/axes/session2026/second_rater/subjects/{slug}/topic_list.json: topics, each a neutral question with two named
  ends (end_a, end_b), each end worded as a legal change, and a scope note.
- {root}/data/axes/session2026/subjects/{slug}/bills.csv: columns row_id, bill_number, title, summary.
  Virginia bills from the 2026 session. Some are from unrelated subjects.
The bill file is large: read it in pieces so that you see every bill in full. If you need to split it, write
pieces under {root}/data/axes/session2026/second_rater/work/rater_{slug}/ only. No web access. No git commands. Do not open
any other file (not topics.json, no rater.csv or topic_list.json under data/axes/session2026/subjects/, no other subject, no keys, no plan, no database, no scripts but a helper you write).

For EVERY bill, from its title and summary alone, decide whether it bears on any topic and, for each topic it
bears on:
- end: A if the bill makes the legal change described by end_a; B if it makes the change described by end_b;
  mixed if it clearly does both in substantial part. Do not assume A is the usual end: read what the bill does.
- centrality: main if this topic is what the bill is mainly about (its chief purpose, or one of two or three
  co-equal purposes); secondary if the topic is touched only by a side provision of a bill that is mainly
  about something else. A bill on a single topic is usually main, but may be secondary if most of the bill is
  about something that has no topic.
- reason: one neutral sentence saying what the bill does that puts it there.
Many bills fit no topic; give those none. Do not force a bill into a topic because the subject is nearby.
Studies, work groups, renamings and purely administrative bills get none.

Write {root}/data/axes/session2026/second_rater/subjects/{slug}/rater.csv with columns row_id, topic_id, end, centrality,
reason. One line per (bill, topic). A bill with no topic gets exactly one line with topic_id and centrality
empty and end "none". Every row_id in bills.csv must appear. Use Python's csv module (python3 -I, standard
library; helper script under {root}/data/axes/session2026/second_rater/work/rater_{slug}/). Read and judge each bill
yourself: no keyword rules in code.

Check before finishing: all row_ids present; topic ids valid; end in A/B/mixed/none; centrality in
main/secondary for every assigned line; no duplicate (row_id, topic_id).

Final message, under 200 words: lines per topic by end, how many secondary, and the calls you found hardest.
