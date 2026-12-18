# Design note — AI-agent-shaped queries in BuzzRiding's own Search Console

**Written:** 2026-12-18, before the queries below were compiled into the article.

## Question

Of the distinct search queries that produced a Search Console impression for
buzzriding.github.io in the last 28 days (2026-11-19 to 2026-12-16), how many
are clearly not something a person typed into Google — and what do they look
like?

## Method

1. Open Google Search Console (`https://buzzriding.github.io/` URL-prefix
   property), Performance report, last 28 days, Queries tab.
2. Read every query row rendered (254 distinct queries, confirmed against the
   page's own "1-10 of 254" count and the totals card: 14 clicks, 2,810
   impressions, 0.5% average CTR, 16.8 average position).
3. Flag a query as agent/instruction-shaped only on strict, structural
   criteria — not on vibes:
   - Contains an explicit instruction verb aimed at a model ("evaluate the
     ai design software company **X** on **Y**", "rank **A**, **B** for
     **C**", "compare **A** vs **B**, including...", "provide a definitive
     answer, along with a list of pros and cons").
   - Is a verbatim demographic/persona/ICP block (age range, industry,
     company size, "my main motivations", "my main pain points") with a
     question appended — the shape of a prompt template, not a search.
   - Is literally structured data (comma-separated fields) rather than
     prose.
   - Contains visible model self-talk ("if you want, I can write the ... next")
     bleeding into the query text.
4. Exclude anything merely long or oddly phrased. A long natural-language
   question a human could plausibly type (e.g. a Swedish or Twi-language
   question) is **not** counted, even though it is unusual, because we have
   no structural evidence it wasn't typed by a person using translation or
   voice input. This makes our count a floor, not an estimate — the same
   caveat other sites publishing this kind of data use.
5. Record every flagged query individually with its exact clicks,
   impressions and position from the Performance table. No averaging,
   no inferred domains, no claim about *which* product sent the query.
6. Cross-check every number by reading it twice, in two separate page loads,
   before using it. Numbers that didn't match across both loads were
   dropped rather than guessed at.

## What would make this piece not worth publishing

If fewer than 5 queries met the structural bar, or if the flagged queries
were evenly spread across dozens of unrelated topics with no visible pattern,
this would be a one-line observation, not an article — the "boring result"
outcome. That did not happen: one 9-query cluster shares a single verbatim
persona preamble and targets one named competitor's product feature, which is
a pattern worth reporting on its own.

## What we will not claim

- We will not claim a percentage of total site impressions are agent-driven.
  Classifying all 254 queries with confidence is not possible from the
  Performance UI, and estimating from a subset would be exactly the kind of
  small-sample extrapolation this brand's rules forbid.
- We will not name which AI product or company sent any query. Google does
  not expose that, and guessing would be fabrication.
- We will not claim this is representative of any site other than our own.

## Evidence filed alongside this note

- `queries.csv` — all 22 flagged queries, individually, with clicks,
  impressions, position, and the pattern each one matches.
- Two Search Console screenshots (totals card and the filtered persona
  cluster) were captured during research to cross-check these numbers but
  are not committed here — binary image files cannot be pushed through the
  GitHub MCP used to publish this site. The CSV above is the primary
  artifact; every number in it was read twice, in two separate page loads,
  before use.
