"""Fetch three.js and only the addons this scene imports, into vendor/.

A live site should not load a third-party CDN on a customer's first visit:
it is a second DNS lookup, a second TLS handshake, an outage we do not
control and, for a UK business, a third party seeing the visitor's IP. The
page imports about fifteen files out of a 1,400 file library, so vendoring
is cheap: follow the relative imports from each entry point and stop.

    python vendor.py          -> scene3d/vendor/**  and a local importmap

Standard library only. Run it again to re-pin a new three version.
"""

from __future__ import annotations

import re
import urllib.request
from pathlib import Path

VERSION = "0.169.0"
CDN = f"https://cdn.jsdelivr.net/npm/three@{VERSION}/"
OUT = Path(__file__).parent / "vendor"

ENTRIES = [
    "build/three.module.js",
    "examples/jsm/controls/OrbitControls.js",
    "examples/jsm/postprocessing/EffectComposer.js",
    "examples/jsm/postprocessing/RenderPass.js",
    "examples/jsm/postprocessing/GTAOPass.js",
    "examples/jsm/postprocessing/UnrealBloomPass.js",
    "examples/jsm/postprocessing/OutputPass.js",
    "examples/jsm/objects/Sky.js",
]

# import ... from '...' / export ... from '...' / dynamic import('...')
IMPORT = re.compile(r"""(?:from|import)\s*\(?\s*['"]([^'"]+)['"]""")


def normalise(base: str, spec: str) -> str | None:
    """Resolve a relative specifier against the importing file's path.

    Bare specifiers ("three", "three/addons/...") stay bare: they are
    satisfied by the importmap, not by a file on disk.
    """
    if not spec.startswith("."):
        return None
    parts = base.split("/")[:-1] + spec.split("/")
    out: list[str] = []
    for p in parts:
        if p == "." or p == "":
            continue
        if p == "..":
            out.pop()
        else:
            out.append(p)
    return "/".join(out)


def fetch(path: str, seen: set[str]) -> None:
    if path in seen:
        return
    seen.add(path)
    with urllib.request.urlopen(CDN + path, timeout=60) as r:
        text = r.read().decode("utf-8")
    target = OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    for spec in IMPORT.findall(text):
        nxt = normalise(path, spec)
        if nxt:
            fetch(nxt, seen)


def main() -> None:
    seen: set[str] = set()
    for entry in ENTRIES:
        fetch(entry, seen)
    total = sum(f.stat().st_size for f in OUT.rglob("*.js"))
    print(f"three {VERSION}: {len(seen)} files, {total / 1024:.0f} KB -> {OUT}")
    print("importmap:")
    print(f'  "three": "./vendor/build/three.module.js",')
    print(f'  "three/addons/": "./vendor/examples/jsm/"')


if __name__ == "__main__":
    main()
