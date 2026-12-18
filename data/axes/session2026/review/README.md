# Review files for the 2026 draft topics (built 2026-12-18)

Nothing here changes the topic list. Each file is a list for the user's ruling.

## keep_rule.csv: which topics pass the plan's keep rule
`python3 -I scripts/topic_keep_rule.py .` (needs `app/trackva.db`). Counted bills only (main, end A or B).
Keep if bills sit at both ends, or if at least two bills at one end drew a contested final passage vote.
Result: 76 keep with bills at both ends, 134 keep on contested votes at one end, 250 are "subject, not yet a
question". Also shows how many bills at each end became law. Column `your_ruling` is empty. Hiding the 250 is a
scope ruling over many records, so it waits for the user.

## overlap_review.csv: questions that may have been drafted under two subjects
`python3 -I scripts/topic_overlaps.py .` finds 198 candidate pairs in different subjects: 186 share at least one
bill, 12 share at least 30% of the question's content words. One model then read the pairs (topic text and shared
bill numbers only) and suggested same / overlap / different, a home subject and whether the ends line up
(`method/overlap_prompt.md`; raw output `overlap_suggestions.csv`). Suggestions: same 54 (51 ends aligned, 3
flipped), overlap 95, different 49. One model, one pass, unchecked: a suggestion, not a ruling. Each merge is the
user's ruling (plan.md). The review file sorts "same" first and has an empty ruling column.

Weak points: pairs that share no bill and use different words were not looked for at all, so duplicates can be
missing from this list. The word rule is crude.
