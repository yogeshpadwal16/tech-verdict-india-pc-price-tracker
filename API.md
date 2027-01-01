# Open PC Price API — India (free, no key)

Real recorded PC part prices from Indian stores. Every price carries its
**store** and **date**. No affiliate links, no paid placement. MIT licensed —
use it in your own project, just credit Tech Verdict India.

Base URL: `https://yogeshpadwal16.github.io/tech-verdict-india-pc-price-tracker/api/`

| Endpoint | What you get |
|---|---|
| `index.json` | API info, counts, endpoint list |
| `parts.json` | Every part: cheapest price, all latest store prices, lowest/highest recorded, specs, image |
| `cheapest.json` | Light version: part, cheapest price, store, link, date |
| `categories/gpu.json` | One category (`cpu`, `gpu`, `ram`, `ssd`, `motherboard`, `psu`, `cabinet`, `cooler`, `monitor`) |
| `drops.json` | In-stock parts checked within 3 days and below their recorded high, biggest drop first |

Dataset download: [`data/dataset.csv`](data/dataset.csv) · full history: [`data/prices.json`](data/prices.json)

## Use it

```js
const res = await fetch('https://yogeshpadwal16.github.io/tech-verdict-india-pc-price-tracker/api/categories/gpu.json');
const { parts } = await res.json();
console.log(parts[0].part, '₹' + parts[0].cheapest_inr, 'at', parts[0].cheapest_store, 'on', parts[0].last_checked);
```

```python
import requests
data = requests.get('https://yogeshpadwal16.github.io/tech-verdict-india-pc-price-tracker/api/cheapest.json').json()
for p in data['parts'][:5]:
    print(p['part'], p['cheapest_inr'], p['cheapest_store'], p['last_checked'])
```

Updated daily. Prices are recorded observations, not live quotes — always
check the store page (linked in every record) before buying.
