"""Reproduce the two results and a positive control with Python 3.10+."""
import csv
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PIZZA = ROOT / "big-pizza"
BP = ROOT / "bp2a"

def run(where, script, *args):
    result = subprocess.run([sys.executable, "-B", script, *args], cwd=where,
                            check=True, stdout=subprocess.PIPE, text=True)
    print(result.stdout, end="", flush=True)
    return result.stdout.rstrip().splitlines()[-1]

def main():
    data = json.loads((PIZZA / "solution.json").read_text())
    with (PIZZA / "triangles.csv").open(newline="", encoding="utf-8") as f:
        rows = csv.reader(f)
        next(rows)
        supplied = [list(map(int, row)) for row in rows]
    encoded = [[piece["id"], i, *sum(tri, [])] for piece in data
               for i, tri in enumerate(piece["triangles"], 1)]
    if supplied != encoded:
        raise ValueError("triangles.csv and solution.json disagree")
    print("Big Pizza. CSV and JSON agree on all triangle coordinates.", flush=True)
    if run(PIZZA, "verify.py", "solution.json") != "COMPLETE":
        raise ValueError("Triangle verification failed")
    if run(PIZZA, "crosscheck.py") != "EXACT TILING":
        raise ValueError("Section verification failed")
    if run(PIZZA, "no_flips.py") != "PARITY INPUTS VERIFIED":
        raise ValueError("Parity input verification failed")
    print("BP2a. Two 4 x 8 checks and a 4 x 7 positive control.", flush=True)
    if json.loads(run(BP, "short.py")) != [1,216,786,5028,17616,44310,56362,26312,0]:
        raise ValueError("Unexpected row counts")
    for height, count in [(8, 0), (7, 24)]:
        if run(BP, "direct.py", "4", str(height)) != f"Tilings: {count}":
            raise ValueError("Unexpected tiling count")
    print("All certificate checks passed.")

if __name__ == "__main__":
    main()
