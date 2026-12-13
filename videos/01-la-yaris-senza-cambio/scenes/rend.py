"""Fotografa le pagine HTML generate dalle scene: python3 rend.py x_bsfc.html m_*.html"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from openmech.draw2d.render import render  # noqa: E402

if __name__ == "__main__":
    for f in render(sys.argv[1:]):
        print(f)
