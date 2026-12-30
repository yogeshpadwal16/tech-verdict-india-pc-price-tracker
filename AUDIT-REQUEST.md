# CodeRabbit audit request — 2026-12-30

This pull request exists only to request a CodeRabbit audit. Please review the main code and data files on `main` beyond this diff where possible, not just this file.

## Priority files

- `index.html`, `sw.js`, `offline.html`, `manifest.webmanifest`
- `data/prices.json` and the rest of `data/`, plus `api/`
- `pc_price_tracker.py`, `validate_data.py`, `generate_seo.py`, `scripts/`
- `tests/`, `.github/`, `.coderabbit.yaml`, `METHODOLOGY.md`

## Audit scope

- **Data integrity:** every price needs a source store, date and direct URL; flag stale, duplicated, inconsistent or unverifiable records. No fake, invented or carried-forward prices.
- **Verdict logic:** BUY/WAIT/SKIP, timing signal, value scores, builder/compare/deal calculations — check edge cases and misleading outputs.
- **Security / XSS:** escaping of data-derived strings, unsafe HTML injection, URL handling, service worker caching, secrets and workflow permissions.
- **Accessibility:** keyboard use, focus, labels, contrast, headings/tables and screen-reader behaviour.
- **Alignment / layout:** responsive layout, overflow, alignment and mobile/PWA presentation.
- **Performance:** page weight, rendering, data loading and caching.
- **Tests:** coverage gaps, weak assertions and missing regression tests for the above.

Please report findings by severity with file/line references and concrete fixes. Do not suggest inventing prices, specs or other data.
