# JSON parser in Python and Standard ML

A JSON parser written in Python and Standard ML for CS 4450.

- [Language comparison](comparison.md)
- [Commands for running the parsers](docs/usage.rst)

## Build the documentation

Use Python 3.11 or newer. Run these commands from this folder:

```sh
python3 -m venv .venv-docs
.venv-docs/bin/python -m pip install -r docs/requirements.txt
.venv-docs/bin/python -m sphinx -b html -W --keep-going docs docs/_build/html
open docs/_build/html/index.html
```
