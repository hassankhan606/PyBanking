# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| 1.0.x | Yes |

## Reporting a Vulnerability

If you find a security vulnerability, please do NOT open a public GitHub issue.

Instead email the maintainer directly or open a private security advisory on GitHub.

Please include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact

We will respond within 48 hours.

## Notes

- PyBank stores all data locally on your machine in `data/bank.db`
- No data is sent to any server except for live API calls (rates, crypto, stocks)
- API calls go only to: exchangerate-api.com, coingecko.com, finance.yahoo.com
- No authentication credentials are stored
