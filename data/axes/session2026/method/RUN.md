# Whole-session topic run, 2026 regular session

Run 2026-12-17/18. The user chose ONE reader and ONE rater for this run ("one rater for now"), and asked for the
main-or-secondary mark on every assignment. Nothing here has been checked by a person.

## Steps as run
1. `scripts/build_axes_session.py prep`: 2,076 House and Senate bills outside the earlier energy set; 1,779 distinct
   summaries (297 companions with an identical summary are assigned once and copied).
2. Sorting into 28 subject areas (`subjects.json`, my list, not reviewed): 12 model sorters, 150 bills each
   (`method/sort_prompt.md`, outputs in `sort/`). 553 bills also got a second subject; 16 went to "other".
3. One reader per subject proposed topics from that subject's bills only (`method/reader_prompt.md`, outputs
   `subjects/<slug>/topics.json` with the reader's own doubts in "notes"). 430 topics proposed.
4. One rater per subject assigned every bill, seeing only the topic list and the bills (`method/rater_prompt.md`,
   outputs `subjects/<slug>/rater.csv`). Each assignment has an end (A, B, mixed), a centrality (main, secondary)
   and a one-sentence reason.
5. Energy: the 31 earlier topics are kept (189 assignments agreed by two raters, 17 by one). One rater marked
   main or secondary on the 47 links of the 22 energy bills that sit on more than one topic
   (`data/axes/energy/centrality/`).
6. `scripts/build_axes_session.py final`: `final/topics.json` and `final/assignments.csv`, which the app loads.

## Result
460 topics in 27 subjects; 1,940 assignments on 1,479 bills; 82 marked secondary; 1,751 by one rater.
79 topics have bills at both ends. 259 topics have at least one contested final passage vote on a counted bill.

## Weak points, most serious first
- One reader and one rater per subject, the same model throughout, no person. Agreement was not measured at all.
- Topic names and end wordings are unreviewed drafts. Many readers flagged topics that may be two axes, or that
  rest on a single bill; their flags are in each topics.json "notes".
- Most topics have bills at one end only (381 of 460). Under the plan's rule they count as questions only if
  those bills drew contested votes; that filter has not been applied to the list.
- Which end is A was set by rule (A = stricter, larger or more required), so A and B mean different things
  across topics. Never compare A shares across topics.
- Sorting errors hide bills: a bill filed under the wrong subject was never shown the right topics.
- The same question can appear under two subjects (for example fluoride under health care and environment;
  local firearm rules under firearms and local government). Duplicates were not merged; that is a ruling for
  the user.
- Some summaries are only a title; several raters guessed an end from the title and said so in the reason.
  Two housing bills are marked "mixed" only because the summary does not say which way they go.
- Control check: 8 bills from other subjects were mixed into each subject (208 slots). Raters assigned 3 of
  them; those assignments were dropped. A control bill can legitimately fit a topic, so this is a weak check.
- I edited nothing in the readers' wording. The wording check allows "anti-discrimination", "quid pro quo" and
  "pro rata" as names of things in the law.

## For a person to check
`final/handcheck_60.csv`: 60 one-rater assignments drawn at random, with an empty column.
