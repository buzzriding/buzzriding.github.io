# Design — AI answer citation index, run 2 (December 2026)

Per `experiments.md`. This file records what was attempted, what was actually
collected, and why the planned run did not complete. It is deliberately kept
even though the index failed, because the failure is the result.

## What was planned
A straight repeat of run 1 (2026-09-01): the same 8 prompts, Google AI Mode
(`udm=50`), logged out, every cited domain recorded per prompt.

## What was actually collected
**One prompt, observed twice.** `best AI tools for marketing teams 2026` on
2026-12-04 and again on 2026-12-05. Prompts 2–8 were never collected.
Raw data: `observations-2026-12-05.csv`. This is NOT a citation index and must
not be compared like-for-like against the September CSV.

## Why it did not complete
1. **Rate limiting.** Every *new* AI Mode query from the collection browser's
   IP returned HTTP 429 and Google's `/sorry/index` interstitial. Backoffs of
   90s, 5min, 16min and 10min did not clear it. Only the one already-cached
   query kept serving. Solving the interstitial was out of scope by policy.
2. **Logged-in browsers were rejected, not used.** The other available browser
   was signed into BuzzRiding's own Google account. Measuring "does Google cite
   buzzriding.github.io" from the site owner's personalised session would bias
   the result in precisely the direction being tested, so it was not used —
   same reasoning that dropped Perplexity and ChatGPT from run 1.

## Method changes forced by the platform (carry forward to run 3)
- **Citations are no longer in the queryable DOM.** They render inside a closed
  shadow root. `document.querySelectorAll` returns nothing and the semantic
  `find` tool returns "No matches". Only an accessibility-tree read
  (`read_page` / `get_page_text`) sees them. The run-1 method step that said to
  use `find` is broken and has been corrected in `experiments.md`.
- **Destination domains are no longer observable.** Source links are encoded
  `/goto?url=<opaque>` redirects. They cannot be resolved server-side (blocked)
  and in-page `fetch` returns an opaque redirect. Google shows a bare domain
  only when it has no publisher label (e.g. `www.honestaiguide.com`).
  Therefore the CSV column `domains_cited` becomes `sources_cited`, recording
  Google's publisher labels verbatim. Inventing a domain from a label would
  break the no-fabrication rule.
- **The source list is collapsed by default.** "Show all related results" must
  be clicked before reading, or only the first three sources are visible.
- **`N sites` is the authoritative citation count.** Inline chips also link to
  vendor product pages, which are not cited sources; counting chips overcounts.

## Sample size honesty
n=1 prompt, observed on 2 dates. Both observations are reported individually.
No averages, no percentages, and no claim about the other seven prompts.

## What would make this not worth publishing
If the two observations had been identical, there would be no finding beyond
"collection broke", which is a process note rather than a result. They were not
identical, so the instability is reportable on its own terms — while remaining
a single prompt, which the post states plainly.
