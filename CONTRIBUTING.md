# Contributing

Thanks for helping make PC prices in India honest. This project is small,
static and dependency-free on purpose — you can be productive in minutes.

## The one rule

**Never invent a number.** Every price needs a store source and a date.
Every spec needs a manufacturer/store source for that exact model, or it
stays blank. Every FPS figure is a labelled estimate. If you are not sure,
say so in the issue/PR — an honest "unknown" always beats a confident guess.
See [METHODOLOGY.md](METHODOLOGY.md).

## Ways to contribute

### No code needed

- **Wrong price?** Open a
  [wrong-price report](https://github.com/yogeshpadwal16/tech-verdict-india-pc-price-tracker/issues/new?template=wrong-price.yml) with the
  part name, the price you saw, the store and a direct product link.
- **Missing part or store?** Open a
  [new part/store suggestion](https://github.com/yogeshpadwal16/tech-verdict-india-pc-price-tracker/issues/new?template=new-part-store.yml).
- **Translation fixes** (हिन्दी / मराठी strings live in the `I18N`
  dictionary in `index.html`).

### Code

1. Fork, clone, and serve locally — no build step:
   ```bash
   python3 -m http.server 8000
   ```
2. The site is one `index.html` (markup, one consolidated CSS block
   organised in A–U sections, then JS) plus `data/prices.json`.
   Edit CSS inside its existing section — please don't append override
   blocks at the end.
3. Keep the design language: warm cream background, bronze/mustard accent,
   Fraunces headings + Inter body, light and dark themes, EN/HI/MR strings
   for new UI labels where the dictionary pattern allows.
4. Check your change at desktop (~1440px) and mobile (~390px) widths:
   no horizontal overflow, alignment consistent with neighbouring sections,
   mobile pill nav and sticky toolbar must not cover content.
5. Run the tests: `python3 -m pytest tests/`
6. Open a PR describing what changed and how you verified it (screenshots
   for UI changes, please).

Look for [`good first issue`](https://github.com/yogeshpadwal16/tech-verdict-india-pc-price-tracker/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)
labels for a first task. If an issue is unclear, comment and ask — that's
a contribution too.

### Price data

`data/prices.json` is a list of dated records:
`{category, brand, part, price_inr, source, day, url, ...}`.
Prices come from the direct Indian store selling the part, with a direct
product-page link where verified. Aggregator figures are never presented
as store prices. Please don't hand-edit historical records — corrections
are appended/explained in the open, never silently rewritten.

## What not to do

- No fake prices, specs, reviews, ratings or FPS numbers — ever.
- No scraping stores against their terms, no bypassing bot checks.
- No new dependencies or build tooling without discussing it in an issue
  first; the zero-build static setup is a feature.
- No paid placement or affiliate links without maintainer approval and
  clear labelling.

## Review

PRs are reviewed by the maintainer. Small, focused PRs merge fastest.
If your PR sits for more than a few days, a polite ping on the PR is fine.
Contributors are credited in release notes and the README over time.
