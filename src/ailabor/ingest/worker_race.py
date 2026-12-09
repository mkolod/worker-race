"""The paper raw inputs other than the IPUMS extract: exposure measures, employment weights and
occupation crosswalks, every source in config/sources.yaml tagged p3 with a `urls` map.

Run: python -m ailabor.ingest.worker_race [source ...]
"""
from __future__ import annotations

import sys

from ailabor.ingest.taskcost import fetch_urls
from ailabor.utils import io


def main(names: list[str]) -> None:
    registry = {k: v for k, v in io.sources().items() if v.get("paper") == "p3" and "urls" in v}
    for name in names or registry:
        files = fetch_urls(name, registry[name])
        print(f"{name}: {len(files)} file(s) in {files[-1].parent}")


if __name__ == "__main__":
    main(sys.argv[1:])
