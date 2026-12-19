# Tech Verdict India — PC Price Tracker

Track PC part prices in India (RAM, GPUs, SSDs) and get a clear **BUY / WAIT / SKIP** verdict before you spend.

PC prices in India move a lot, especially RAM and GPUs. This tool keeps every price you record — with its date and source — and compares today's price against the recorded low and the usual (median) price. It never invents a price and never scrapes stores behind their back: the verdict is only as honest as the prices you feed it.

## Quick start

```bash
python3 pc_price_tracker.py add "RTX 5060 8GB" 50999 --source MDComputers --url <direct-store-product-url>
python3 pc_price_tracker.py add "RTX 5060 8GB" 48999 --source MDComputers
python3 pc_price_tracker.py verdict "RTX 5060 8GB"
python3 pc_price_tracker.py list
```

## Import prices from CSV

```csv
part,price_inr,source,day
Corsair Vengeance 16GB DDR5-6000,25498,MDComputers,2026-12-13
```

```bash
python3 pc_price_tracker.py import-csv prices.csv
```

## How the verdict works

- **BUY** — latest price is the lowest recorded, or at/below the usual (median) price.
- **WAIT** — above the usual price, or only one price recorded so far.
- **SKIP for now** — more than 10% above the usual price.

## Tests

```bash
python3 -m pytest tests/
```

## Roadmap

- Price-drop alerts
- More Indian stores as manual sources
- A weekly summary you can share
- Verified product photos, added part by part

MIT licensed. Built in India, for Indian PC builders.

## Where prices come from

Prices are recorded from Indian PC stores (for example MDComputers, PrimeABGB,
Vedant Computers and Amazon India), always with the source and date. Store
prices can be inflated, so the verdict is based on change over time — today's
price against the recorded low and the usual price — not on any single store's
asking price. No price is ever invented; if a price was not checked, it is not
recorded.

See [METHODOLOGY.md](METHODOLOGY.md) for exactly how prices are recorded and
why you can trust the verdict.

## SEO pages
Run `python3 generate_seo.py` after each daily price update to regenerate the
20 static part price pages (e.g. `rtx-5060-price-in-india.html`), `sitemap.xml`
and `robots.txt` from `data/prices.json`. Stock (`stock` field) is recorded only
when a store page explicitly shows it; blank means unknown and no badge is shown.
