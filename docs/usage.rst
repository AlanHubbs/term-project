Usage
=====

Start in the term-project folder.

Use ``--pretty`` to see the formatted JSON, including the mask rows in
``demo.json``.

Python
------

.. code-block:: sh

   python3 -m python_json_parser demo.json
   python3 -m python_json_parser demo.json --pretty
   python3 -m python_json_parser demo_invalid.json

SML
---

.. code-block:: sh

   cd sml_json_parser
   sml < main.sml
   sml @SMLload=json-parser ../demo.json
   sml @SMLload=json-parser ../demo.json --pretty
   sml @SMLload=json-parser ../demo_invalid.json
   cd ..

Build documentation (Python 3.11+)
----------------------------------

.. code-block:: sh

   python3 -m venv .venv-docs
   .venv-docs/bin/python -m pip install -r docs/requirements.txt
   .venv-docs/bin/python -m sphinx -b html -W --keep-going docs docs/_build/html
   open docs/_build/html/index.html
