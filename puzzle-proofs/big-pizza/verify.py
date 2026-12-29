#!/usr/bin/env python3
"""Big Pizza. Exact certificate check independent of the solver and its grid.
Python 3.9+ standard library. Coordinates are integers in fifths of a unit.
"""
from collections import Counter
from itertools import combinations
from math import gcd
from pathlib import Path
from hashlib import sha256
import json
import sys

ROOT = Path(__file__).resolve().parent
SOURCE_HASH = "a6b7c13102ee2c04d1ddd391179266edb151d838b93ca278ca2911d2f1a15d14"
BOARD = tuple((5*x, 5*y) for x, y in (
    (0, 6), (2, 2), (6, 0), (12, 0), (16, 2), (18, 6),
    (18, 11), (16, 15), (12, 17), (6, 17), (2, 15), (0, 11)))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sub(p, q):
    return p[0]-q[0], p[1]-q[1]


def dot(p, q):
    return p[0]*q[0]+p[1]*q[1]


def cross(p, q):
    return p[0]*q[1]-p[1]*q[0]


def turn(p, q, r):
    return cross(sub(q, p), sub(r, p))


def edges(poly):
    return zip(poly, poly[1:]+poly[:1])


def checked(ts):
    require(isinstance(ts, list) and len(ts) == 3, "Need three triangles")
    for t in ts:
        require(len(t) == 3 and all(len(p) == 2 and all(type(z) is int for z in p)
                                    for p in t), "Coordinates must be integer pairs")
        o, a, b = t
        u, v = sub(a, o), sub(b, o)
        require((dot(u, u), dot(v, v), dot(u, v)) == (25, 100, 0), "Wrong triangle")
    return tuple(tuple(tuple(p) for p in t) for t in ts)


def apply(M, t):
    a, b, c, d, e, f, den = M
    result = []
    for x, y in t:
        u, v = a*x+b*y+e, c*x+d*y+f
        if u % den or v % den:
            return None
        result.append((u//den, v//den))
    return tuple(result)


def motions(src, dst):
    """A single isometry must move all three triangles, including their seams."""
    o, a, b = src[0]
    u, v = sub(a, o), sub(b, o)
    for q, g, h in dst:
        x, y = sub(g, q), sub(h, q)
        # The short and long legs give an orthogonal basis.
        A, B, C, D = (4*x[i]*u[j]+y[i]*v[j] for i in range(2) for j in range(2))
        E, F = 100*q[0]-A*o[0]-B*o[1], 100*q[1]-C*o[0]-D*o[1]
        raw = (A, B, C, D, E, F, 100)
        r = gcd(*raw)
        M = tuple(t//r for t in raw)
        if Counter(apply(M, t) for t in src) == Counter(dst):
            a, b, c, d, _, _, den = M
            require(a*a+c*c == b*b+d*d == den*den and a*b+c*d == 0,
                    "Transform must be orthogonal")
            yield M


def separate(t, u):
    """A supporting edge that puts the other triangle in the opposite half-plane."""
    for x, y in ((t, u), (u, t)):
        sign = turn(*x)
        for p, q in edges(x):
            if all(sign*turn(p, q, v) <= 0 for v in y):
                return True
    return False


def verify(file):
    data = json.loads(Path(file).read_text(encoding="utf-8"))
    raw = (ROOT / "pieces.json").read_bytes()
    require(sha256(raw).hexdigest() == SOURCE_HASH, "Different source templates")
    pieces = list(map(checked, json.loads(raw)))
    require(len(pieces) == len(data) == 86, "Need 86 pieces")
    require(all(type(r["id"]) is int for r in data) and
            sorted(r["id"] for r in data) == list(range(1, 87)), "Missing or repeated ID")
    twins = [(i+1, j+1) for i, j in combinations(range(86), 2)
             if next(motions(pieces[i], pieces[j]), None) is not None]
    require(twins == [(68, 75)], "Unexpected congruence in the item list")
    require(all(turn(p, q, v) >= 0 for p, q in edges(BOARD) for v in BOARD),
            "Board must be convex and positively oriented")
    double_area = sum(cross(p, q) for p, q in edges(BOARD))
    require(double_area == 12900, "Board area mismatch")
    parts = []
    for row in sorted(data, key=lambda r: r["id"]):
        k = row["id"]
        ts = checked(row["triangles"])
        require(next(motions(pieces[k-1], ts), None) is not None, f"Wrong piece {k}")
        for t in ts:
            require(all(turn(p, q, v) >= 0 for p, q in edges(BOARD) for v in t),
                    f"Outside board at piece {k}")
            parts.append((k, t))
    pairs = 0
    for (i, t), (j, u) in combinations(parts, 2):
        require(separate(t, u), f"Positive area overlap at pieces {i} and {j}")
        pairs += 1
    require(sum(abs(turn(*t)) for _, t in parts) == double_area, "Area mismatch")
    print("86 IDs used once. All 86 whole-piece rigid motions checked.")
    print("Congruent inventory entries 68 and 75 counted separately.")
    print(f"258 triangles inside. {pairs} triangle pairs checked. Interior overlaps 0.")
    print("Board area 258. Covered area 258. Uncovered area 0.")
    print("COMPLETE")
    return data


if __name__ == "__main__":
    verify(sys.argv[1] if len(sys.argv) > 1 else ROOT / "solution.json")

