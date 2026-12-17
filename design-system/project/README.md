TrackVA shows how Virginia's legislators vote, who funds them, and how the two line up. The reader is a curious voter, not a journalist. Build every screen so the record speaks and the interface stays out of the way.

## Words

- Write "aligned with", never "influenced by". Donations and votes that match are a correlation.
- Say only what the record shows about a legislator or funder. Leave adjectives out.
- Every claim about a named person or group carries a source line in `small` and `ink-muted`: what the source is and the date it was retrieved, linked to the roll call, filing or article.
- A topic is a neutral question with two named ends ("Amount of renewable energy utilities must procure": one end raises it, the other lowers it). Write "voted toward" an end, in the end's own words. Never label an end, a bill or a vote as for or against the topic.
- Use sentence case everywhere. No emoji.
- Write bill numbers as the legislature does: `HB 1234`, `SB 56`.

## Color

- Put pages on `ground` and content on `surface`. Use `surface-sunk` for table headers and for matrix cells with no position.
- Set text in `ink`; set captions and source lines in `ink-muted`.
- Use `accent` for links, the primary button, selected state and the focus ring, and for nothing else. Put `on-accent` on it.
- Never show party as a color. Write it as a letter after the name: "Del. Jane Doe (D)". Red and blue are not in this palette on purpose.
- `end-a` and `end-b` are the two end colors. They mark which end of a topic a bill label or a vote moves toward, and nothing else. Never use them for good and bad, for success and error, or for a party. Which end is A and which is B carries no judgment.
- Never let color alone say which end. An `end-a` fill carries the end's own words or the letter A in `on-end-a`; an `end-b` fill carries the end's own words or the letter B in `on-end-b`.
- For end B's words as text on `ground` or `surface`, use `end-b-text`, not `end-b`.
- Separate rows with `hairline`. Give every input and checkbox a `border-control` border.
- Draw the focus ring as a solid 2px `accent` outline with a 2px offset.

## Type

- Use `display` once per page and `heading` for sections. Both are the slab face.
- Use `subheading`, `body`, `small` and `label` for everything read as prose or as interface text.
- Set every bill number, dollar amount, vote tally, date and district number in `data`, so digits line up down a column. Right-align amounts.
- Keep running text to about 65 characters a line.

## Layout

- Space with the four steps only: `space-1`, `space-2`, `space-4`, `space-8`.
- A matrix cell is `space-8` square with a `space-1` gap and a `radius-sm` corner.
- Chips take `radius-sm`; buttons, inputs and cards take `radius-md`; dialogs and the chat panel take `radius-lg`.
- Use borders, not shadows, to set one surface off from another.
- Open with the list of topics (plan.md, "First slice and the front door"). The address field is a pinpoint that sits on every screen, not the entrance. A matrix is never the first thing a visitor sees.

## Iconography and marks

There is no logo and no icon set yet. Set the name "TrackVA" in `display`. Use the letters A and B as the only marks for the two ends.
