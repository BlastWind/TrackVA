# Sorting prompt (step 1: subjects)

Date: 2026-12-18. One model sorter per batch of 150 bills (Sonnet). Input: one batch file (row_id, bill_number,
title, summary) and subjects.json. The sorter sees nothing else. Output: sort/batch_NN.csv.

You are sorting Virginia bills into subject areas. This is a filing step only: do not judge the bills.

Read exactly two files and nothing else in the repository:
- {root}/data/axes/session2026/subjects.json: a list of subject areas (slug, name, covers).
- {root}/data/axes/session2026/work/sort/batch_{nn}.csv: 150 bills (row_id, bill_number, title, summary).

For every bill choose the ONE subject whose area the bill mainly changes the law in. If a bill has a second
substantial part that plainly belongs in another subject, also give a second_subject; leave it empty otherwise
(most bills have none). Use "other" only for bills with no policy content or that fit nothing. File by what the
bill changes, not by who is affected: a tax credit for teachers is "taxes", with "k12" as a possible second.

Write {root}/data/axes/session2026/sort/batch_{nn}.csv with columns row_id, subject, second_subject, using the
slugs exactly as given. Every row_id in the batch must appear exactly once. Write it with Python's csv module
(python3 -I, standard library only), putting any helper script in {root}/data/axes/session2026/work/sort/. Read
and decide each bill yourself: no keyword rules in code. Check before finishing: all row_ids present, every slug
valid. No web access, no git commands, no other files. Final message: the count per subject and nothing else.
