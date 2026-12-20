# Security Policy

Tech Verdict India PC Price Tracker is a static site (GitHub Pages) with no
backend, no user accounts, and no stored personal data. Prices are public
data with source and date.

## Reporting a problem

If you find a security issue (for example a way to inject content into the
page, or a leaked credential in this repo), please open a GitHub issue
without including any secret values, or contact the maintainer via
[@TechVerdictIN](https://x.com/TechVerdictIN).

Please do not post API keys, passwords, or tokens in issues.

## What we run

- CodeQL analysis on every push/PR and weekly
- Gitleaks secret scanning on every push/PR
- Dependabot updates for GitHub Actions
- Lighthouse and broken-link checks on every push/PR
