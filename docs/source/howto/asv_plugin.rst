==============
ASV plugin GUI
==============


Optional HTML opener for ``asv profile --gui=tachyon``:

.. code:: json

   { "plugins": ["asv_tachyon.plugin"] }

Opens Tachyon / memray HTML reports. For cProfile dumps, use snakeviz. For
sampling metrics, install ``asv_bench_tachyon`` and enable
``sample_save_profile`` (or set ``ASV_BENCH_TACHYON_PROFILE`` to 1).
