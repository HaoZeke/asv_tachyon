import { describe, expect, it } from "vitest";
import {
  type AsvIndex,
  type BenchmarkInfo,
  alignDualSeries,
  buildMultiEnvRows,
  buildPairRows,
  cellLoHi,
  cellSamples,
  cellScalar,
  classifyPair,
  commitHash,
  defaultState,
  deltaClass,
  downsample,
  formatHash,
  fullCommitHash,
  graphParamStates,
  graphToPath,
  isHigherBetter,
  jumpFactor,
  multiSeriesFromGraph,
  paramCombos,
  parseHash,
  parseRegressionEntry,
  parseRegressions,
  prettyUnit,
  ratioHeatColor,
  richSeries,
  sanitizeFilename,
  seriesStats,
  tagMarkers,
  typeKey,
  valueAtRevision,
} from "./asv";

const SAMPLE_INDEX: AsvIndex = {
  project: "demo",
  hash_length: 7,
  revision_to_hash: { "1": "abcdef123456", "2": "9876543210fe" },
  revision_to_date: { "1": 1000, "2": 2000 },
  params: { machine: ["m1"], python: ["3.12", "3.13"] },
  graph_param_list: [
    { machine: "m1", python: "3.12" },
    { machine: "m1", python: "3.13" },
  ],
  machines: { m1: { arch: "x86_64", cpu: "EPYC" } },
  tags: { "v0.2.0": 2, "v0.1.0": 1 },
  benchmarks: {},
};

describe("asv graph cells and series", () => {
  it("extracts scalars, confidence bands, and samples from GraphCell variants", () => {
    expect(cellScalar(null)).toBeNull();
    expect(cellScalar(Number.NaN)).toBeNull();
    expect(cellScalar(3.5)).toBe(3.5);
    expect(cellScalar({ v: 4, lo: 3, hi: 5, samples: [3, 4, 5] })).toBe(4);
    expect(cellScalar([2, { v: 6 }, null])).toBe(4);
    expect(cellLoHi({ v: 4, lo: 3, hi: 5 })).toEqual({ lo: 3, hi: 5 });
    expect(cellLoHi(4)).toEqual({});
    expect(cellSamples({ v: 4, samples: [1, Number.NaN, 3] })).toEqual([1, 3]);
    expect(cellSamples(4)).toBeNull();

    const rich = richSeries([
      [1, { v: 10, lo: 9, hi: 11, samples: [9, 10, 11] }],
      [2, null],
      [3, 20],
    ]);
    expect(rich.x).toEqual([1, 3]);
    expect(rich.y).toEqual([10, 20]);
    expect(rich.lo).toEqual([9, null]);
    expect(rich.hi).toEqual([11, null]);
    expect(rich.samplesByRev).toEqual({ 1: [9, 10, 11] });
  });

  it("computes series stats, downsampling, revision lookup, and dual alignment", () => {
    expect(seriesStats([])).toEqual({
      latest: null,
      min: null,
      max: null,
      change: null,
      first: null,
    });
    expect(seriesStats([10, 5, 15])).toEqual({
      latest: 15,
      min: 5,
      max: 15,
      change: 0.5,
      first: 10,
    });

    const ds = downsample([0, 1, 2, 3, 4, 5], [10, 11, 12, 13, 14, 15], 3);
    expect(ds.x).toEqual([0, 3, 5]);
    expect(ds.y).toEqual([10, 13, 15]);

    const series = { x: [1, 4, 8], y: [10, 40, 80] };
    expect(valueAtRevision(series, 4)).toBe(40);
    expect(valueAtRevision(series, 6)).toBe(40);
    expect(valueAtRevision(series, 0)).toBeNull();

    expect(
      alignDualSeries({ x: [1, 3], y: [10, 30] }, { x: [2, 3], y: [20, 35] }),
    ).toEqual({
      x: [1, 2, 3],
      yA: [10, null, 30],
      yB: [null, 20, 35],
    });
  });
});

describe("asv paths, formatting, and metadata helpers", () => {
  it("sanitizes filenames including control characters and builds graph paths", () => {
    expect(sanitizeFilename('a:b/c\\d*e?"<f>|g\x00\x1f')).toBe(
      "a_b_c_d_e___f__g__",
    );
    expect(
      graphToPath("suite.time_run", {
        python: "3.12",
        machine: "m1",
        flag: "",
        unset: null,
      }),
    ).toBe("graphs/flag/machine-m1/python-3.12/unset-null/suite.time_run.json");
  });

  it("reads default state, commit hashes, tags, units, and metric direction", () => {
    expect(defaultState(SAMPLE_INDEX)).toEqual({ machine: "m1", python: "3.12" });
    expect(commitHash(SAMPLE_INDEX, 1)).toBe("abcdef1");
    expect(fullCommitHash(SAMPLE_INDEX, 2)).toBe("9876543210fe");
    expect(tagMarkers(SAMPLE_INDEX)).toEqual([
      { name: "v0.1.0", revision: 1 },
      { name: "v0.2.0", revision: 2 },
    ]);

    expect(prettyUnit(0.0025, "seconds")).toBe("2.500ms");
    expect(prettyUnit(512, "bytes")).toBe("512B");
    expect(prettyUnit(2_500_000, "bytes")).toBe("2.50MB");
    expect(prettyUnit(1_500_000, "ops/s")).toBe("1.50Mops/s");

    expect(isHigherBetter({ type: "time", unit: "seconds" })).toBe(false);
    expect(isHigherBetter({ type: "track", unit: "count" })).toBe(true);
    expect(isHigherBetter({ type: "time", unit: "seconds", less_is_better: false })).toBe(true);
    expect(isHigherBetter({ type: "track", unit: "ops/s", less_is_better: true })).toBe(false);

    expect(typeKey("peakmem")).toBe("peak");
    expect(typeKey("memory")).toBe("mem");
    expect(typeKey("track")).toBe("track");
    expect(typeKey("time")).toBe("time");
    expect(typeKey("custom")).toBe("other");
  });
});

