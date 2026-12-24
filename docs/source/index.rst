===========
asv-tachyon
===========


Open an Airspeed Velocity (ASV) benchmark site, compare two revisions and
trace a change back to the environment that produced it. The viewer reads the
``index.json``, ``graphs/`` and ``regressions.json`` files from
``asv publish``.

Inspect a benchmark
===================

Install the viewer in your ASV environment and run these commands in the
directory that contains your ASV configuration. Substitute the ``html_dir``
from that configuration if it differs from ``.asv/html``.

.. code:: bash

   python -m pip install asv-tachyon
   asv publish
   asv-tachyon serve .asv/html --open

In Overview, select a benchmark with measurements at two or more revisions. In
Explore, check the machine and parameter values. Compare two revisions with
those settings fixed. In Inventory, check for changes to the installed
packages before attributing a timing difference to the code.

.. image:: _static/overview.jpg
   :class: hero-shot
   :alt: Overview with one sparkline per benchmark
   :width: 100%

From a source checkout, try the same steps with the sample results.

.. code:: bash

   asv-tachyon serve fixtures/sample_site --open

Publish a static copy
=====================

Run ``asv-tachyon install .asv/html`` to replace the published viewer. The
command replaces the assets directory. Keep a separate copy of any custom
assets. See the usage guide for the backup rules.

Choose a tool
=============

===================== ====================================================
Tool                  Purpose
===================== ====================================================
``asv``               Run benchmarks and publish the result tree.
``asv-tachyon``       Explore the published results in a browser.
``asv-spyglass``      Compare results and inspect environment differences.
``asv-perch``         Post comparison tables on pull requests.
``asv_bench_tachyon`` Collect sampling metrics and profiles.
``asv_bench_memray``  Collect peak memory metrics and profiles.
===================== ====================================================

.. toctree::
   :maxdepth: 2
   :hidden:

   usage
   views
   howto/asv_plugin
   explanation/sampling_vs_tracing
   reference/cli
   data-contract
   contributing/index

* :ref:`genindex`
* :ref:`search`
