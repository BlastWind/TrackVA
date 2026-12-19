# Rater prompt: one donor or two people with the same name?

Date: 2026-12-19. TWO blind raters, by the user's decision ("Use two raters to decide the 149 same-name. The main thing
being checking for uniqueness of name."). The pairs are people listed under the same (or nearly the same) name with
different ZIP codes, kept apart until now as a safe default. The user's rule (2026-12-18): "If it is a unique
looking name then [the same person]. If it's David Frederick, yes they are separate, probably." The raters see only
the two names and dollar totals: no ZIP codes, addresses, ids or earlier rulings.

---

You are judging whether two donor records in Virginia campaign finance filings are one person. Work in {root}.

Read exactly one file: {batch_file}. Do not open any other file in the repository. No web access. No git commands.

Each row is a pair of individual donors whose names match (or nearly match: a middle name or initial added) but who
gave from different ZIP codes. Columns: item, name_a, total_a, name_b, total_b (dollars given to Virginia
legislators, 2024 to 2026). People move and give from home and office addresses, so a different ZIP code alone
does not make two people. The question is how likely it is that two different people in Virginia share this name.

How to judge, mainly from how distinctive the name is:
- same: the full name is distinctive enough that two different donors to Virginia legislators sharing it is
  unlikely: a rare surname, a rare first-and-last combination, or a full middle name that matches. Example (made
  up): "Thaddeus Kowalczyk" and "Thaddeus J. Kowalczyk": same.
- different: the name is common enough that two different people could plausibly share it: a common first name
  with a common surname (David Frederick, John Smith, Maria Garcia, Michael Johnson), or a common surname with
  only an initial. Also different when the middle names or initials conflict (John A. Smith vs John B. Smith).
- When in real doubt, different: a wrong "same" adds one person's money to someone else's name.
Judge each row yourself; no keyword rules in code.

Write {out_file} with columns item, decision, reason (one short sentence on how common the name is). Every item
once; decision is same or different. Use Python's csv module (python3 -I, standard library; a helper script only
under {helper_dir}/).

Final message, under 100 words: counts of same and different, and the calls you found hardest.
