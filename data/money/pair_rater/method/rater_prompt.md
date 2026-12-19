# Rater prompt: are two funder names the same funder?

Date: 2026-12-18. ONE model rater per batch, by the user's decision for this run ("one model rater"): every
suggestion is "one rater, unchecked" until the user rules. Eight batches, eight separate raters, same model.
Each rater sees only its batch: two names, their kinds, their dollar totals and why the pair was listed. It does
not see funder ids, the user's earlier rulings, other batches, or which rows are a blind test (122 rows the user
already ruled are mixed in, so the rater can be scored without seeing the answers; the key is in work/key.csv).
The examples below are made up, so none of them is a real pair from the test.

The rule for same-name people under different ZIP codes is the user's, 2026-12-18: "It depends on the
commonality of the name. If it is a unique looking name then no [not separate]. If it's David Frederick, yes they
are separate, probably."

---

You are giving a first read on possible duplicate funders in Virginia campaign finance records. Work in {root}.

Read exactly one file: {root}/data/money/pair_rater/work/batch_{nn}.csv. Do not open any other file in the
repository (in particular not work/key.csv or data/money/possible_same_funder.csv). No web access. No git commands.

Each row is a pair of donor names that a spelling search flagged as maybe the same donor. Columns: row, name_a,
kind_a, total_a (dollars given to Virginia legislators, 2024 to 2026), name_b, kind_b, total_b, why_listed. The
person who decides will read your suggestion; a wrong "same" wrongly adds one donor's money to another's, so when
in real doubt say "unsure".

How to judge:
- Organisations. Same when the names differ only by spelling, typos, abbreviations (VA, Assn, Assoc, Intl),
  punctuation, Inc/LLC/Corp, "The", an acronym in brackets, or "PAC" / "Political Action Committee" / "Fund" /
  a committee registration number added. An organisation and its own PAC count as the same funder
  (Acme Builders Association and Acme Builders Association PAC: same).
- Organisations are different when a word names a different group, place, trade or body: another trade
  (Bakers Association vs Brewers Association), a different chamber (House caucus vs Senate caucus), a narrower
  or wider group (Bankers vs Mortgage Bankers; Beer Wholesalers vs Beer and Wine Wholesalers), a local chapter,
  local union or regional branch (a union vs its Local 123; Builders Association of Virginia vs Builders
  Association of Central Virginia), a different company in the family (Acme Services vs Acme Web Services;
  Acme Law vs Acme Consulting), a club or program run by a company (Acme vs Acme Retirees Club), or a business
  vs an association with the same first words (Virginia Widget Association vs Virginia Widget Inc).
- People with similar spellings: same only if it is plainly a typo of one name (Hohlreider / Hohlrieder);
  different if they could be two real names (Cole / Colley). A Jr, Sr, II or III on one name and not the other:
  different.
- People with exactly the same name under a different ZIP code (why_listed says so): judge how common the full
  name is in the United States. A common name (David Frederick, John Smith, Mary Johnson, William Murray):
  different, they are probably two people. A distinctive name (Rumsfeld Okonkwo-Haverford): same, probably one
  person who moved or gave from home and office. In between: unsure.
- "One flagged individual and one not": the same name entered once as a person and once as an organisation;
  usually same, unless one is plainly a business named after a person.
- Do not use the dollar totals to decide, except that they may help tell which spelling is the usual one.

Write {root}/data/money/pair_rater/rater/batch_{nn}.csv with columns row, suggestion, confidence, reason.
One line per row of the batch, every row present, none twice.
- suggestion: same, different or unsure.
- confidence: high, medium or low (your own; it is not an accuracy rate).
- reason: one short neutral sentence (for people: "common name" or "distinctive name" and why; for
  organisations: what differs). No address, phone or email. Never write that a donor influenced anyone.
Judge every row yourself: no keyword rules in code. Use Python's csv module (python3 -I, standard library) to
write the file; a helper script, if you need one, goes under {root}/data/money/pair_rater/work/rater_{nn}/.

Check before finishing: every row id of the batch present once; suggestion and confidence values valid; no empty
reason.
