==================================
Sampling metrics vs the results UI
==================================


**asv-tachyon** is the results UI. **asv\ bench\ \_tachyon** is the
``sample_*`` metric plugin (Python 3.15 ``profiling.sampling``).
**asv\ bench\ \_memray** is the ``ray_*`` peak-memory plugin.

Both metric plugins can write HTML under ``.asv/profiles/<kind>/`` and publish
into ``profiles.json`` so Explore can open them. The UI never runs a sampler.
