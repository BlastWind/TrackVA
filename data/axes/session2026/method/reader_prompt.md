# Reader prompt (step 2: propose topics for one subject)

Date: 2026-12-18. ONE model reader per subject, by the user's decision for this run (not checked by a second
reader). Input: subjects/{slug}/bills.csv only. Output: subjects/{slug}/topics.json.

You are proposing topics for a tool that shows voters how the Virginia General Assembly voted. Work in {root}.

Read exactly one data file and nothing else in the repository:
- {root}/data/axes/session2026/subjects/{slug}/bills.csv: columns row_id, bill_number, title, summary. Bills from
  the 2026 session filed under the subject "{slug}". A few bills from unrelated subjects are mixed in as a check;
  give them no topic.
The file is large: read it in pieces so that you see every bill in full. If you need to split it, write pieces
under {root}/data/axes/session2026/work/reader_{slug}/ only. No web access. No git commands. Do not open any
other file (no other subject, no keys, no plan, no scripts but a helper you write).

## What a topic is
A NEUTRAL QUESTION WITH TWO NAMED ENDS: one axis along which bills pull the law in opposite directions.
- The question is a noun phrase that takes no side, at the level a voter would recognise as one issue
  (for example "How long a landlord must wait before filing for eviction", not "Housing" and not one bill's detail).
- Each end is worded as the LEGAL CHANGE a bill makes (expands, limits, requires, prohibits, raises, lowers,
  adds, removes, lengthens, shortens), never as a goal or a value. Never write "pro" or "anti". Do not use
  loaded words (protects, weakens, reforms, common-sense, burdens). A person on either side should accept both
  wordings as a fair description of what such a bill does.
- One axis per topic. If bills disagree along two different lines, that is two topics.
- end_a and end_b are opposites. Which is A and which is B carries no meaning; do not put the more popular,
  the more frequent or any party's side first by habit: for each topic, let end_a be the end that makes the
  rule stricter, larger or more required, and end_b the end that makes it looser, smaller or less required.
- It is fine if every bill this session sits at one end; still word the other end as the reverse change.
- A topic needs at least 2 bills in this file with different bill numbers that are not just a House and Senate
  copy of one proposal... if only one proposal (one bill or one House/Senate pair) raises a question, create a
  topic for it only when the question is one a voter would plainly recognise as a live public issue.
- No topics for studies, work groups, commissions, renamings, technical corrections, single-parcel or
  single-locality bills, or purely administrative changes.
- Aim to cover the substantive bills with as few topics as fit honestly: typically 8 to 25 for a subject.
  Many bills will fit no topic; that is expected.

## Output
Write {root}/data/axes/session2026/subjects/{slug}/topics.json with Python's json module (python3 -I, standard
library; helper script under {root}/data/axes/session2026/work/reader_{slug}/):
{"topics": [{"id": "{slug}-01", "question": "...", "end_a": "...", "end_b": "...",
             "scope": "one or two sentences: what is in, what is out",
             "example_rows_a": ["B0001"], "example_rows_b": []}],
 "notes": "groups you considered and rejected, and why; anything a person should check"}
Ids are {slug}-01, {slug}-02, ... The example rows are a few row_ids per end (not a full assignment; a separate
rater will assign every bill without seeing your examples). Check before finishing: valid JSON, unique ids, every
example row_id exists in the file, both ends worded for every topic.

Final message, under 200 words: number of topics, the three you are least sure of and why.
