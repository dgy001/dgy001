"""Verify the finite input to no-flips.md and compare with the tiling.

Python 3.10+, standard library. The parity theorem itself is proved on paper.
"""
from collections import Counter
from itertools import permutations
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parent
BOARD = [(0,6),(2,2),(6,0),(12,0),(16,2),(18,6),
         (18,11),(16,15),(12,17),(6,17),(2,15),(0,11)]


def require(ok, why):
    if not ok:
        raise ValueError(why)


def classify(triangle):
    # The coordinates use fifths of a short leg. Infer O, S and L by length,
    # without relying on the order in which the vertices were stored.
    for (x,y),(u,v),(r,s) in permutations(triangle):
        a,b,c,d = u-x,v-y,r-x,s-y
        if (a*a+b*b,c*c+d*d,a*c+b*d) == (25,100,0):
            # An exact key for the line modulo quarter-turns.
            direction = min((a,b),(-b,a),(-a,-b),(b,-a))
            return direction, (a*d-b*c)//50
    raise ValueError("Expected a right triangle with legs 5 and 10")


def signs(name):
    with (ROOT / name).open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    require([int(row["id"]) for row in rows] == list(range(1,87)), name)
    result = []
    for row in rows:
        a,b,c,d = (int(row[k]) for k in "abcd")
        den = int(row.get("denominator",1))
        require(den > 0 and (a*a+c*c,b*b+d*d,a*b+c*d) == (den**2,den**2,0), name)
        result.append((a*d-b*c)//(den**2))
    return result


def tally(pieces, factors):
    require(len(pieces) == len(factors) == 86, "Inventory size")
    counts = Counter()
    for piece, factor in zip(pieces,factors):
        require(len(piece) == 3 and factor in (-1,1), "Malformed piece or sign")
        counts.update(factor*classify(triangle)[1] for triangle in piece)
    return counts[1], counts[-1]


def main():
    require(all(x+u == 18 and y+v == 17 for (x,y),(u,v)
                in zip(BOARD[:6],BOARD[6:])), "Board symmetry")
    pieces = json.loads((ROOT / "reference.json").read_text())
    other = signs("second-inventory.csv")
    poses = signs("poses.csv")
    first_count = tally(pieces,[1]*86)
    second_count = tally(pieces,other)
    require(first_count == second_count == (119,139), "Drawing counts")
    print("Original drawing (+, -):", first_count)
    print("Second drawing (+, -):  ", second_count)
    print("Opposite faces in second drawing:", [n for n,x in enumerate(other,1) if x < 0])
    require(other.count(-1) == 14, "Drawing difference")

    # The placement is a consistency check. Impossibility does not depend on it.
    data = json.loads((ROOT / "solution.json").read_text())
    require([p["id"] for p in data] == list(range(1,87)), "Solution IDs")
    layout = [p["triangles"] for p in data]
    placed = tally(layout,[1]*86)
    require(placed == tally(pieces,poses) == (126,132), "Placement counts")
    groups = Counter(classify(t) for piece in layout for t in piece)
    require(all(n % 2 == 0 for n in groups.values()), "Odd directional count")
    flips = poses.count(-1), sum(a != b for a,b in zip(poses,other))
    require(flips == (45,47), "Turnover counts")
    print("Tiling (+, -):", placed, "Turnovers relative to each drawing:", flips)
    print("PARITY INPUTS VERIFIED")


if __name__ == "__main__":
    main()
