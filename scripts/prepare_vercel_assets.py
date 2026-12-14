"""Copy Flask's static assets into Vercel's public directory."""
from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "static"
DESTINATION = ROOT / "public" / "static"


def main() -> None:
    if DESTINATION.exists():
        shutil.rmtree(DESTINATION)
    shutil.copytree(SOURCE, DESTINATION)
    print(f"Copied static assets from {SOURCE.name}/ to public/static/")


if __name__ == "__main__":
    main()
