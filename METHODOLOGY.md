# How we record prices

Trust is the whole point of this project, so the rules are public:

1. **Every price has a source and a date.** No anonymous numbers.
2. **No invented prices.** If a price was not checked on that day, it is not recorded.
3. **Store prices can be inflated.** That is why the verdict compares today's
   price with the recorded low and the usual (median) price, instead of
   trusting any single store's asking price.
4. **Multiple stores.** Prices are recorded from Indian PC stores such as
   MDComputers, PrimeABGB, Vedant Computers and Amazon India. When stores
   disagree, each price is recorded with its own source.
5. **Corrections are public.** If a recorded price turns out to be wrong, it is
   corrected in the open with a commit explaining the fix — never silently edited.
6. **No paid placement.** No store pays to appear cheaper here. If that ever
   changes, it will be labelled clearly.

The data file (`data/prices.json`) is plain JSON so anyone can audit every
number behind every verdict.
