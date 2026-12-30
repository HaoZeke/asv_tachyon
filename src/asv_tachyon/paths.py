"""Graph path helpers matching asv.graph.Graph.get_file_path / asv.js."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import quote


def sanitize_filename(name: str) -> str:
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name)


def _graph_segments(
    benchmark_name: str,
    state: dict[str, str | None],
    *,
    root: str = "graphs",
) -> list[str]:
    parts: list[str] = []
    for key, value in state.items():
        if value is None:
            part = f"{key}-null"
        elif value:
            part = f"{key}-{value}"
        else:
            part = key
        parts.append(sanitize_filename(part))
    parts.sort()
    parts.insert(0, root)
    parts.append(sanitize_filename(benchmark_name))
    return parts


def graph_to_path(benchmark_name: str, state: dict[str, str | None]) -> str:
    parts = _graph_segments(benchmark_name, state, root="graphs")
    return "/".join(quote(p, safe="") for p in parts) + ".json"


def graph_to_disk_path(
    benchmark_name: str,
    state: dict[str, str | None],
    *,
    root: str = "graphs",
) -> Path:
    parts = _graph_segments(benchmark_name, state, root=root)
    parts[-1] = f"{parts[-1]}.json"
    return Path(*parts)
