"""Generate static sidecars (commits.json and samples/) for a published html_dir."""

from __future__ import annotations

import json
import math
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from asv_tachyon.paths import graph_to_disk_path
from asv_tachyon.util import TachyonError

_HEX_HASH_RE = re.compile(r"^[0-9a-fA-F]{4,64}$")
_SKIP_RESULT_FILENAMES = frozenset({"benchmarks.json", "machine.json"})


@dataclass
class SidecarReport:
    """Summary of sidecar artifacts written to html_dir."""

    commits_written: int = 0
    commits_path: Path | None = None
    sample_files_written: int = 0
    sample_points_written: int = 0
    skipped: list[str] = field(default_factory=list)


def _load_index(html_dir: Path) -> dict[str, Any]:
    index_path = html_dir / "index.json"
    if not index_path.is_file():
        raise TachyonError(f"No index.json in {html_dir} (run `asv publish` first)")
    try:
        data = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TachyonError(f"Failed to read {index_path}: {exc}") from exc
    if not isinstance(data, dict):
        raise TachyonError(f"Expected JSON object in {index_path}")
    return data


def _is_git_repo(repo: Path) -> bool:
    if not repo.is_dir():
        return False
    proc = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--git-dir"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return proc.returncode == 0


def _revision_sort_key(rev: str) -> tuple[int, int | str]:
    try:
        return (0, int(rev))
    except ValueError:
        return (1, rev)


