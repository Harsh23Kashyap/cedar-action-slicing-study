# UI spec: Cedar policy slicing study

## Audience and job

A reader who knows authorization or programming languages (Michael Hicks, a Cedar co-author, or a reviewer of Harsh's application) opens the page to answer two questions in under a minute: did our rebuild of the paper's sound slicing behave like Fig. 15, and does adding the request action to the slice key shrink the slice without changing a decision. The job of the application is to let them pick one real datastore, read its saved numbers, compare it with another datastore, and export a case note that a bundled checker accepts.

## Direction

- Product: a study page that shows how many Cedar policies a request has to evaluate under two slice keys, on the paper's two template benchmarks.
- Character: exact, quiet, a little botanical.
- World: a policy store as a card index, one card per policy; the cedar tree gives the single green.
- Moment: the slice tally of the selected datastore, and the one measured chart.
- Signature: the slice tally. Each policy a request evaluates is one small square cell; the scope-key slice and the action-key slice are drawn as two rows of cells for the selected datastore, the last cell filled to its fraction, with the store size written beside them in plain text.

## Type pairing

Instrument Sans for headings and text (weights 400 and 500), JetBrains Mono for seeds, app names and figures in the evidence sheet, with tabular figures. Both from Fontsource under the SIL Open Font License, bundled with the build, no font CDN.

## Palette with contrast

Light: page #f6f7f2, surface #ffffff, text #1d2118 (15.2 on page), secondary #4a5243 (7.56), muted #5c6454 (5.73), accent #4d7c0f (4.64 on page, 4.99 on surface; white on accent 4.99), scope-key cells #857b69 (4.17 against surface, UI). Dark: page #15170f, surface #1e2117, text #e8eadf (14.87), secondary #bcc2af (9.88), muted #9fa592 (7.12), accent #9cc75a (9.24; page colour on accent 9.24), scope-key cells #a89d88 (6.1). The accent marks only the action key: its tally row, its chart dots and the primary button. Every declared pair is in palette.json and checked by the QA runner.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48. Page edges 24 (phone 16), card padding 24, gaps inside a group 8 to 12, between groups 32 to 48. Content column caps at 72rem.

## Layout archetype

Split first screen: question, finding with denominators, the scope-only control and one action on the left; the slice tally of one saved datastore (gdrive-templates seed 1000) on the right. Below it, one full-width datastore bench: app switch, a list of the 10 datastores, the evidence sheet, a compare picker, playback through the 10 datastores, the measured chart and the export. Then closed disclosures in reading order: the paper, our reproduction, our extension, methods, limits, evidence, sources and licenses. At 200% and 250% text every split stacks into one column.

## Signature visualisation

Slice tally as above, drawn as inline SVG cells sized in em so it grows with text. The measured chart is a dot strip: one row per app, one dot per datastore for its reduction (action key against scope key), a dashed rule at the sealed 0.30 target and a short tick for the app mean. The selected datastore's dot is ringed. No other chart.

## Control states

Buttons and the list are native buttons with 44px minimum height, a 3px focus ring in the text colour, `aria-pressed` for the app switch and the selected datastore, a disabled look only on Pause when nothing plays. Loading uses `aria-busy` on the status line; a failed load shows an explanation and a Retry button.

## Motion

One playback: Walk the 10 datastores, user started, one step every 900 ms, 10 steps then stop, Pause button, pauses when the tab is hidden. Under reduced motion the Walk button is hidden and the full list stays usable. No other animation beyond 120 ms colour changes.

## Copy tone

Plain sentences, sentence case, no exclamation marks, numbers with their denominators, every claim under a heading that names its own app and setting. Paper statements and our statements sit in separate sections with their evidence labels.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), signs list: decided one accent used for one meaning, sentence-case labels and no badges.
2. The Cedar paper's Fig. 15 (arXiv 2403.04651v2): decided that the page measures slice size, which the figure's mechanism rests on, and keeps timing as a caption.
3. The cedar-examples oopsla2024-benchmarks README: decided the names gdrive-templates and github-templates appear verbatim, so a reader can find the benchmark.
4. The /ui skill's spacing and type scale: decided the 4px steps and the 1.25 type ratio.
