# Review files for the 2026 draft topics (built 2026-12-18)

Nothing here changes the topic list. Each file is a list for the user's ruling.

## overlap_review.csv: questions that may have been drafted under two subjects
`python3 -I scripts/topic_overlaps.py .` finds 198 candidate pairs in different subjects: 186 share at least one
bill, 12 share at least 30% of the question's content words. One model then read the pairs (topic text and shared
bill numbers only) and suggested same / overlap / different, a home subject and whether the ends line up
(`method/overlap_prompt.md`; raw output `overlap_suggestions.csv`). Suggestions: same 54 (51 ends aligned, 3
flipped), overlap 95, different 49. One model, one pass, unchecked: a suggestion, not a ruling. Each merge is the
user's ruling (plan.md). The review file sorts "same" first and has an empty ruling column.

Weak points: pairs that share no bill and use different words were not looked for at all, so duplicates can be
missing from this list. The word rule is crude.

## 2026-12-19: two raters, and the merges applied
The user agreed to merging and asked for two raters to decide which pairs merge and into which subject, leaving
only their disagreements to the user. Two raters, each blind to the other and to the earlier one-model
suggestions, read all 198 pairs (`method/overlap_two_raters_prompt.md`, outputs `raters/rater_1.csv` and
`raters/rater_2.csv`). Rater 1: same 51, overlap 99, different 48. Rater 2: same 51, overlap 89, different 58.
- Both said "same" and agreed on the home subject and on the ends: 44 pairs. These are merged, listed in
  `topic_merges.csv`. `app/build_db.py` applies them at build time and leaves the final/ files untouched. The
  merged topic's bills move to the kept topic, with ends swapped if flipped (none were). A bill on both topics
  keeps one row: the shared end, or the kept topic's own reading if the two differ. The `topic_merge` table
  records each retired topic id, its question and where it went. Result: 460 topics become 416, and 113 bill
  placements moved.
- Both said overlap or different: 145 pairs, kept apart; nothing changes.
- They disagree: 9 pairs, in `topic_merge_disagreements.csv` for the user. 5 are pairs both call the same but
  homed in different subjects; 4 are pairs only one calls the same.
Not checked by a person. The raters' agreement is not an accuracy rate. Direction tags
(`data/axes/directions/tags.csv`) on the 44 retired topics are not carried over; the kept topics keep their own.
