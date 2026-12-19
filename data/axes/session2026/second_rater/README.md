# Second rater, 2026 whole-session placements

Run 2026-12-19 because the user asked for a second rater on the 1,622 one-rater placements.
Method: `scripts/second_rater_2026.py` (docstring), prompt `method/rater_prompt.md` (rater 1's word for word, paths
changed), one blind rater per subject (26), same model as rater 1. The raters saw the same bill files as rater 1
(controls included) and today's topic list per subject (`subjects/<slug>/topic_list.json`: merged topics, tags).
Blindness checked: no rater's tool log or helper script opens rater 1's rater.csv, final/assignments.csv or the
database.

## Result (`summary.json`)
Of 1,622 rater-1 placements, 1,552 agreed exactly (topic, end and main/secondary): 95.7%. Not agreed:
- end: 10 (both raters chose the topic, different ends)
- centrality: 25 (same end; one says main, the other secondary)
- only_rater_1: 35 (rater 2 put the bill elsewhere or nowhere)
- only_rater_2: 33 new placements (not used unless the user accepts them)
Rater 2 placed 2 control bills (dropped).

The build (`app/build_db.py`, `verdicts.csv`) marks agreed placements "agreed by two raters, not checked by a person";
the rest keep rater 1's call, marked "two raters differ (...), awaiting the user". `disagreements.csv` has an empty
column for the user. `handcheck.csv`: 40 agreed placements for a person to check.

## Weak points
- Both raters are the same model with the same instructions: agreement shows the reading is stable, not that it is
  right. Shared misreadings (for example of a summary that does not say what current law is) pass unseen.
- Rater 2 saw merged topics; rater 1 saw the pre-merge lists. Some only_rater_1/only_rater_2 pairs may be that.
- 110 of the 1,552 agreed placements have word-for-word identical reasons; checked as short, plain sentences
  describing the same bill, not copying (see the blindness check above).
