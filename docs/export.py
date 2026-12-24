# /// script
# requires-python = ">=3.11"
# dependencies = ["pypandoc-binary==1.17"]
# ///
"""Export the Org chapters to Sphinx with a pinned Pandoc."""

import argparse
import difflib
import re
import subprocess
import sys
from pathlib import Path

import pypandoc

DOCS = Path(__file__).resolve().parent
SOURCE = DOCS / "orgmode"
OUTPUT = DOCS / "source"
PAGES = {
    "index.org",
    "usage.org",
    "views.org",
    "data-contract.org",
    "contributing/index.org",
    "reference/cli.org",
    "howto/asv_plugin.org",
    "explanation/sampling_vs_tracing.org",
}


def render(org: Path) -> str:
    output = subprocess.run(
        [
            pypandoc.get_pandoc_path(),
            "--from=org",
            "--to=rst",
            "--standalone",
            "--wrap=auto",
            "--columns=78",
            org,
        ],
        check=True,
        encoding="utf-8",
        stdout=subprocess.PIPE,
    )
    # A raw image directive must end before the next paragraph or heading.
    text = re.sub(
        r"(?m)^(   :(?:alt|class|width): [^\n]+)\n(?=\S)", r"\1\n\n", output.stdout
    )
    # The Org reader also expands punctuation outside literal blocks.
    literal = {0x2014: "---", 0x2026: "..."}
    return text.translate(literal).strip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Report stale exports without writing",
    )
    args = parser.parse_args()
    changed = False
    sources = sorted(SOURCE.rglob("*.org"))
    missing = PAGES - {p.relative_to(SOURCE).as_posix() for p in sources}
    if missing:
        parser.error("Missing sources: " + ", ".join(sorted(missing)))
    for org in sources:
        target = OUTPUT / org.relative_to(SOURCE).with_suffix(".rst")
        rendered = render(org)
        current = target.read_text(encoding="utf-8") if target.exists() else ""
        if current == rendered:
            continue
        changed = True
        if args.check:
            sys.stderr.writelines(
                difflib.unified_diff(
                    current.splitlines(keepends=True),
                    rendered.splitlines(keepends=True),
                    fromfile=str(target.relative_to(DOCS)),
                    tofile=str(org.relative_to(DOCS)),
                )
            )
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(rendered, encoding="utf-8", newline="\n")
            print(f"{org.name} -> {target.relative_to(DOCS.parent)}")
    if args.check and changed:
        print("Regenerate with uv run --script docs/export.py", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
