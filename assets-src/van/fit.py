"""The fitted furniture of the van kit (docs/VAN-KIT.md, part A).   assets-src/van/build.sh fit.py [name...]
Builds the models and writes their cut lists to vans/cuts.json, both from the same panels (fit_kit.py)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit_kit import *; import fit_units
try: import fit_beds, fit_rest
except ModuleNotFoundError as e: print('later:', e)
run(); finish()
