"""Make the extension modules importable the way Inkscape runs them.

Inkscape starts render.py from inside inkscape_raytracing/, so the modules
import each other as top-level modules (raytracing, desc_parser, utils).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "inkscape_raytracing"))
sys.path.insert(0, os.path.join(HERE, ".."))
