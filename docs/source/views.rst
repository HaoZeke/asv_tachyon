=======================
Read a benchmark result
=======================


Overview
========

Each tile plots one benchmark. Filter by machine, branch and Python version
using the values in ``params``. Search by benchmark name or type.

.. image:: _static/overview.jpg
   :alt: Sparkline tiles for the selected environment

Explore a benchmark
===================

Select a tile to inspect the complete series in uPlot. The filters persist
when you switch benchmarks. Copy the URL to share the view, benchmark and
filters.

Each combination of benchmark parameters has its own colour. Use the parameter
controls to toggle a series off. The other colours stay fixed.

Compare two results
===================

In the environment comparison, the first selected environment is the baseline.
Each additional column shows a value and its ratio to that baseline. Select a
row to overlay the first two series. To isolate a code change, compare two
revisions in one environment. The default factor is 1.1, with the same
interpretation as ``asv compare``.

.. image:: _static/compare.jpg
   :alt: Before, after and ratio columns in Compare

Regressions
===========

This view reads the optional ``regressions.json`` feed from ASV. Set the
factor to filter on the ratio of the latest value to the best value. Open a
row to inspect its history in Explore with the same environment and parameter
index.

Inventory
=========

Use Published environments to compare the machine and ``params`` fields in
``index.json``. For a complete package comparison, drop two raw ASV result
files into Result files. The summary counts added, removed, changed and
unchanged components. Select All kinds to include machine attributes and
environment names.

.. image:: _static/inventory.jpg
   :alt: Package versions side by side for two result files

.. image:: _static/inventory-all-kinds.jpg
   :alt: Differences in environment names and machine attributes
