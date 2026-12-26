"""Wildpost's models: builds everything and writes games/wildpost/models/wild.glb (docs/WILDPOST.md, "The look").

    python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0   # once, about 400 MB
    npm run wildpost:models                                                        # under a minute
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402  (brings bpy)
from animals import animals  # noqa: E402
from land import land  # noqa: E402

OUT = os.path.join(kit.ROOT, 'games', 'wildpost', 'models')
land()
animals()
os.makedirs(OUT, exist_ok=True)
kit.write(os.path.join(OUT, 'wild.glb'))
