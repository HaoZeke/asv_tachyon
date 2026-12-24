============
Contributing
============


Run the tests
=============

Issues and PRs welcome at https://github.com/HaoZeke/asv_tachyon.

.. code:: bash

   uv pip install -e '.[test]'
   pytest -q

Use Conventional Commits. Changelog fragments go in ``changelog.d/``.

Edit the manual
===============

Edit the pages under ``docs/orgmode/``. Keep the exported files in
``docs/source/`` with the sources. Run these commands at the repository root
to refresh the exports and check the HTML.

.. code:: bash

   uv run --script docs/export.py
   uv run --script docs/export.py --check
   uv run --with-editable '.[docs]' sphinx-build -W -b html docs/source docs/build/html
