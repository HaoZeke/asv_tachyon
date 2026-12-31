==================================
Sampling metrics vs the results UI
==================================


**asv-tachyon** is the results UI. The ``sample_*`` metric plugin (Python 3.15
``profiling.sampling``) lives in **asv\ bench\ \_tachyon**, and peak-memory
``ray_*`` metrics live in **asv\ bench\ \_memray**.

Both metric plugins can write HTML under ``.asv/profiles/<kind>/`` and publish
into ``profiles.json`` so Explore can open them. The UI never runs a sampler.
