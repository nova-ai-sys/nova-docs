"""Bundle the Markdown documentation into a single JSON file for the UI.

The documentation lives in ``content/`` as Markdown with YAML frontmatter, one
file per page. Everything that renders it — the public landing site, and the
agent UI running on someone's own machine — is a static build with no backend
that could read this repository, so the pages are published as a single JSON
bundle those builds fetch.

Keeping the Markdown as the only source means the docs cannot drift from what
the site shows; the bundle is generated, never edited.

Usage:
    python scripts/build_docs_bundle.py [--output PATH] [--check]

``--check`` validates the frontmatter and reports problems without writing —
use it in CI so a malformed page fails the build rather than the site.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = ROOT / "content"
DEFAULT_OUTPUT = ROOT / "dist" / "docs-bundle.json"

#: Frontmatter keys every page must declare. ``order`` positions the page
#: within its category; ``icon`` names a lucide-react icon the UI maps.
REQUIRED_KEYS = ("title", "slug", "category", "order", "icon", "summary")

#: Category display order on the sidebar. The numeric directory prefix decides
#: it, so adding a category is a directory rename rather than a code change.
_DIR_PREFIX = re.compile(r"^(\d+)-")

_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


class DocError(Exception):
    """A page that cannot go into the bundle."""


def _parse_frontmatter(text: str, path: Path) -> Tuple[Dict[str, Any], str]:
    """Split a page into its frontmatter mapping and its Markdown body.

    Deliberately a flat ``key: value`` parser rather than a YAML dependency:
    the frontmatter is six scalar fields, and a real YAML parser would invite
    nested structures the bundle format has no place for.
    """
    match = _FRONTMATTER.match(text)
    if not match:
        raise DocError(f"{path}: missing frontmatter block")

    meta: Dict[str, Any] = {}
    for line_no, line in enumerate(match.group(1).splitlines(), start=2):
        if not line.strip():
            continue
        if ":" not in line:
            raise DocError(f"{path}:{line_no}: frontmatter line is not `key: value`")
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()

    missing = [k for k in REQUIRED_KEYS if k not in meta]
    if missing:
        raise DocError(f"{path}: frontmatter missing {', '.join(missing)}")

    try:
        meta["order"] = int(meta["order"])
    except ValueError:
        raise DocError(f"{path}: `order` must be an integer, got {meta['order']!r}")

    return meta, text[match.end():].strip()


def _category_rank(path: Path) -> int:
    """Sort key for a category, taken from its directory's numeric prefix."""
    match = _DIR_PREFIX.match(path.parent.name)
    if not match:
        raise DocError(
            f"{path}: parent directory {path.parent.name!r} needs a numeric "
            "prefix (e.g. 01-getting-started) to fix the category order"
        )
    return int(match.group(1))


def collect_pages(content_dir: Path = CONTENT_DIR) -> List[Dict[str, Any]]:
    """Read every page, validate it, and return them in reading order."""
    if not content_dir.is_dir():
        raise DocError(f"{content_dir} does not exist")

    pages: List[Dict[str, Any]] = []
    seen_slugs: Dict[str, Path] = {}

    for path in sorted(content_dir.rglob("*.md")):
        meta, body = _parse_frontmatter(path.read_text(encoding="utf-8"), path)

        slug = meta["slug"]
        if slug in seen_slugs:
            raise DocError(
                f"{path}: slug {slug!r} already used by {seen_slugs[slug]} — "
                "slugs are the page URLs and must be unique"
            )
        seen_slugs[slug] = path

        if slug != path.stem:
            raise DocError(
                f"{path}: slug {slug!r} does not match the filename — keeping "
                "them equal is what makes a page findable from its URL"
            )

        pages.append(
            {
                "slug": slug,
                "title": meta["title"],
                "category": meta["category"],
                "categoryRank": _category_rank(path),
                "order": meta["order"],
                "icon": meta["icon"],
                "summary": meta["summary"],
                "content": body,
            }
        )

    pages.sort(key=lambda p: (p["categoryRank"], p["order"], p["slug"]))
    return pages


def build_bundle(pages: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Wrap the pages with the metadata the UI caches against.

    ``hash`` lets a client decide whether a cached bundle is still current
    without diffing every page.
    """
    payload = json.dumps(pages, sort_keys=True, ensure_ascii=False)
    return {
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "hash": hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16],
        "categories": list(dict.fromkeys(p["category"] for p in pages)),
        "pages": pages,
    }


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Where to write the bundle (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate the pages without writing the bundle",
    )
    return parser.parse_args()


def main() -> int:
    """Entry point for the docs bundler."""
    args = _parse_args()

    try:
        pages = collect_pages()
    except DocError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if not pages:
        print(f"error: no pages found under {CONTENT_DIR}", file=sys.stderr)
        return 1

    bundle = build_bundle(pages)

    if args.check:
        print(f"OK — {len(pages)} page(s) in {len(bundle['categories'])} categories")
        for page in pages:
            print(f"  {page['category']:<16} {page['slug']}")
        return 0

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    size_kb = args.output.stat().st_size / 1024
    print(f"Wrote {args.output} — {len(pages)} page(s), {size_kb:.0f} kB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
