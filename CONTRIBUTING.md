# Contributing to the holiday library audit

## Report a discrepancy

[Open an issue](https://github.com/ahmershahdev/holiday-library-audit-pakistan/issues/new)
with the commit or dataset version, command, Python version, and operating system.
Give the expected and observed results and the smallest example that shows
the difference.

For a date correction, give the country, holiday, year, library release, and
public notice URL. Distinguish the date in the final notice from the date
a library predicted before the announcement. Link to official documents
instead of uploading copies.

## Check a change

Keep pull requests focused. Explain which result or instruction changes and
how you checked it. Use Python 3.12 or later in a virtual environment.

```sh
python -m pip install -r requirements.txt
python reproduce.py
python reproduce.py --crosslib
git diff --exit-code -- results/
git diff --exit-code --ignore-cr-at-eol -- paper/numbers.tex
```

Run both comparisons on the stored inputs. The
[reproduction notes](README.md#reproduce) explain which optional checks
require additional environments. Report a discrepancy before changing
approved inputs, their hashes, or a frozen analysis rule.

## Working together

Discuss evidence and methods respectfully. Avoid personal remarks, harassment,
and sharing anyone's private information. Send conduct concerns privately to
[support@ahmershah.dev](mailto:support@ahmershah.dev). Use the
[security policy](SECURITY.md) for sensitive technical reports.
