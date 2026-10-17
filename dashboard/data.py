# reads the results written by run_all.py, so the dashboard always shows the current outputs
import json
import os

import pandas as pd

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs")

with open(os.path.join(OUT, "summary.json")) as f:
    S = json.load(f)
RINGS = pd.read_csv(os.path.join(OUT, "rings.csv"))
VARIANTS = pd.read_csv(os.path.join(OUT, "rings_variants.csv"))
NORMALISATION = pd.read_csv(os.path.join(OUT, "radiometric_normalisation.csv"))
