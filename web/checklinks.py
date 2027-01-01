#!/usr/bin/env python3
"""Fail if any internal link in the built site points at nothing.

MkDocs' own strict mode only sees links between the pages it renders.  It
cannot see the hand-written landing page, links from the docs back out to it,
or the absolute /docs/... paths MkDocs puts in 404.html -- and those are
exactly the seams where the two halves of this site are joined.

Usage: checklinks.py _site
"""
from __future__ import annotations

import html
import os
import sys
from urllib.parse import unquote, urldefrag

SITE = "https://libretouch.net/"
SKIP_SCHEMES = ("http://", "https://", "mailto:", "data:", "javascript:", "//")


def resolve(root: str, page: str, href: str) -> str | None:
    """Return the filesystem path a href should reach, or None if external."""
    # The documentation and the manual link to each other by full address, so
    # that the links work on GitHub too.
    if href.startswith(SITE):
        href = "/" + href[len(SITE):]
    if href.startswith(SKIP_SCHEMES):
        return None
    target, _ = urldefrag(href)
    if not target:
        return page  # same-page fragment
    target = unquote(target)
    if target.startswith("/"):
        dest = os.path.join(root, target.lstrip("/"))
    else:
        dest = os.path.join(os.path.dirname(page), target)
    dest = os.path.normpath(dest)
    if os.path.isdir(dest):
        dest = os.path.join(dest, "index.html")
    return dest


def main() -> int:
    if len(sys.argv) != 2:
        sys.stderr.write(__doc__)
        return 2
    root = os.path.abspath(sys.argv[1])

    import re

    pattern = re.compile(r'(?:href|src)="([^"]+)"')
    anchor = re.compile(r'(?:id|name)="([^"]+)"')
    broken: list[str] = []
    checked = 0
    fragments = 0
    pages = 0
    anchors: dict[str, set[str]] = {}

    def ids_of(path: str) -> set[str]:
        """Every id/name a rendered page offers as a fragment target."""
        if path not in anchors:
            try:
                with open(path, encoding="utf-8") as handle:
                    anchors[path] = set(anchor.findall(handle.read()))
            except OSError:
                anchors[path] = set()
        return anchors[path]

    for dirpath, _, filenames in os.walk(root):
        for name in filenames:
            if not name.endswith(".html"):
                continue
            page = os.path.join(dirpath, name)
            pages += 1
            with open(page, encoding="utf-8") as handle:
                text = handle.read()
            for match in pattern.finditer(text):
                href = html.unescape(match.group(1))
                dest = resolve(root, page, href)
                if dest is None:
                    continue
                checked += 1
                if not os.path.exists(dest):
                    broken.append(
                        "%s -> %s  (no such file)"
                        % (os.path.relpath(page, root), href)
                    )
                    continue
                # A heading anchor that does not exist is just as broken as a
                # missing page, and MkDocs does not slugify exactly as GitHub
                # does -- so check the fragment against the rendered HTML.
                _, frag = urldefrag(href)
                if frag and dest.endswith(".html"):
                    fragments += 1
                    if frag not in ids_of(dest):
                        broken.append(
                            "%s -> %s  (no such anchor)"
                            % (os.path.relpath(page, root), href)
                        )

    print("pages: %d, internal references: %d (%d with anchors), broken: %d"
          % (pages, checked, fragments, len(broken)))
    for item in broken:
        print("  BROKEN  %s" % item)
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
