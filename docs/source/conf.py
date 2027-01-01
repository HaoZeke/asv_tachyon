"""Sphinx config for asv-tachyon docs (modern ASV results UI)."""

from __future__ import annotations

try:
    from asv_tachyon._version import version as release
except Exception:  # pragma: no cover
    release = "0.3.0"

project = "asv-tachyon"
copyright = "2026, Rohit Goswami"
author = "Rohit Goswami"
version = release

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx_sitemap",
]

templates_path = ["_templates"]
exclude_patterns = [".well-known"]
html_theme = "shibuya"
html_static_path = ["_static"]
html_baseurl = "https://haozeke.github.io/asv_tachyon/"
html_logo = "../../branding/logo/asv_tachyon_logo.png"
html_favicon = "_static/favicon.svg"
html_title = "asv-tachyon"
html_theme_options = {
    "accent_color": "teal",
    "github_url": "https://github.com/HaoZeke/asv_tachyon",
    "globaltoc_expand_depth": 1,
}
html_css_files = ["custom.css"]
html_copy_source = False
sitemap_url_scheme = "{link}"
html_extra_path = ["robots.txt", "llms.txt"]


def _page_metadata(app, pagename, templatename, context, doctree):
    """Use a page summary or a named manual entry for reference pages."""
    from docutils import nodes

    meta = dict(context.get("meta") or {})
    if not meta.get("image") and not meta.get("cover"):
        meta["cover"] = html_baseurl + "_static/preview.png"
    if not meta.get("description"):
        summary = "Open Airspeed Velocity results, compare revisions and trace a benchmark change to its environment with asv-tachyon."
        if pagename != "index" and doctree is not None:
            for node in doctree.findall(nodes.paragraph):
                text = " ".join(node.astext().split())
                if len(text) >= 45:
                    summary = text if len(text) <= 170 else text[:167].rsplit(" ", 1)[0] + "..."
                    break
        meta["description"] = summary
    context["meta"] = meta


def _publish_well_known(app, exception):
    """Copy .well-known discovery assets and .nojekyll into the HTML output."""
    if exception is not None or app.builder.name not in ("html", "dirhtml"):
        return
    import shutil
    from pathlib import Path as _Path

    src_dir = _Path(app.confdir) / ".well-known"
    out_dir = _Path(app.outdir)
    if src_dir.is_dir():
        shutil.copytree(src_dir, out_dir / ".well-known", dirs_exist_ok=True)
    (out_dir / ".nojekyll").touch()


def setup(app):
    app.connect("html-page-context", _page_metadata, priority=450)
    app.connect("build-finished", _publish_well_known)
