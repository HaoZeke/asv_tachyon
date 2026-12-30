import { describe, expect, it } from "vitest";
import type { AsvIndex } from "./asv";
import {
  classifyInventoryDiff,
  displayVersion,
  inventoryFromPublished,
  inventoryFromResultJson,
  summarizeChanges,
} from "./inventory";

const SAMPLE_INDEX: AsvIndex = {
  project: "demo",
  hash_length: 8,
  revision_to_hash: {},
  revision_to_date: {},
  params: {},
  graph_param_list: [],
  machines: {
    host1: { arch: "x86_64", cpu: "EPYC", os: "Linux", num_cpu: "32", ram: "64GB" },
  },
  tags: {},
  benchmarks: {},
};

describe("inventory", () => {
  it("builds inventory from published selector state and machine metadata", () => {
    const inv = inventoryFromPublished(SAMPLE_INDEX, {
      machine: "host1",
      python: "3.12",
      branch: "main",
      numpy: "2.1",
    });
    expect(inv.machine).toBe("host1");
    expect(inv.python).toBe("3.12");
    expect(inv.components.find((c) => c.name === "python")).toMatchObject({
      version: "3.12",
      kind: "runtime",
      purl: "pkg:generic/python@3.12",
    });
    expect(inv.components.find((c) => c.name === "numpy")).toMatchObject({
      version: "2.1",
      kind: "library",
    });
    expect(inv.components.find((c) => c.name === "branch")).toMatchObject({
      version: "main",
      kind: "env",
    });
    expect(inv.components.find((c) => c.name === "machine.arch")).toMatchObject({
      version: "x86_64",
      kind: "machine",
    });
  });

  it("parses raw ASV result JSON with pip+ stripping and param fallback", () => {
    const inv = inventoryFromResultJson({
      env_name: "venv-py3.12",
      python: "3.12",
      commit_hash: "deadbeef",
      params: { machine: "host1", arch: "x86_64", scipy: ["1.14.0"] },
      requirements: {
        "pip+numpy": "2.1.0",
        scipy: "",
      },
    });
    expect(inv.envName).toBe("venv-py3.12");
    expect(inv.commitHash).toBe("deadbeef");
    expect(inv.components.find((c) => c.name === "numpy")).toMatchObject({
      version: "2.1.0",
      kind: "library",
      purl: "pkg:pypi/numpy@2.1.0",
    });
    expect(inv.components.find((c) => c.name === "scipy")).toMatchObject({
      version: "1.14.0",
      kind: "library",
    });
  });

  it("classifies added, removed, unchanged, and version-bumped components", () => {
    const base = inventoryFromPublished(SAMPLE_INDEX, {
      machine: "host1",
      python: "3.12",
      numpy: "2.0",
      oldlib: "1.0",
    });
    const solved = inventoryFromPublished(SAMPLE_INDEX, {
      machine: "host1",
      python: "3.13",
      numpy: "2.0",
      newlib: "0.5",
    });

    const diff = classifyInventoryDiff(base, solved, ["library", "runtime"]);
    const byName = new Map(diff.map((d) => [d.name, d]));
    expect(byName.get("python")?.kind).toBe("version-bumped");
    expect(byName.get("numpy")?.kind).toBe("unchanged");
    expect(byName.get("oldlib")?.kind).toBe("removed");
    expect(byName.get("newlib")?.kind).toBe("added");

    expect(summarizeChanges(diff)).toEqual({
      unchanged: 1,
      added: 1,
      removed: 1,
      "version-bumped": 1,
    });

    expect(displayVersion(null)).toBe("—");
    expect(displayVersion("")).toBe("(empty)");
    expect(displayVersion("2.0")).toBe("2.0");
  });
});
