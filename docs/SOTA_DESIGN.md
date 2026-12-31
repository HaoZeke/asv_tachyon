# Design notes: static-first SOTA

## Principles

1. Host statically on GitHub Pages with no API. Sidecars are optional JSON next to `index.json`.
2. Keep the stock ASV data contract for basic time series; extend graph *cells* only as an option.
3. Show Criterion-style distribution and report subviews when samples exist, without Criterion lock-in.
4. Provide heatmaps, chips, and virtualization on open static hosting without cloud accounts.
5. Keep motion sparse: CSS transitions only, no confetti.

## Extended graph cell

```json
[12, { "v": 1.2e-5, "lo": 1.1e-5, "hi": 1.3e-5, "samples": [1.15e-5, 1.2e-5, ...] }]
```

Classic `[12, 1.2e-5]` still works.

## Sidecars

| File | Role |
|------|------|
| `commits.json` | hash/revision -> subject |
| `profiles.json` | bench@rev -> static HTML path |
| `regressions-ignore.json` | team mute list |
| `samples/...` | optional external sample vectors |

## Non-goals

- Cloud runners / isolation (CodSpeed)
- Replacing Criterion local HTML reports for pure Rust crates (use adapter instead)
