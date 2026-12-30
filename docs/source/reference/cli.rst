===
CLI
===


``asv-tachyon`` exposes three subcommands:

+----------------------------------------------+-------------------------------------+
| Command                                      | Purpose                             |
+==============================================+=====================================+
| ``asv-tachyon serve [html_dir]``             | Serve modern UI over published      |
|                                              | results                             |
+----------------------------------------------+-------------------------------------+
| ``asv-tachyon install html_dir``             | Copy SPA shell into ``html_dir``    |
+----------------------------------------------+-------------------------------------+
| ``asv-tachyon sidecars --html-dir html_dir`` | Emit ``commits.json`` and           |
|                                              | ``samples/`` sidecars               |
+----------------------------------------------+-------------------------------------+

``sidecars`` reads ``index.json`` in ``html_dir``, resolves commit subjects
via ``git log`` (``--repo``, default ``.``) into ``commits.json``, and lifts
per-revision sample vectors from ASV result JSONs (``--results-dir``, default
``<html_dir>/../results`` or ``.asv/results``) into ``samples/``. Pass
``--no-commits`` or ``--no-samples`` to emit only one sidecar.

There is no ``sample`` / ``replay`` CLI here. Sampling metrics and flamegraph
artifacts come from ``asv_bench_tachyon`` / ``asv_bench_memray``.
