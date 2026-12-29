#!/usr/bin/env python3
"""Second proof. Integer isometries from the image, directed edge counts and
exact vertical sections. Uses no data from the search or the first verifier.
"""
from collections import Counter
from fractions import Fraction
from itertools import chain
from math import gcd
from pathlib import Path
import csv
import json
import sys

HERE = Path(__file__).resolve().parent
OUTLINE = [(0,30), (10,10), (30,0), (60,0), (80,10), (90,30),
           (90,55), (80,75), (60,85), (30,85), (10,75), (0,55)]


def test(value, text):
    if not value:
        raise ValueError(text)


def edges(points):
    return zip(points, points[1:]+points[:1])


def area2(points):
    return sum(x*v-y*u for (x,y),(u,v) in edges(points))


def unit_edges(points):
    # Partition at all intermediate integer points, so that partial side
    # contacts are counted correctly, even when there is a T-junction.
    if area2(points) < 0:
        points = points[::-1]
    for (x,y),(u,v) in edges(points):
        dx,dy = u-x,v-y
        n = gcd(dx,dy)
        test(n > 0, "Zero edge")
        a,b = dx//n,dy//n
        for j in range(n):
            yield ((x+a*j, y+b*j), (x+a*(j+1), y+b*(j+1)))


def check_edges(triangles):
    counts = Counter(chain.from_iterable(unit_edges(t) for t in triangles))
    length = 0
    for e in unit_edges(OUTLINE):
        test(counts.pop(e, 0) == 1 and e[::-1] not in counts, f"Wrong outer edge {e}")
        length += 1
    for e, n in counts.items():
        test(n == 1 == counts[e[::-1]], f"Unpaired interior edge {e}")
    print(f"Boundary segments {length}. Matched interior segment pairs {len(counts)//2}.")


def section(poly, left, right):
    values = []
    for (x,y), (u,v) in edges(poly):
        if min(x,u) <= left and max(x,u) >= right:
            def f(t):
                return y+Fraction((t-x)*(v-y), u-x)
            values.append((f(left), f(right)))
    if not values:
        return None
    test(len(values) == 2, "Unexpected section")
    low, high = sorted(values, key=sum)
    test(all(a <= b for a,b in zip(low,high)) and sum(low) < sum(high), "Crossing edges")
    return low, high


def check_slabs(triangles):
    xs = sorted(set(x for x,y in chain(OUTLINE, *triangles)))
    test(xs[0] == 0 and xs[-1] == 90, "Outside the board")
    cells = 0
    for left, right in zip(xs, xs[1:]):
        lo, hi = section(OUTLINE, left, right)
        blocks = [s for t in triangles if (s := section(t, left, right))]
        # The ordinate on each edge is affine on this open slab. Its two
        # endpoint values determine it throughout the entire interval.
        for a,b in sorted(blocks, key=lambda q: sum(q[0])):
            test(lo == a, f"Gap or overlap in x interval {left}..{right}")
            lo = b
            cells += 1
        test(lo == hi, f"Incorrect coverage up to the board edge {right}")
    print(f"All {len(xs)-1} open vertical slabs covered exactly once. Checked {cells} intervals.")


def solve(data=None):
    ref = json.loads((HERE / "reference.json").read_text())
    if data is None:
        data = json.loads((HERE / "solution.json").read_text())
    with (HERE / "poses.csv").open(encoding="utf-8") as f:
        rows = list(csv.reader(f))[1:]
    test(len(rows) == len(data) == len(ref) == 86, "Wrong inventory count")
    test(all(type(q["id"]) is int for q in data) and sorted(q["id"] for q in data) == list(range(1,87)),
         "Repeated or missing physical item")
    data = sorted(data, key=lambda q: q["id"])
    neg = 0
    triangles = []
    for idx, row in enumerate(rows, 1):
        i,a,b,c,d,e,f,w = map(int, row)
        test(i == idx and w > 0, f"Invalid pose row {idx}")
        test(a*a+c*c == b*b+d*d == w*w and a*b+c*d == 0, f"Nonrigid transform {i}")
        neg += a*d-b*c < 0
        local = ref[i-1]
        test(len(local) == 3 and all(len(t) == 3 for t in local), f"Bad source item {i}")
        moved = []
        for t in local:
            image = []
            for x,y in t:
                test(type(x) is int and type(y) is int, "Bad reference coordinate")
                u,v = a*x+b*y+e, c*x+d*y+f
                test(u%w == v%w == 0, "Noninteger output in fifths")
                image.append((u//w, v//w))
            test(abs(area2(image)) == 50, f"Triangle area at {i}")
            moved.append(tuple(image))
        target = data[i-1]["triangles"]
        test(all(type(z) is int for t in target for p in t for z in p), "Bad coordinate")
        test(sorted(moved) == sorted(tuple(map(tuple,t)) for t in target), f"Pose mismatch at {i}")
        triangles.extend(moved)
    print(f"86 items mapped from the GIF orientation. {86-neg} direct and {neg} reflected.")
    test(sum(abs(area2(t)) for t in triangles) == area2(OUTLINE) == 12900, "Incorrect area")
    check_edges(triangles)
    check_slabs(triangles)
    print("EXACT TILING")


if __name__ == "__main__":
    solve(json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else None)

