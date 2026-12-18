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
RING_CI = pd.read_csv(os.path.join(OUT, "ring_ci.csv"))
BBMP_EDGE = pd.read_csv(os.path.join(OUT, "bbmp_edge.csv"))
BBMP_SAME = pd.read_csv(os.path.join(OUT, "bbmp_same_distance.csv"))
with open(os.path.join(OUT, "policy_checks.json")) as f:
    P = json.load(f)
CLASS_NOISE = pd.read_csv(os.path.join(OUT, "class_noise.csv"))
PEAKS = pd.read_csv(os.path.join(OUT, "peak_by_centre_and_width.csv"))
SECTORS = pd.read_csv(os.path.join(OUT, "loss_by_sector.csv"))