def resolve_commit_subjects(
    repo: Path,
    revision_to_hash: dict[str, Any],
) -> tuple[dict[str, str], dict[str, str]]:
    """Resolve commit subjects for revisions listed in index.json."""
    if not _is_git_repo(repo):
        raise TachyonError(f"Not a git repository: {repo}")

    # Collect all reachable commit subjects in one git call.
    all_subjects: dict[str, str] = {}
    proc = subprocess.run(
        ["git", "-C", str(repo), "log", "--all", "--format=%H%x00%s"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode == 0:
        for line in proc.stdout.splitlines():
            if "\x00" not in line:
                continue
            full_hash, subject = line.split("\x00", 1)
            subject = subject.strip()
            if full_hash and subject:
                all_subjects[full_hash.lower()] = subject

    by_revision: dict[str, str] = {}
    by_hash: dict[str, str] = {}
    single_cache: dict[str, str | None] = {}

    for rev in sorted((str(k) for k in revision_to_hash), key=_revision_sort_key):
        raw_hash = revision_to_hash.get(rev)
        if not isinstance(raw_hash, str):
            continue
        commit_hash = raw_hash.strip()
        if not _HEX_HASH_RE.match(commit_hash):
            continue
        lower = commit_hash.lower()

        subject = all_subjects.get(lower)
        if subject is None and len(lower) < 40:
            matches = [s for h, s in all_subjects.items() if h.startswith(lower)]
            if len(matches) == 1:
                subject = matches[0]

        if subject is None:
            if lower not in single_cache:
                fallback = subprocess.run(
                    [
                        "git",
                        "-C",
                        str(repo),
                        "log",
                        "-1",
                        "--format=%s",
                        commit_hash,
                        "--",
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    check=False,
                )
                subj = fallback.stdout.strip() if fallback.returncode == 0 else ""
                single_cache[lower] = subj or None
            subject = single_cache[lower]

        if subject:
            by_revision[rev] = subject
            by_hash[commit_hash] = subject

    return by_revision, by_hash


def write_commits_sidecar(
    html_dir: Path,
    repo: Path,
    index: dict[str, Any] | None = None,
) -> tuple[Path, int]:
    """Write commits.json into html_dir from index.json and git history."""
    html_dir = html_dir.resolve()
    data = index if index is not None else _load_index(html_dir)
    rev_to_hash = data.get("revision_to_hash")
    if not isinstance(rev_to_hash, dict):
        rev_to_hash = {}

    by_revision, by_hash = resolve_commit_subjects(repo.resolve(), rev_to_hash)
    out_path = html_dir / "commits.json"
    payload = {
        "by_revision": by_revision,
        "by_hash": by_hash,
    }
    out_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return out_path, len(by_revision)


def _finite_float_list(values: Any) -> list[float] | None:
    if not isinstance(values, list) or not values:
        return None
    out: list[float] = []
    for item in values:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            return None
        val = float(item)
        if math.isfinite(val):
            out.append(val)
    return out or None


def extract_benchmark_samples(raw_samples: Any) -> list[float] | None:
    """Normalize ASV v1/v2 per-benchmark sample payloads into a flat float list."""
    if not isinstance(raw_samples, list) or not raw_samples:
        return None
    direct = _finite_float_list(raw_samples)
    if direct is not None:
        return direct
    for combo in raw_samples:
        vec = _finite_float_list(combo)
        if vec is not None:
            return vec
    return None


def _result_env_params(result_data: dict[str, Any]) -> dict[str, str]:
    params: dict[str, str] = {}
    raw_params = result_data.get("params")
    if isinstance(raw_params, dict):
        for k, v in raw_params.items():
            params[str(k)] = "" if v is None else str(v)
    if "python" not in params and isinstance(result_data.get("python"), str):
        params["python"] = result_data["python"]
    env_vars = result_data.get("env_vars")
    if isinstance(env_vars, dict):
        for k, v in env_vars.items():
            params[f"env-{k}"] = "" if v is None else str(v)
    return params


def _matches_graph_params(
    res_params: dict[str, str],
    graph_params: dict[str, Any],
) -> bool:
    for key, expected in graph_params.items():
        if key == "branch":
            continue
        if expected is None:
            if key in res_params:
                return False
            if key.startswith("req-") and key[4:] in res_params:
                return False
            continue
        expected_str = str(expected)
        if key in res_params:
            if res_params[key] != expected_str:
                return False
        elif key.startswith("req-") and key[4:] in res_params:
            if res_params[key[4:]] != expected_str:
                return False
        else:
            return False
    return True


def _iter_result_samples(result_data: dict[str, Any]) -> list[tuple[str, list[float]]]:
    results = result_data.get("results")
    if not isinstance(results, dict):
        return []

    columns = result_data.get("result_columns")
    out: list[tuple[str, list[float]]] = []

    if isinstance(columns, list):
        try:
            samples_idx = columns.index("samples")
        except ValueError:
            return []
        for bench_name, row in results.items():
            if not isinstance(row, list) or samples_idx >= len(row):
                continue
            vec = extract_benchmark_samples(row[samples_idx])
            if vec:
                out.append((str(bench_name), vec))
        return out

    # Legacy ASV v1 format: results[bench] is a dict with optional "samples".
    for bench_name, entry in results.items():
        if not isinstance(entry, dict):
            continue
        vec = extract_benchmark_samples(entry.get("samples"))
        if vec:
            out.append((str(bench_name), vec))
    return out


def _read_graph_revisions(
    graph_path: Path,
    cache: dict[Path, set[str] | None],
) -> set[str] | None:
    if graph_path in cache:
        return cache[graph_path]
    if not graph_path.is_file():
        cache[graph_path] = None
        return None
    try:
        points = json.loads(graph_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        cache[graph_path] = None
        return None
    if not isinstance(points, list):
        cache[graph_path] = None
        return None
    revs: set[str] = set()
    for pt in points:
        if isinstance(pt, list) and pt:
            revs.add(str(pt[0]))
    cache[graph_path] = revs
    return revs


def _revisions_for_hash(
    commit_hash: str,
    hash_to_revs: dict[str, list[str]],
) -> list[str]:
    lower = commit_hash.lower()
    exact = hash_to_revs.get(lower)
    if exact:
        return exact
    matched: list[str] = []
    for known_hash, revs in hash_to_revs.items():
        if known_hash.startswith(lower) or lower.startswith(known_hash):
            matched.extend(revs)
    return matched


def write_samples_sidecars(
    html_dir: Path,
    results_dir: Path,
    index: dict[str, Any] | None = None,
) -> tuple[int, int]:
    """Lift per-revision sample vectors from ASV results into html_dir/samples/."""
    html_dir = html_dir.resolve()
    results_dir = results_dir.resolve()
    if not results_dir.is_dir():
        raise TachyonError(f"Results directory does not exist: {results_dir}")

    data = index if index is not None else _load_index(html_dir)
    rev_to_hash = data.get("revision_to_hash")
    graph_param_list = data.get("graph_param_list")
    if not isinstance(rev_to_hash, dict) or not isinstance(graph_param_list, list):
        return 0, 0

    hash_to_revs: dict[str, list[str]] = {}
    for rev, h in rev_to_hash.items():
        if isinstance(h, str) and h.strip():
            hash_to_revs.setdefault(h.strip().lower(), []).append(str(rev))

    valid_states: list[dict[str, str | None]] = [
        {str(k): (None if v is None else str(v)) for k, v in gp.items()}
        for gp in graph_param_list
        if isinstance(gp, dict)
    ]

    # rel_path (under samples/) -> { rev_str -> samples[] }
    collected: dict[Path, dict[str, list[float]]] = {}
    graph_rev_cache: dict[Path, set[str] | None] = {}
    graphs_dir = html_dir / "graphs"
    has_graphs = graphs_dir.is_dir() and any(graphs_dir.rglob("*.json"))

    for path in sorted(results_dir.rglob("*.json")):
        if path.name in _SKIP_RESULT_FILENAMES or not path.is_file():
            continue
        try:
            res_data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(res_data, dict):
            continue
        commit_hash = res_data.get("commit_hash")
        if not isinstance(commit_hash, str) or not commit_hash.strip():
            continue
        revs = _revisions_for_hash(commit_hash.strip(), hash_to_revs)
        if not revs:
            continue

        bench_samples = _iter_result_samples(res_data)
        if not bench_samples:
            continue

        res_params = _result_env_params(res_data)
        matched_states = [
            gp for gp in valid_states if _matches_graph_params(res_params, gp)
        ]
        if not matched_states:
            continue

        for bench_name, vec in bench_samples:
            for gp in matched_states:
                graph_rel = graph_to_disk_path(bench_name, gp, root="graphs")
                graph_revs = _read_graph_revisions(
                    html_dir / graph_rel, graph_rev_cache
                )
                if graph_revs is not None:
                    target_revs = [r for r in revs if r in graph_revs]
                elif has_graphs:
                    target_revs = []
                else:
                    target_revs = revs
                if not target_revs:
                    continue
                sample_rel = graph_to_disk_path(bench_name, gp, root="samples")
                bucket = collected.setdefault(sample_rel, {})
                for rev in target_revs:
                    bucket[rev] = vec

    files_written = 0
    points_written = 0
    for sample_rel, rev_map in sorted(collected.items()):
        ordered = {rev: rev_map[rev] for rev in sorted(rev_map, key=_revision_sort_key)}
        out_path = html_dir / sample_rel
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(ordered, separators=(",", ":")) + "\n",
            encoding="utf-8",
        )
        files_written += 1
        points_written += len(ordered)

    return files_written, points_written


def generate_sidecars(
    html_dir: Path,
    *,
    repo: Path | None = None,
    results_dir: Path | None = None,
    include_commits: bool = True,
    include_samples: bool = True,
) -> SidecarReport:
    """Generate commits.json and samples/ sidecars for an asv publish tree."""
    html_dir = html_dir.resolve()
    index = _load_index(html_dir)
    report = SidecarReport()

    if include_commits:
        explicit_repo = repo is not None
        repo_path = (repo if repo is not None else Path(".")).resolve()
        if _is_git_repo(repo_path):
            commits_path, count = write_commits_sidecar(
                html_dir, repo_path, index=index
            )
            report.commits_path = commits_path
            report.commits_written = count
        elif explicit_repo:
            raise TachyonError(f"Not a git repository: {repo_path}")
        else:
            report.skipped.append(f"commits.json (not a git repository: {repo_path})")

    if include_samples:
        explicit_results = results_dir is not None
        if results_dir is not None:
            res_path = results_dir.resolve()
        else:
            sibling = html_dir.parent / "results"
            default_local = Path(".asv") / "results"
            res_path = sibling if sibling.is_dir() else default_local.resolve()

        if res_path.is_dir():
            files, points = write_samples_sidecars(html_dir, res_path, index=index)
            report.sample_files_written = files
            report.sample_points_written = points
        elif explicit_results:
            raise TachyonError(f"Results directory does not exist: {res_path}")
        else:
            report.skipped.append(f"samples/ (results directory not found: {res_path})")

    return report
