# Virginia politician tracker: plan for the build agent

This brief hands over a product brainstorm to a coding agent. You were not in that conversation, so everything you need is here. Facts were gathered on 2026-12-17; anything marked "unverified" was not checked.

## What we are building

One tool that lets a curious Virginia voter do what a statehouse journalist does: see how their legislators vote, who funds them, and how the two line up. Scope is the Virginia General Assembly (100 delegates, 40 senators). Local government such as Fairfax County is out of scope for now because it has no structured vote data.

The user is not a journalist and should not need to be one. The front door is an address, not a data grid.

## What to do first, and where to stop

Do Phase 0 only, then stop and report. Phase 0 answers one question: is the public data good enough to support the design below? Do not start building the product until the user has read your findings.

Phase 0 has two parts.

**Part A: sample ten datasets.** For each row, pull a sample from one recent session and one from about ten years ago, answer the check question, and save the sample.

| # | Dataset | Source | Question to answer |
|---|---|---|---|
| 1 | Campaign contributions | Dept. of Elections bulk CSV | Is the same donor spelled consistently? Are employer and occupation filled in? Can recipients be matched to legislators? |
| 2 | Donor industry tags | Your own tagging (VPAP has no public API) | For the top 200 donors, how many can a model tag with the right industry from name and employer alone? |
| 3 | Committee and subcommittee votes | LIS | Are they recorded per member, or are some voice votes with no names? |
| 4 | Bill history and referrals | LIS | Can structured fields alone tell you which committee or subcommittee a bill died in, and how? |
| 5 | News on funders | General web | For ten mid-sized PACs, how many usable articles exist on each? |
| 6 | Bill text and summaries | LIS API or bulk files | Are the Code sections a bill amends available as a field? How many past sessions are reachable? |
| 7 | Lobbying disclosures | State ethics filings (source unverified) | Do filings name specific bills, or only broad subjects? |
| 8 | Committee rosters | LIS | Are past years' memberships available? Do legislators keep one ID across sessions? |
| 9 | Budget amendments | State Budget Portal | Does the developer API return member, item, amount and stage, or must pages be scraped? |
| 10 | Address to district | Who's My Legislator, or district boundary files | Is there something callable programmatically? |

Rows 1 to 5 carry the most risk. Rows 1 and 2 decide the whole money side. Row 3 decides whether "where bills die" can name who killed a bill. Row 5 decides whether a funder's agenda can be synthesized from news.

**Part B: test AI bill labelling.** Everything derived in the design depends on a model labelling each bill pro or anti a topic. Test it before anything is built on it.

1. Pick three topics from different parts of the political spectrum, each phrased as a proposition with a direction (for example "restrict surveillance pricing", not "surveillance pricing").
2. For one full session, have a model label each relevant bill pro, anti or unrelated, with a two-sentence reason.
3. Score the labels against interest-group scorecards, which are human-made lists of bills with a stated position. Use groups from more than one side, for example the Virginia League of Conservation Voters (valcv.org), the Virginia Education Association, the Family Foundation (reportcard.familyfoundation.org) and the Virginia Chamber of Commerce.
4. Set aside 50 labels for the user to hand-check.
5. Report the agreement rate and the kinds of bills the model gets wrong.

**Deliverable for Phase 0:** a `FINDINGS.md` with one section per dataset (answer, evidence, sample file path) and one for the labelling test, ending with a per-feature verdict: feasible, feasible with caveats, or blocked. Keep samples under `data/samples/`.

## Rules while you work

- Ask the user before creating any account, registering for an API key, or emailing anyone. The LIS API needs a registered key, so the user must do that step.
- Use official bulk downloads and APIs first. Rate-limit any scraping and do not scrape vpap.org; if VPAP data is needed, tell the user so they can ask VPAP.
- Record the source URL and retrieval date for every sample.
- Stay neutral. Topics, example bills and scorecards must be drawn from across the spectrum, and nothing you write should characterize a legislator or funder beyond what the record shows.

## Data sources already identified

**Legislation (LIS, lis.virginia.gov).** Official system with bill text, history, amendments and votes.
- An official API exists; a registered key gives access to 40+ endpoints (available since 2024-10-28). Registration: lis.virginia.gov, "LIS API Key Registration". Docs: a Postman collection titled "New LIS API v1".
- Those docs said use was authorized for 2025 session data only. This may be outdated; confirm the current scope.
- The legacy site (legacylis.virginia.gov) lists FTP CSV files for older sessions.
- Third-party APIs (Open States, LegiScan) may cover history. Unverified.

**Money (Dept. of Elections, elections.virginia.gov).**
- Bulk campaign finance CSV from 1999 to present; filed reports viewable from 2012 at cfreports.elections.virginia.gov. Data refreshes daily.
- No API was found. The department has published a plan to replace this system, so formats may change.
- Virginia has no contribution limits and itemizes only donors above $100.

