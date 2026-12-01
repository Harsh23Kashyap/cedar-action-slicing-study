# Unslop review

Checked 2026-12-01 against the signs list in Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots opened: 3 of the QA set (desktop-home, tablet-text-200, phone-text-250), from the QA run before the fixes below.

## Direction

- Product: a study page showing how many Cedar policies one request evaluates under two slice keys.
- Character: exact, quiet, a little botanical.
- World: a policy store as a card index; cedar green as the single accent.
- Moment: the slice tally and the dot-strip chart.
- Signature: the slice tally, one square cell per evaluated policy.

## Signs found and fixed

- Type, table header cells at the browser default bold: set to weight 500, so the page uses 400 and 500 only.
- Type, chart labels a size step larger than the caption text: set to 12px in the chart's own units.
- Layout, at 200% text on a tablet the evidence sheet kept its two-column label and value grid and squeezed values to 2 characters a line: the split layouts now stack by container width, so they follow text size as well as viewport width. A measurement after the fix found value cells 137 px or wider at 250% on a phone, with "200 of 200" on one line.
- Motion, the Walk and Pause buttons stayed visible under reduced motion because a display rule overrode the hidden attribute: hidden now always wins.

## Signs checked and absent

Gradients, gradient text, glows, blobs, neon borders, emoji, badges, uppercase tracked labels, exclamation marks, hype words, pill-shaped everything, pulsing or scroll-linked motion, a chart in several shades of the accent. The accent carries one meaning (the action key) plus the primary button.

## Left as is

The right column of the first screen ends above the left column on desktop, leaving open page background under the saved example. It reads as margin, not a gap between sections, so it stays.

## QA

Runs: 4, reports in qa/history and qa/qa-report.json. First run 36 passed, 4 failed (reduced-motion path, export checker, two Lighthouse CLS results); second 39 of 40; third and fourth 40 of 40.
