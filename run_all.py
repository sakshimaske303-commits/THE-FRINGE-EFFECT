# runs the whole case study: python run_all.py
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for s in ["01_prepare.py", "02_change.py", "04_policy_checks.py", "05_shape_checks.py", "03_figures.py"]:
    print(f"\n=== {s} ===", flush=True)
    if subprocess.run([sys.executable, os.path.join(HERE, "scripts", s)], cwd=HERE).returncode:
        sys.exit(f"{s} failed")
print("\nAll steps finished. Results are in outputs/ (key numbers in outputs/summary.json).")
