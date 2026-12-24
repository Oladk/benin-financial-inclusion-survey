"""Relance toute l'analyse depuis un clone vierge : python scripts/run_all.py"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = ["get_data.py", "prepare.py", "analysis.py", "check_variance.py", "findex.py", "build_deliverables.py"]

for step in STEPS:
    print(f"\n=== {step} ===", flush=True)
    subprocess.run([sys.executable, "-X", "utf8", step], cwd=HERE, check=True)
print("\nTerminé.")