**VPAP (vpap.org).** The nonprofit that cleans and publishes this money data, with industry coding. No public API or developer docs were found.

**Budget (budget.lis.virginia.gov).**
- Member budget requests are listed per member with item number, title and dollar amounts per fiscal year. Example: budget.lis.virginia.gov/mbramendment/2026/1/S131
- Amendments are separated by stage: member request, committee approved, floor approved, conference report, governor's recommendations. Index: budget.lis.virginia.gov/amendments/2026/1/
- There is a spreadsheet export, and the footer links "For Developers - Web Service API" (untested). Sessions go back to 1996.

**Calendar.** Bills for the 2027 session are already being prefiled and the session starts in January 2027. A live session is the best test bed.

## The design agreed so far

Treat this as the working design. Phase 0 may show parts of it are not feasible; say so if it does.

**Five nouns.** Legislator, Funder (PAC, corporation or individual), Bill, Topic, Committee.

**Five input relationships.** Everything else is derived by chaining these.

| Input | Meaning | Source |
|---|---|---|
| Legislator-Bill | Votes and sponsorship | Public record |
| Funder-Legislator | Donations | Public record |
| Legislator-Committee | Who sits where | Public record |
| Bill-Committee | Where a bill was referred and where it died | Public record |
| Bill-Topic | Pro or anti, with a reason | Labelled by the tool |

**Derived pairs.** Legislator × Topic is the position scorecard (votes + labels). Funder × Topic is what a funder is after (money + scorecards). Funder × Committee is committee-donor overlap (money + seats + industry tags). Others: Committee × Topic, Funder × Bill, Legislator × Legislator, Funder × Funder, Bill × Bill, Topic × Topic. Because they are all chains over the same inputs, one aggregation engine and one grid component should cover most of them.

**Views.** Three lenses over the same data, with chat as the front door:
- Profile: one entity in depth, with a panel for each other noun.
- Matrix: many entities compared; pick rows and columns.
- Canvas: drag entities into a graph. This is an advanced mode, not the default.
- Chat: talks to the data through an MCP server; every answer is one of the views above, pre-filtered.

**The voter's path.** Enter address → your legislators → this week's contested votes → "explain this vote" (what it did, who wanted it, how yours voted) → the evidence (roll call, filing, article).

**The user's original requirements.**
1. A chat interface backed by an MCP server over AI-prepared legislator data.
2. Automatic clustering of bills into topics that keeps updating year after year, so new topics appear on their own.
3. Scorecards generated from those topics, each indexed on a list of bills.
4. Legislator voting positions, and the funding network from corporations, PACs and individuals to legislators.
5. For each PAC or corporation, a plain-language description of what it is after that goes beyond its name, synthesized from selected news, plus how its funded legislators lean by topic.
6. A tracker in which bills are assigned to topics as pro or anti, each with a short plain-language reason.
7. A money network view where each funder has a summary of its positions and what its opponents say.
8. A legislator view where the user can choose which legislators, scores and funding to visualize.

**Design rules to keep.**
- Say "aligned with", not "influenced by". Donors mostly fund people who already agree with them, so correlation is not influence.
- Every topic is a proposition with a direction. Each scorecard item records the bill, which vote stage counts, the direction and a weight.
- Topics get stable IDs with split and merge history, and scorecards are versioned, so re-clustering never silently changes past scores.
- Every claim about a named person or group links to its evidence. Users can dispute a label.

## Features

| Feature | Status | Notes |
|---|---|---|
| Where bills die | Planned | Most bills die in committee or subcommittee; show where and, if recorded, who |
| Contested votes only | Planned | Hide near-unanimous votes by default; cut-off not yet chosen |
| Committee-donor overlap | Planned, important | Donors from industries regulated by a legislator's committees |
| Budget amendments | Planned | Which member asked for which money, and what survived |
| Zombie bills | Planned | Same bill reintroduced across years; see method below |
| Said versus did | Future, very important | Statements compared with votes |
| Opposition and social media views | Future | |
| Explain this vote, stage flips, match to my views | Undecided | Suggested but not confirmed by the user |
| Surprise-vote feed, bill text ancestry | Dropped for now | |

**Zombie bills method.** Do not compare every pair. First find candidates cheaply: bills amending the same Code sections, plus a nearest-neighbor lookup on text embeddings. Then confirm only those candidates with text alignment or a model. Companion bills and bills carried over to the next session are near-free matches. The open question is the definition of "the same bill", not the compute.

## Open questions for the user

- Is this a personal project, a nonprofit or a product, and who maintains it?
- Will the user register the LIS API key and ask LIS about pre-2025 access?
- Will the user ask VPAP about sharing cleaned donor data?

## Reference

Whiteboard with the diagram, the pairs table and the feature list: https://claude.ai/artifact/5yKPJVcDz5fNuytPaMu8Qs