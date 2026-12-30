"""Tests for commits.json and samples/ sidecar generation."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from asv_tachyon.cli import main
from asv_tachyon.paths import graph_to_disk_path
from asv_tachyon.sidecars import (
    extract_benchmark_samples,
    generate_sidecars,
    write_commits_sidecar,
    write_samples_sidecars,
)
from asv_tachyon.util import TachyonError


def _git(repo: Path, *args: str) -> str:
    env = {
        "GIT_AUTHOR_NAME": "Test User",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "Test User",
        "GIT_COMMITTER_EMAIL": "test@example.com",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "PATH": "/usr/bin:/bin:/usr/local/bin",
    }
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )
    return proc.stdout.strip()


def _make_git_repo(repo: Path) -> tuple[str, str]:
    repo.mkdir(parents=True, exist_ok=True)
    _git(repo, "init", "-b", "main")
    (repo / "a.txt").write_text("v1\n", encoding="utf-8")
    _git(repo, "add", "a.txt")
    _git(repo, "commit", "-m", "feat: initial benchmark suite")
    h1 = _git(repo, "rev-parse", "HEAD")

    (repo / "a.txt").write_text("v2\n", encoding="utf-8")
    _git(repo, "add", "a.txt")
    _git(repo, "commit", "-m", "perf: vectorize inner loop")
    h2 = _git(repo, "rev-parse", "HEAD")
    return h1, h2


def test_write_commits_sidecar_resolves_full_and_short_hashes(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    h1, h2 = _make_git_repo(repo)

    html_dir = tmp_path / "html"
    html_dir.mkdir()
    index = {
        "project": "demo",
        "revision_to_hash": {
            "2": h2[:10],
            "1": h1,
            "3": "deadbeef0000",
            "4": "--not-a-hash",
        },
        "graph_param_list": [],
        "benchmarks": {},
    }
    (html_dir / "index.json").write_text(json.dumps(index), encoding="utf-8")

    out_path, count = write_commits_sidecar(html_dir, repo)
    assert out_path == html_dir / "commits.json"
    assert count == 2

    data = json.loads(out_path.read_text(encoding="utf-8"))
    assert list(data["by_revision"].keys()) == ["1", "2"]
    assert data["by_revision"]["1"] == "feat: initial benchmark suite"
    assert data["by_revision"]["2"] == "perf: vectorize inner loop"
    assert data["by_hash"][h1] == "feat: initial benchmark suite"
    assert data["by_hash"][h2[:10]] == "perf: vectorize inner loop"
    assert "3" not in data["by_revision"]
    assert "4" not in data["by_revision"]


def test_write_samples_sidecars_asv_v2_and_multi_branch(tmp_path: Path) -> None:
    asv_dir = tmp_path / ".asv"
    html_dir = asv_dir / "html"
    results_dir = asv_dir / "results" / "host one"
    results_dir.mkdir(parents=True)
    html_dir.mkdir(parents=True)

    gp_main = {
        "branch": "main",
        "machine": "host one",
        "python": "3.12",
        "env-OPENBLAS_NUM_THREADS": "1",
        "optional": None,
        "req-benchmark": "2.0",
    }
    gp_other = {
        "branch": "feature",
        "machine": "host one",
        "python": "3.12",
        "env-OPENBLAS_NUM_THREADS": "1",
        "optional": None,
        "req-benchmark": "2.0",
    }

    h1 = "1111111111111111111111111111111111111111"
    h2 = "2222222222222222222222222222222222222222"
    index = {
        "project": "demo",
        "revision_to_hash": {"1": h1, "2": h2},
        "graph_param_list": [gp_main, gp_other],
        "benchmarks": {
            "time_sort": {
                "name": "time_sort",
                "type": "time",
                "unit": "seconds",
                "params": [],
            },
            "time_keys": {
                "name": "time_keys",
                "type": "time",
                "unit": "seconds",
                "params": [["10", "100"]],
            },
        },
    }
    (html_dir / "index.json").write_text(json.dumps(index), encoding="utf-8")

    # Populate graphs/: rev 1 on main only, rev 2 on both main and feature.
    for bench, gp, pts in [
        ("time_sort", gp_main, [[1, 0.012], [2, 0.009]]),
        ("time_sort", gp_other, [[2, 0.009]]),
        ("time_keys", gp_main, [[1, [0.1, 0.2]]]),
    ]:
        gpath = html_dir / graph_to_disk_path(bench, gp, root="graphs")
        gpath.parent.mkdir(parents=True, exist_ok=True)
        gpath.write_text(json.dumps(pts), encoding="utf-8")

    columns = ["result", "params", "version", "samples"]
    r1 = {
        "commit_hash": h1,
        "params": {"machine": "host one", "python": "3.12", "benchmark": "2.0"},
        "env_vars": {"OPENBLAS_NUM_THREADS": "1"},
        "result_columns": columns,
        "results": {
            "time_sort": [[0.012], [], "v1", [[0.011, 0.012, 0.013]]],
            "time_keys": [
                [0.1, 0.2],
                [["10", "100"]],
                "v1",
                [[0.09, 0.11], [0.19, 0.21]],
            ],
            "time_no_samples": [[0.5], [], "v1"],
        },
    }
    r2 = {
        "commit_hash": h2,
        "params": {"machine": "host one", "python": "3.12", "benchmark": "2.0"},
        "env_vars": {"OPENBLAS_NUM_THREADS": "1"},
        "result_columns": columns,
        "results": {
            "time_sort": [[0.009], [], "v1", [[0.008, 0.009, 0.010]]],
        },
    }
    (results_dir / f"{h1[:8]}-venv.json").write_text(json.dumps(r1), encoding="utf-8")
    (results_dir / f"{h2[:8]}-venv.json").write_text(json.dumps(r2), encoding="utf-8")
    (results_dir / "machine.json").write_text(
        json.dumps({"machine": "host one"}), encoding="utf-8"
    )

    files, points = write_samples_sidecars(html_dir, asv_dir / "results")
    assert files == 3
    assert points == 4

    sort_main = html_dir / graph_to_disk_path("time_sort", gp_main, root="samples")
    sort_other = html_dir / graph_to_disk_path("time_sort", gp_other, root="samples")
    keys_main = html_dir / graph_to_disk_path("time_keys", gp_main, root="samples")
    keys_other = html_dir / graph_to_disk_path("time_keys", gp_other, root="samples")

    assert "machine-host one" in str(sort_main)
    assert json.loads(sort_main.read_text(encoding="utf-8")) == {
        "1": [0.011, 0.012, 0.013],
        "2": [0.008, 0.009, 0.010],
    }
    assert json.loads(sort_other.read_text(encoding="utf-8")) == {
        "2": [0.008, 0.009, 0.010],
    }
    assert json.loads(keys_main.read_text(encoding="utf-8")) == {
        "1": [0.09, 0.11],
    }
    assert not keys_other.exists()


def test_write_samples_sidecars_legacy_v1_format(tmp_path: Path) -> None:
    html_dir = tmp_path / "html"
    results_dir = tmp_path / "results"
    html_dir.mkdir()
    results_dir.mkdir()

    gp = {"branch": "main", "machine": "m1", "python": "3.12"}
    h1 = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    index = {
        "project": "demo",
        "revision_to_hash": {"1": h1},
        "graph_param_list": [gp],
        "benchmarks": {},
    }
    (html_dir / "index.json").write_text(json.dumps(index), encoding="utf-8")

    legacy = {
        "commit_hash": h1,
        "params": {"machine": "m1", "python": "3.12"},
        "results": {
            "time_legacy": {"result": [0.4], "samples": [0.39, 0.40, 0.41]},
        },
    }
    (results_dir / "legacy.json").write_text(json.dumps(legacy), encoding="utf-8")

    files, points = write_samples_sidecars(html_dir, results_dir)
    assert files == 1
    assert points == 1
    out = html_dir / graph_to_disk_path("time_legacy", gp, root="samples")
    assert json.loads(out.read_text(encoding="utf-8")) == {"1": [0.39, 0.40, 0.41]}


def test_extract_benchmark_samples_edge_cases() -> None:
    assert extract_benchmark_samples(None) is None
    assert extract_benchmark_samples([]) is None
    assert extract_benchmark_samples([None, [1.0, float("nan"), 2.0]]) == [1.0, 2.0]
    assert extract_benchmark_samples([True, False]) is None


def test_cli_sidecars_end_to_end_and_errors(tmp_path: Path) -> None:
    repo = tmp_path / "proj"
    h1, _h2 = _make_git_repo(repo)
    html_dir = repo / ".asv" / "html"
    results_dir = repo / ".asv" / "results" / "box"
    html_dir.mkdir(parents=True)
    results_dir.mkdir(parents=True)

    gp = {"branch": "main", "machine": "box", "python": "3.12"}
    (html_dir / "index.json").write_text(
        json.dumps(
            {
                "project": "demo",
                "revision_to_hash": {"1": h1},
                "graph_param_list": [gp],
                "benchmarks": {},
            }
        ),
        encoding="utf-8",
    )
    (results_dir / "r1.json").write_text(
        json.dumps(
            {
                "commit_hash": h1,
                "params": {"machine": "box", "python": "3.12"},
                "result_columns": ["result", "samples"],
                "results": {"time_x": [[1.5], [[1.4, 1.5, 1.6]]]},
            }
        ),
        encoding="utf-8",
    )

    rc = main(["sidecars", "--html-dir", str(html_dir), "--repo", str(repo)])
    assert rc == 0
    assert (html_dir / "commits.json").is_file()
    sample_file = html_dir / graph_to_disk_path("time_x", gp, root="samples")
    assert sample_file.is_file()

    with pytest.raises(SystemExit):
        main(["sidecars", "--html-dir", str(tmp_path / "missing")])

    with pytest.raises(TachyonError, match="Not a git repository"):
        generate_sidecars(html_dir, repo=tmp_path / "not-a-repo", include_samples=False)

    with pytest.raises(TachyonError, match="Results directory does not exist"):
        generate_sidecars(
            html_dir,
            results_dir=tmp_path / "no-results",
            include_commits=False,
        )
