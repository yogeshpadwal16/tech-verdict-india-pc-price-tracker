<div align="center">

<img src="logo-round.png" width="120" alt="Tech Verdict India logo">

# Tech Verdict India — PC Price Tracker

### PC prices, decoded for India.

Real prices for **1,102 PC parts** from **40 direct Indian stores** —
every price with its **source and date**, and one clear
**BUY / WAIT / SKIP** verdict before you spend.

[![Live site](https://img.shields.io/badge/🌐_Live_site-Open_now-b8860b?style=for-the-badge)](https://yogeshpadwal16.github.io/tech-verdict-india-pc-price-tracker/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![PWA](https://img.shields.io/badge/PWA-Installable-5a4a1f?style=for-the-badge)](https://yogeshpadwal16.github.io/tech-verdict-india-pc-price-tracker/)
[![No build step](https://img.shields.io/badge/Build_step-None-blue?style=for-the-badge)](#run-it-locally)

**[X / Twitter](https://x.com/TechVerdictIN)** ·
**[Instagram](https://www.instagram.com/techverdict.india)** ·
**[Threads](https://www.threads.net/@techverdict.india)** ·
**[Report a wrong price](https://github.com/yogeshpadwal16/tech-verdict-india-pc-price-tracker/issues/new?template=wrong-price.yml)**

![Screenshot tour — Prices, Drops, Builder, Compare, Games, Tools, Store trust, About](docs/screenshots/carousel.gif)

*The tour above cycles through every view. Expand any screenshot below to see it full-size.*

<details>
<summary><b>📸 Prices &amp; today's best deals</b></summary>
<br>
<img src="docs/screenshots/home.png" alt="Prices view with search, live stats and today's best deals">
</details>

<details>
<summary><b>📉 Price drops + shareable deals poster</b></summary>
<br>
<img src="docs/screenshots/drops.png" alt="Price drops view">
</details>

<details>
<summary><b>🛠️ PC Builder, EMI &amp; PSU calculators</b></summary>
<br>
<img src="docs/screenshots/builder.png" alt="PC Builder view">
</details>

<details>
<summary><b>⚖️ Compare up to 4 parts</b></summary>
<br>
<img src="docs/screenshots/compare.png" alt="Compare view">
</details>

<details>
<summary><b>🎮 Game-First Build Finder</b></summary>
<br>
<img src="docs/screenshots/games.png" alt="PC for your game view">
</details>

<details>
<summary><b>🧰 Tools — AI VRAM checker, UPS backup, bijli calculator</b></summary>
<br>
<img src="docs/screenshots/tools.png" alt="Tools view">
</details>

<details>
<summary><b>🛡️ Store trust — every store audited</b></summary>
<br>
<img src="docs/screenshots/store-trust.png" alt="Store trust view">
</details>

<details>
<summary><b>👋 About — why I built this</b></summary>
<br>
<img src="docs/screenshots/about.png" alt="About view">
</details>

<details>
<summary><b>📱 Mobile — installable PWA with bottom pill navigation</b></summary>
<br>
<p align="center"><img src="docs/screenshots/mobile-home.png" width="300" alt="Mobile view"></p>
</details>

</div>

---

## Why this exists

PC prices in India move a lot — especially RAM and GPUs — and store asking
prices can be inflated. A "discount" means nothing if yesterday's price was
lower. So this tracker records what parts **actually cost, day by day**,
from the stores selling them, and compares today's price against the
recorded low and the usual (median) price.

Three rules I don't break:

1. **Every price has a source and a date.** No anonymous numbers.
2. **No store pays to look cheaper.** No paid placement, ever.
3. **Corrections are public.** A wrong price is fixed in the open, with a
   commit explaining it — never silently edited.

The full rules are in [METHODOLOGY.md](METHODOLOGY.md), and the data behind
every verdict is plain JSON in [`data/prices.json`](data/prices.json) that
anyone can audit.

## What's on the site

| | |
|---|---|
| 📦 **1,102 parts tracked** | CPU, GPU, motherboard, RAM, SSD, PSU, cabinet, cooler, monitor — updated daily, new parts added every day |
| 🏪 **40 direct Indian stores** | Prices from the store selling the part, with a direct product link. Every store is audited for genuineness — see [Store trust](#store-trust) |
| ✅ **BUY / WAIT / SKIP verdict** | On every part, from its own recorded price history — not from the store's "MRP" |
| 🎮 **PC for your game** | Pick a game (Valorant, CS2, GTA V, Cyberpunk 2077, BGMI + 16 more), resolution and FPS target → cheapest compatible build at today's prices. FPS is always a labelled estimate |
| 🔥 **Today's best deals & drops** | Real recorded falls, with a shareable deals poster (WhatsApp-ready image) |
| 🛠️ **PC Builder** | Socket/DDR compatibility checks, live total, EMI + PSU wattage calculators, build share image |
| 💰 **Budget builds** | Cheapest compatible build for your budget, plus Build of the Week |
| ⚖️ **Compare up to 4** | Side-by-side specs and prices, BEST marked only where numbers are truly comparable |
| ⬆️ **Upgrade + net cost** | Is the upgrade worth it? New price minus your old part's resale, honestly shown |
| 🧰 **Tools** | AI VRAM checker (which GPU runs which LLM), UPS/inverter backup calculator, bijli (electricity) cost by state |
| 🛡️ **Store trust** | 13 Trusted / 27 Caution stores with a one-line reason each, from a documented audit |
| 🔔 **Wishlist + price alerts** | Save parts, set a target price, get told when it's hit |
| 📄 **100 part price pages** | e.g. [RTX 5060 price in India](https://yogeshpadwal16.github.io/tech-verdict-india-pc-price-tracker/parts/rtx-5060-price-in-india.html), generated from the same data |
| 📱 **PWA + 3 languages** | Installable app, dark mode, English / हिन्दी / मराठी |

## How the verdict works

- **BUY** — latest price is the lowest recorded, or at/below the usual
  (median) price
- **WAIT** — above the usual price, or only one price recorded so far
- **SKIP** — more than 10% above the usual price

A separate **timing signal** (good time / usual / high) appears once a part
has enough history — it is withheld, not guessed, when the data is thin.
**Value Score** ranks GPUs by ₹/FPS (labelled estimate), SSDs by ₹/TB and
RAM by ₹/GB. Specs are never guessed: unverified details stay blank.

## Store trust

A price is only as good as the store behind it. Every tracked store was
researched — GST registration, physical address, independent reviews,
delivery/refund history. Stores that could not be verified were **removed**,
even though that shrank the catalogue. Remaining stores are labelled
**Trusted** or **Caution** (stale stock, slow refunds, hidden fees) with the
reason shown on the site. Caution never means "scam" — it means check
before you pay. No store pays for its label.

## The data

- [`data/prices.json`](data/prices.json) — every recorded price: part,
  price in ₹, source store, date, direct URL, stock where known, specs and
  official product image where verified
- Prices are checked **daily**; a price that wasn't checked is not recorded,
  and an old price is never presented as today's
- New genuine parts are added every day — the catalogue is growing toward
  1,500+ parts, brand by brand, category by category

To audit the price history locally, run `python3 validate_data.py` (or pass
a JSON file path). It only reports findings: duplicate part/store/day rows,
missing URLs, invalid prices or categories, and invalid or future dates
(India time). It never edits the records or checks live store pages.
Exit codes: 0 = no findings, 1 = findings, 2 = unreadable or invalid input file.

## Free Open Price API

India's PC prices as free open data — no key, no signup. Every price has its
store and date. Use it in your own project:

```js
const { parts } = await (await fetch(
  'https://yogeshpadwal16.github.io/tech-verdict-india-pc-price-tracker/api/categories/gpu.json'
)).json();
```

Endpoints: all parts, cheapest-only, per-category, price drops, plus a CSV
dataset. Full docs: [API.md](API.md).

## Run it locally

No build step, no dependencies, no framework. Clone and serve the folder:

```bash
git clone https://github.com/yogeshpadwal16/tech-verdict-india-pc-price-tracker.git
cd tech-verdict-india-pc-price-tracker
python3 -m http.server 8000
# open http://localhost:8000
```

### How it's built

- **`index.html`** — the whole site: one readable file, vanilla JS, no
  build tooling. View routing, builder, compare, tools — all in there
- **`data/prices.json`** — the price database (plain JSON, auditable)
- **`generate_seo.py`** — generates the 100 part price pages under `parts/`
- **`pc_price_tracker.py`** — small CLI for recording prices and verdicts
- **`sw.js`** — service worker: installable PWA, price data always
  network-first so you never see stale prices
- **`tests/`** — pytest suite for the tracker logic and data integrity

```bash
python3 pc_price_tracker.py add "RTX 5060 8GB" 50999 --source MDComputers --url <direct-store-product-url>
python3 pc_price_tracker.py verdict "RTX 5060 8GB"
python3 -m pytest tests/
```

Security and quality run in CI on every push: CodeQL, Gitleaks, link
checking and Lighthouse.

## Contributing

Contributions are welcome — and you don't need to write code to help:

- **Spotted a wrong price?**
  [Report it](https://github.com/yogeshpadwal16/tech-verdict-india-pc-price-tracker/issues/new?template=wrong-price.yml)
  with the store link. Corrections are made in the open.
- **A part or store we don't track?**
  [Suggest it](https://github.com/yogeshpadwal16/tech-verdict-india-pc-price-tracker/issues/new?template=new-part-store.yml).
- **Code, translations, design, accessibility?** See
  [CONTRIBUTING.md](CONTRIBUTING.md) and look for
  [`good first issue`](https://github.com/yogeshpadwal16/tech-verdict-india-pc-price-tracker/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)
  labels. First outside contribution: the compare table's caption and
  scoped headers — thank you, [@GodBoii](https://github.com/GodBoii)!

One rule above all: **never invent a price, spec or FPS number.** Every
number needs a source, a date, or an honest "estimate" label.

## Roadmap

- [x] Store-wise price comparison, lowest-recorded badge, price graphs
- [x] Compare up to 4 parts, deals poster, store trust labels
- [x] AI VRAM checker, UPS + bijli calculators, net upgrade cost
- [ ] 1,500+ parts, every brand in every category
- [ ] Full Hindi/Marathi tool output
- [ ] Public data API
- [ ] Background price alerts

## FAQ

**Is this affiliated with any store?**
No. No store pays to appear, rank, or look cheaper here.

**Why is a part's price different when I open the store?**
Prices move and stock sells out. Every price shows the date it was
recorded — if it's old, it looks old. Spotted a mismatch?
[Report it](https://github.com/yogeshpadwal16/tech-verdict-india-pc-price-tracker/issues/new?template=wrong-price.yml)
and it gets corrected in the open.

**Can I use the data?**
Yes — it's MIT-licensed plain JSON. Attribution appreciated.

## License

[MIT](LICENSE) © Yogesh Padwal.

Built and maintained by [Yogesh Padwal](https://github.com/yogeshpadwal16)
as part of **Tech Verdict India** — tech, decoded for India.
Follow along on [X](https://x.com/TechVerdictIN),
[Instagram](https://www.instagram.com/techverdict.india) and
[Threads](https://www.threads.net/@techverdict.india).
