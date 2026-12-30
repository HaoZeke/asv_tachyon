import { afterEach, describe, expect, it, vi } from "vitest";
import {
  commitMessage,
  loadCommits,
  loadProfiles,
  loadSiblingSamples,
  profilePath,
} from "./sidecars";

describe("sidecars loaders", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("loads commits.json in by_revision/by_hash and flat formats", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          by_revision: { "1": "feat: initial", "2": "perf: tune loop" },
          by_hash: {
            "1111111111111111": "feat: initial",
            "2222222222222222": "perf: tune loop",
          },
        }),
      }),
    );

    const commits = await loadCommits("/site/");
    expect(commitMessage(commits, 1, "1111111111111111")).toBe("feat: initial");
    expect(commitMessage(commits, 99, "22222222")).toBe("perf: tune loop");
    expect(commitMessage(commits, 99, "ffffffff")).toBeNull();

    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValueOnce({
        ok: true,
        json: async () => ({ "5": "rev five", abcdef12: "hash hit" }),
      }),
    );
    const flat = await loadCommits();
    expect(commitMessage(flat, 5)).toBe("rev five");
    expect(commitMessage(flat, 0, "abcdef1299")).toBe("hash hit");
  });

  it("loads profiles.json and resolves bench@rev before bare bench", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          paths: {
            "sample_hot@10": "profiles/tachyon/hot-10.html",
            sample_hot: "profiles/tachyon/hot.html",
          },
        }),
      }),
    );
    const prof = await loadProfiles();
    expect(profilePath(prof, "sample_hot", 10)).toBe("profiles/tachyon/hot-10.html");
    expect(profilePath(prof, "sample_hot", 9)).toBe("profiles/tachyon/hot.html");
    expect(profilePath(prof, "missing", 1)).toBeNull();
  });

  it("loads sibling samples/<graph path> and filters non-finite numbers", async () => {
    const fetchMock = vi.fn().mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        "1": [0.1, 0.2, null, "bad", 0.3],
        "2": [0.05, 0.06],
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const samples = await loadSiblingSamples(
      "graphs/branch-main/machine-box/time_sort.json",
      "/site/",
    );
    expect(fetchMock).toHaveBeenCalledWith(
      "/site/samples/branch-main/machine-box/time_sort.json",
    );
    expect(samples).toEqual({
      "1": [0.1, 0.2, 0.3],
      "2": [0.05, 0.06],
    });
  });
});
