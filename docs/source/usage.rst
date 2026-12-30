===========================
Serve or install the viewer
===========================


Serve the published results
===========================

.. code:: bash

   asv-tachyon serve .asv/html --host 127.0.0.1 --port 8765 --open

Open http://127.0.0.1:8765/ in a browser. The server reads the UI from the
installed package and serves measurements from the directory you selected.
Press Ctrl-C to stop it. Omit ``--open`` on a headless machine.

If the viewer cannot find ``index.json``, check the directory you passed to
``serve``. Run ``asv publish`` in the project and use the directory that
contains both ``index.json`` and ``graphs/``.

Install into the result tree
============================

.. code:: bash

   asv-tachyon install .asv/html
   python -m http.server --directory .asv/html --bind 127.0.0.1 8000

Check http://127.0.0.1:8000/ before uploading this directory to your static
host. The installer copies the UI and keeps the benchmark data. It backs up an
existing ``index.html`` as ``index.legacy.html`` unless that backup already
exists or you pass ``--no-backup``. The backup covers only the HTML file. Keep
a copy of the whole published tree to restore the original viewer and assets
together.

Generate sidecars (``commits.json`` and ``samples/``)
=====================================================

To populate commit-subject tooltips and the sample distribution panel from a
published tree, run:

.. code:: bash

   asv-tachyon sidecars --html-dir .asv/html

This reads ``index.json`` in ``.asv/html``, resolves commit subjects from the
current Git repository (override with ``--repo``), and extracts per-revision
sample arrays from ``.asv/results`` (override with ``--results-dir``).

Try the sample site
===================

In a source checkout, use the synthetic graphs to inspect the views without
running benchmarks.

.. code:: bash

   asv-tachyon serve fixtures/sample_site --open