describe("asv pair classification, multi-env rows, params, regressions, and hash", () => {
  it("classifies pairwise deltas and builds sorted pair and multi-env rows", () => {
    expect(classifyPair(10, 20, 1.1, false)).toEqual({ ratio: 2, mark: "+", color: "red" });
    expect(classifyPair(20, 10, 1.1, false)).toEqual({ ratio: 0.5, mark: "-", color: "green" });
    expect(classifyPair(10, 20, 1.1, true)).toEqual({ ratio: 2, mark: "-", color: "green" });
    expect(classifyPair(10, 10.2, 1.1, false)).toEqual({
      ratio: 1.02,
      mark: "~",
      color: "default",
    });
    expect(classifyPair(10, null, 1.1, false)).toEqual({
      ratio: null,
      mark: "!",
      color: "red",
    });
    expect(classifyPair(0, 5, 1.1, false)).toEqual({
      ratio: null,
      mark: "x",
      color: "grey",
    });

    expect(deltaClass(0.2, false)).toBe("delta-up");
    expect(deltaClass(-0.2, false)).toBe("delta-down");
    expect(deltaClass(0.2, true)).toBe("delta-down");
    expect(deltaClass(0.01, false)).toBe("muted");
    expect(ratioHeatColor(1.3, false)).toContain("var(--danger) 55%");
    expect(ratioHeatColor(1.3, true)).toContain("var(--ok) 55%");

    const rows = buildPairRows(
      ["b.fast", "b.slow", "b.same"],
      {
        "b.fast": { unit: "seconds", type: "time" },
        "b.slow": { unit: "seconds", type: "time" },
        "b.same": { unit: "seconds", type: "time" },
      },
      { "b.fast": 10, "b.slow": 10, "b.same": 10 },
      { "b.fast": 5, "b.slow": 20, "b.same": 10 },
      { factor: 1.1, onlyChanged: true, sort: "default" },
    );
    expect(rows.map((r) => r.name)).toEqual(["b.slow", "b.fast"]);

    const cols = graphParamStates(SAMPLE_INDEX);
    expect(cols).toHaveLength(2);
    const multiRows = buildMultiEnvRows(
      ["b.a", "b.b"],
      { "b.a": { unit: "seconds", type: "time" }, "b.b": { unit: "seconds", type: "time" } },
      { "b.a": 10, "b.b": 10 },
      [{ "b.a": 10, "b.b": 20 }],
      { onlyChanged: true },
    );
    expect(multiRows.map((r) => r.name)).toEqual(["b.b"]);
  });

  it("expands parameter cartesian products and multi-series graphs", () => {
    const bench: BenchmarkInfo = {
      name: "suite.mul",
      unit: "seconds",
      type: "time",
      param_names: ["n", "dtype"],
      params: [
        ["10", "100"],
        ["f32", "f64"],
      ],
    };
    const combos = paramCombos(bench);
    expect(combos.map((c) => c.label)).toEqual([
      "n=10, dtype=f32",
      "n=10, dtype=f64",
      "n=100, dtype=f32",
      "n=100, dtype=f64",
    ]);

    const expanded = multiSeriesFromGraph(
      [
        [1, [1, 2, 3, 4]],
        [2, [2, 4, 6, 8]],
      ],
      combos,
      [1, 3],
    );
    expect(expanded.x).toEqual([1, 2]);
    expect(expanded.series.map((s) => s.index)).toEqual([1, 3]);
    expect(expanded.series[0].y).toEqual([2, 4]);
    expect(expanded.series[1].y).toEqual([4, 8]);
  });

  it("parses ASV regressions.json entries and round-trips URL hash state", () => {
    expect(parseRegressionEntry(["short"])).toBeNull();
    const parsed = parseRegressions({
      regressions: [
        [
          "suite.bench(10)",
          "graphs/m1/suite.bench.json",
          { machine: "m1", extra: null },
          0,
          2.0,
          1.0,
          [[1, 2, 1.0, 2.0]],
        ],
      ],
    });
    expect(parsed).toHaveLength(1);
    expect(parsed[0].benchmarkBase).toBe("suite.bench");
    expect(parsed[0].factor).toBeCloseTo(2.0, 6);
    expect(jumpFactor(parsed[0].jumps[0])).toBeCloseTo(2.0, 6);

    const hash = formatHash({
      view: "compare",
      bench: "suite.bench",
      factor: 1.25,
      pairMode: "env",
      params: [0, 2],
      envs: [0, 1],
      types: ["time", "mem"],
      onlyRegressed: true,
      machines: ["m1", "m2"],
      sub: "report",
      filters: { machine: "m1", python: "3.12", numpy: "2.0" },
    });
    expect(parseHash(hash)).toEqual({
      view: "compare",
      bench: "suite.bench",
      factor: 1.25,
      pairMode: "env",
      params: [0, 2],
      envs: [0, 1],
      types: ["time", "mem"],
      onlyRegressed: true,
      machines: ["m1", "m2"],
      sub: "report",
      filters: { machine: "m1", python: "3.12", numpy: "2.0" },
    });
  });
});
