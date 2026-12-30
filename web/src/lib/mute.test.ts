import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  isMuted,
  loadMuteList,
  loadPublishedMuteList,
  mergeMuteLists,
  saveMuteList,
  toggleMute,
} from "./mute";

describe("mute list helpers", () => {
  const store = new Map<string, string>();

  beforeEach(() => {
    store.clear();
    vi.stubGlobal("localStorage", {
      getItem: (k: string) => store.get(k) ?? null,
      setItem: (k: string, v: string) => {
        store.set(k, v);
      },
      removeItem: (k: string) => {
        store.delete(k);
      },
      clear: () => store.clear(),
    });
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("saves, loads, deduplicates, sorts, and toggles mute entries", () => {
    expect(loadMuteList()).toEqual([]);
    saveMuteList(["b.z", "b.a", "b.z"]);
    expect(loadMuteList()).toEqual(["b.a", "b.z"]);
    expect(isMuted(["b.a", "b.z"], "b.a")).toBe(true);
    expect(isMuted(["b.a", "b.z"], "b.c")).toBe(false);

    expect(toggleMute(["b.a"], "b.b")).toEqual(["b.a", "b.b"]);
    expect(toggleMute(["b.a", "b.b"], "b.a")).toEqual(["b.b"]);
    expect(mergeMuteLists(["b.c", "b.a"], ["b.b", "b.a"])).toEqual([
      "b.a",
      "b.b",
      "b.c",
    ]);

    store.set("asv-tachyon-mute", "{not-json");
    expect(loadMuteList()).toEqual([]);
  });

  it("loads published mute lists in array, object, and error shapes", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValueOnce({
        ok: true,
        json: async () => ["suite.one", "suite.two"],
      }),
    );
    expect(await loadPublishedMuteList("/base/")).toEqual([
      "suite.one",
      "suite.two",
    ]);

    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          mute: ["a"],
          ignore: ["b", "a"],
          benchmarks: ["c"],
          names: ["d"],
        }),
      }),
    );
    expect(await loadPublishedMuteList()).toEqual(["a", "b", "c", "d"]);

    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValueOnce({ ok: false, status: 404 }),
    );
    expect(await loadPublishedMuteList()).toEqual([]);

    vi.stubGlobal("fetch", vi.fn().mockRejectedValueOnce(new Error("offline")));
    expect(await loadPublishedMuteList()).toEqual([]);
  });
});
