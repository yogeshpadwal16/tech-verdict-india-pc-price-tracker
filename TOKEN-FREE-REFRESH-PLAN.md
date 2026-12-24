# Token-free refresh plan (Yogesh approved 2026-12-23: "he nakki implement karuya")
Goal: keep project up to date with minimum tokens.
1. GitHub Actions (public repo = unlimited free minutes) runs scripts/refresh_prices.py daily.
2. Shopify stores: use /products/{handle}.js JSON endpoint, no HTML scraping.
3. JS-heavy stores: Playwright script-browser inside Actions.
4. Agent (LLM) only for exceptions: unverified parts, new parts, store genuineness.
5. Script prototype exists (scripts/refresh_prices.py); local test 2/10 verified (bot blocks) — Actions environment + per-store rules to improve.
Implement after 27 Dec launch review, or earlier if stale run finishes clean.

## Implemented 2026-12-24 (Yogesh: implement now, do not wait for 27 Dec)
- `scripts/refresh_prices.py` rewritten (stdlib only): Shopify `.js` JSON,
  JSON-LD Product offers, product meta/microdata parsers; per-domain rate
  limiting (1.2s), retries with backoff on 429/5xx, category/search URLs
  rejected as price sources, marketplace/blocked sources skipped.
- A dated record is appended ONLY when price + in-stock signal verify today,
  page title matches the part's model tokens, and price is within ±40% of
  last recorded price. Out-of-stock / unverified / >40% jump = old record
  untouched, reason logged in `data/refresh-report.json` for manual run.
- `.github/workflows/refresh-prices.yml`: daily 05:45 UTC (11:15 IST) +
  workflow_dispatch (limit/dry-run inputs), `contents: write` via default
  GITHUB_TOKEN, commits data + regenerated API/dataset only when verified
  records were added, uploads the run report as an artifact.
- Measured local sample 2026-12-24 (dry-run, stratified 2/store, 64 parts):
  **40/64 verified (62.5%)**, 9 skipped, 15 failed. Verified 2/2 at Green
  Apple, Clarion, Bitkart, Computech, Comzone, EliteHubs, Ezpz, FGTech,
  Gamesncomps, ITGadgetsOnline, Mehta Brothers, The IT Gear, Aadinath,
  Aashirwad, TLG, The Value Store, Easyshoppi; TheITDepot 1/1.
  Bot-blocked (HTTP 403/bot wall) in sample: MDComputers, SCL Gaming,
  PCStudio, KRG Kart, Avika Retails, SMC International, Connecting Point —
  these stay manual/agent-verified unless the Actions runner IP fares
  better. ModxComputers/PrimeABGB sample parts had category/no product
  URLs, so they were skipped, not failed; product-URL parts may verify.
- Remaining manual work: bot-blocked stores, category-URL-only parts,
  >40% price jumps, new parts, store genuineness. Playwright fallback for
  JS-heavy stores not yet added — add only if Actions verified rate is low.
