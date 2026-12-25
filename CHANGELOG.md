# Changelog

The notable changes of each version. A file in `changelog.d` describes a change of the next one.

<!-- towncrier release notes start -->

## [0.5.8](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.5.8) - 2026-07-22

- Overview no longer shows marketing text.

## [0.5.7](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.5.7) - 2026-07-22

- The Source panel detects the language of the code.

## [0.5.6](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.5.6) - 2026-07-22

- The Source panel highlights code in the colours of the theme.

## [0.5.5](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.5.5) - 2026-07-21

- Tag labels sit outside the plot, and the chart has a legend of its own.

## [0.5.4](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.5.4) - 2026-07-21

- A setting for the number of tags on the charts of Explore.

## [0.5.3](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.5.3) - 2026-07-21

- Room above the plot for rotated tag labels.

## [0.5.2](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.5.2) - 2026-07-21

- Tag markers stay readable in a history with many releases.

## [0.5.1](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.5.1) - 2026-07-21

- Fix pytest-benchmark adapter `fullname` field
- Higher-is-better coloring on Heatmap, Overview, Multiples, Explore delta
- Heatmap walks back to last measured revision (not empty columns)
- Sample fixture graphs include `{v, lo, hi, samples}` for demo distributions
- Published mute list merge (`regressions-ignore.json`)

## [0.5.0](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.5.0) - 2026-07-21

- Statistical depth: violin/strip/KDE distribution panel, mean/median/MAD, sample CI bands
- Explore: brush zoom, dual-cursor delta, commit tooltips, tag markers, report subview
- Heatmap, summary grid, multiples wall; filter chips with counts
- Progressive overview tiles; higher-is-better / throughput-aware ratios
- Mute list (localStorage + regressions-ignore.json); profile links
- Adapters for Criterion and pytest-benchmark; asv-studio workflow template
- Print stylesheet; empty/error recipes; SOTA design + showcase docs

## [0.4.0](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.4.0) - 2026-07-21

- Regressions view with interactive factor threshold.
- Multi-env Compare columns (compare-many style).
- Param multi-series overlays with stable colors.
- Preserve filters when switching benchmarks; URL hash state.
- Self-hosted DM Sans / JetBrains Mono (no Google Fonts CDN).
- Publish data-contract docs for adapters.
- A documentation site with live screenshots of Overview, Compare and Inventory.

## [0.3.0](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.3.0) - 2026-07-21

- **Inventory** view: SBOM-style environment lock diffs (added / removed /
  version-bumped / unchanged), matching `asv-spyglass env-diff` / eb-stack
  `stack_diff`.
- Published-env mode diffs the selected `params` + machine facts from
  `index.json`.
- Result-file mode: drag-drop two ASV result JSON files for full requirements
  matrix classify.

## [0.2.4](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.2.4) - 2026-07-21

- Compare shows two results with a column for their ratio.

## [0.2.3](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.2.3) - 2026-07-21

- Overview, Explore and Compare have a new layout.

## [0.2.2](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.2.2) - 2026-07-21

- Several views on one page, with a light and a dark theme.

## [0.2.1](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.2.1) - 2026-07-21

- The wheel holds the built viewer.

## [0.2.0](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.2.0) - 2026-07-21

- Reposition as a **modern ASV results UI** (not a sampling CLI / metric plugin).
- `asv-tachyon serve` and `asv-tachyon install` over `asv publish` output.
- React + uPlot frontend reading stock `index.json` + `graphs/`.

## [0.1.1](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.1.1) - 2026-07-21

- A sample measures the benchmark function itself.

## [0.1.0](https://github.com/HaoZeke/asv_tachyon/releases/tag/v0.1.0) - 2026-07-21

- First release, as a command line for sampling profiles.
