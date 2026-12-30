import { describe, expect, it } from "vitest";
import {
  changePhrase,
  distSummary,
  kdeBandwidth,
  kdeCurve,
  mad,
  mean,
  median,
  stdev,
} from "./stats";

describe("stats", () => {
  it("computes mean, median, mad, and stdev including edge cases", () => {
    expect(mean([])).toBeNull();
    expect(median([])).toBeNull();
    expect(mad([])).toBeNull();
    expect(stdev([])).toBeNull();
    expect(stdev([42])).toBe(0);

    expect(mean([1, 2, 3, 4])).toBe(2.5);
    expect(median([10, 2, 6])).toBe(6);
    expect(median([1, 2, 3, 4])).toBe(2.5);
    expect(mad([1, 1, 2, 2, 4, 6, 9])).toBe(1);
    expect(stdev([2, 4, 4, 4, 5, 5, 7, 9])).toBeCloseTo(2.1380899, 5);
  });

  it("summarizes finite samples and ignores non-finite values", () => {
    expect(distSummary([])).toBeNull();
    expect(distSummary([Number.NaN, Number.POSITIVE_INFINITY])).toBeNull();

    const s = distSummary([10, Number.NaN, 20, 30, Number.NEGATIVE_INFINITY]);
    expect(s).not.toBeNull();
    expect(s!.n).toBe(3);
    expect(s!.mean).toBe(20);
    expect(s!.median).toBe(20);
    expect(s!.mad).toBe(10);
    expect(s!.min).toBe(10);
    expect(s!.max).toBe(30);
    expect(s!.stdev).toBeCloseTo(10, 6);
  });

  it("computes positive KDE bandwidth and normalized density curve", () => {
    expect(kdeBandwidth([5])).toBe(1);
    const bw = kdeBandwidth([1, 2, 3, 4, 5]);
    expect(bw).toBeGreaterThan(0);

    expect(kdeCurve([])).toEqual({ x: [], y: [] });
    const curve = kdeCurve([1, 2, 3, 4, 5], 32);
    expect(curve.x).toHaveLength(32);
    expect(curve.y).toHaveLength(32);
    expect(curve.x[0]).toBeLessThan(1);
    expect(curve.x[31]).toBeGreaterThan(5);
    expect(curve.y.every((v) => v >= 0 && Number.isFinite(v))).toBe(true);
    // Peak density near the center of the symmetric sample
    expect(curve.y[15]).toBeGreaterThan(curve.y[0]);
  });

  it("formats change phrases for lower-is-better and higher-is-better metrics", () => {
    expect(changePhrase(0, 5, false).phrase).toBe("n/a");
    expect(changePhrase(10, 10, false)).toEqual({
      factor: 1,
      pct: 0,
      phrase: "unchanged",
      improved: false,
    });

    const fasterLower = changePhrase(10, 5, false);
    expect(fasterLower.improved).toBe(true);
    expect(fasterLower.factor).toBeCloseTo(2, 6);
    expect(fasterLower.phrase).toBe("2.00x faster");

    const slowerLower = changePhrase(5, 10, false);
    expect(slowerLower.improved).toBe(false);
    expect(slowerLower.factor).toBeCloseTo(2, 6);
    expect(slowerLower.phrase).toBe("2.00x slower");

    const fasterHigher = changePhrase(100, 200, true);
    expect(fasterHigher.improved).toBe(true);
    expect(fasterHigher.factor).toBeCloseTo(2, 6);
    expect(fasterHigher.phrase).toBe("2.00x faster");

    const slowerHigher = changePhrase(200, 100, true);
    expect(slowerHigher.improved).toBe(false);
    expect(slowerHigher.factor).toBeCloseTo(2, 6);
    expect(slowerHigher.phrase).toBe("2.00x slower");

    const slightImprove = changePhrase(1000, 995, false);
    expect(slightImprove.improved).toBe(true);
    expect(slightImprove.phrase).toBe("0.5% faster");
  });
});
