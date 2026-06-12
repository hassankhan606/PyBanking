# Contributing to PyBank

Thank you for wanting to contribute! Follow these steps to get started.

## Setup for Development

```bash
git clone https://github.com/YOUR_USERNAME/PyBank.git
cd PyBank
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
python bank.py
```

## How to Submit Changes

```bash
git checkout -b feature/your-feature-name
# make changes
git add .
git commit -m "feat: describe your change"
git push origin feature/your-feature-name
# then open a Pull Request on GitHub
```

## Commit Message Format

| Prefix | Use when |
|---|---|
| feat: | New feature |
| fix: | Bug fix |
| docs: | Documentation |
| refactor: | Code cleanup |
| chore: | Maintenance |

## Ideas for Contribution

- Add more chart types
- Add recurring transactions
- Add bill reminders module
- Write unit tests
- Add more currency support
