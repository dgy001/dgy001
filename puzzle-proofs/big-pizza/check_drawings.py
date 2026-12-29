"""Optional read-only check of the two original drawings and the target."""
import csv
import json
import sys
from collections import Counter
from csv import DictReader
from hashlib import sha256
from itertools import product
from math import isqrt
from pathlib import Path
from struct import unpack_from

ROOT = Path(__file__).resolve().parent
HASHES = {
    "3hemido2.gif": "a0765832e611e58ff78cceb10c2f4a4311d8f7ab103a7aae6f5d151f4bfc5e18",
    "pizza3.gif": "f971594ee7345b2d6e886989ae87888705c769b9035497d4a4ebffa624721477",
    "3domsparity.gif": "d66d1005c229ab78bf2613dbc824836257760315468b6b01c598f1b4016fdf09"
}


def gif(name):
    b = (IMAGES / name).read_bytes()
    if sha256(b).hexdigest() != HASHES[name]:
        raise ValueError("Different reference image " + name)
    w, h, flags = unpack_from("<HHB", b, 6)
    p = 13
    def palette(mask):
        nonlocal p
        size = 2 << (mask & 7)
        pal = [tuple(b[p+3*i:p+3*i+3]) for i in range(size)]
        p += 3*size
        return pal
    def blocks():
        nonlocal p
        data = bytearray()
        while b[p]:
            k = b[p]
            data += b[p+1:p+k+1]
            p += k+1
        p += 1
        return data
    pal = palette(flags) if flags & 128 else []
    while b[p] == 33:
        p += 2
        blocks()
    left, top, ww, hh, flag = unpack_from("<HHHHB", b, p+1)
    if b[p] != 44 or flag & 64 or (left, top, ww, hh) != (0, 0, w, h):
        raise ValueError("Unexpected source frame")
    p += 10
    if flag & 128:
        pal = palette(flag)
    base = b[p]
    p += 1
    data = blocks()
    reset = 1 << base
    out = bytearray()
    bit = 0
    width = base+1
    while True:
        offset = bit//8
        code = (int.from_bytes(data[offset:offset+3], "little") >> (bit%8)) & ((1 << width)-1)
        bit += width
        if code == reset:
            table = [bytes([i]) for i in range(reset)] + [b"", b""]
            width = base+1
            prev = b""
        elif code == reset+1:
            break
        else:
            x = table[code] if code < len(table) else prev+prev[:1]
            out += x
            if prev and len(table) < 4096:
                table.append(prev+x[:1])
                if len(table) == 1 << width and width < 12:
                    width += 1
            prev = x
    if len(out) != w*h:
        raise ValueError("Pixel count mismatch")
    return w, h, [pal[x] for x in out]


def components(points):
    points = set(points)
    groups = []
    while points:
        group = [points.pop()]
        for x, y in group:
            for q in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if q in points:
                    points.remove(q)
                    group.append(q)
        groups.append(group)
    return sorted(groups, key=lambda g: min((y, x) for x, y in g))


def read_inventory():
    w, h, pix = gif("3hemido2.gif")
    groups = components((i%w, i//w) for i, v in enumerate(pix) if v != (255,255,255))
    for g in groups:
        x0, y0 = map(min, zip(*g))
        x1, y1 = map(max, zip(*g))
        points = {(x-x0, y-y0) for x, y in g}
        fill = {(x-x0, y-y0) for x, y in g if
                min(pix[w*y+x]) == 0 and max(pix[w*y+x]) == 255}
        yield (x0,y0,x1-x0+1,y1-y0+1), points, components(fill)



TARGET = ((0,6), (2,2), (6,0), (12,0), (16,2), (18,6),
          (18,11), (16,15), (12,17), (6,17), (2,15), (0,11))


def require(value, message):
    if not value:
        raise ValueError(message)


def bounds(box):
    # 22 pixels per unit. Half of the rounding discrepancy goes at each end.
    # The last two results are shifts in tenths of a pixel.
    _, _, w, h = box
    width, height = ((5*(v-1)+11)//22 for v in (w, h))
    dx, dy = 5*(w-1)-22*width, 5*(h-1)-22*height
    require(abs(dx) <= 5 and abs(dy) <= 5, "Unexpected size")
    return width, height, dx, dy


def candidates(box, group, tol=25):
    """tol/50 is the outward tolerance for each supporting line, in pixels."""
    width, height, dx, dy = bounds(box)
    pts = [(10*x-dx, 10*y-dy) for x, y in group]
    for a, b in product(range(-5, 6), repeat=2):
        if a*a+b*b != 25:
            continue
        for d, e in [(-b,a), (b,-a)]:
            # For a chosen orientation, only the three support values matter.
            amin = min(x*a+y*b for x, y in pts)
            bmin = min(x*d+y*e for x, y in pts)
            cmax = max(x*(2*a+d)+y*(2*b+e) for x, y in pts)
            for i in range(max(0,-a,-2*d), width+1-max(0,a,2*d)):
                for j in range(max(0,-b,-2*e), height+1-max(0,b,2*e)):
                    u = 44*(i*a+j*b)
                    v = 44*(i*d+j*e)
                    if u > amin+tol or v > bmin+tol:
                        continue
                    if cmax-2*u-v > 2200+isqrt(5*tol*tol):
                        continue
                    yield [[i,j], [i+a,j+b], [i+2*d,j+2*e]]


def reverse_test(box, group, triangle):
    """Check pixels more than 1.2 pixels inside each fitted triangle."""
    _, _, w, h = box
    _, _, dx, dy = bounds(box)
    (i,j), (g,k), (r,s) = triangle
    a,b = g-i,k-j
    d,e = (r-i)//2,(s-j)//2
    filled = set(group)
    checked = 0
    for x in range(w):
        for y in range(h):
            z,t = 10*x-dx-44*i,10*y-dy-44*j
            u,v = a*z+b*t,d*z+e*t
            if u > 60 and v > 60 and 2200-2*u-v > isqrt(5*60*60):
                require((x,y) in filled, "Interior colour mismatch")
                checked += 1
    return checked


def reconstruct():
    result = []
    pixels = core = 0
    with (ROOT / "first-boxes.csv").open(encoding="utf-8") as f:
        idx = list(DictReader(f))
    require(len(idx) == 86, "Wrong number of image boxes")
    for number, (box, _, faces) in enumerate(read_inventory(), 1):
        row = idx[number-1]
        expected = tuple(int(row[n]) for n in ("left", "top", "width", "height"))
        require(number == int(row["id"]) and box == expected, "Wrong item box")
        require(len(faces) == 3, f"Need three faces for piece {number}")
        ts = []
        for face in faces:
            possible = list(candidates(box, face))
            require(len(possible) == 1, f"Ambiguous triangle in piece {number}")
            t = possible[0]
            # Also confirm the chosen offsets at the tighter 0.1 pixel tolerance.
            require(list(candidates(box, face, 5)) == [t], "Loose pixel fit")
            pixels += len(face)
            core += reverse_test(box, face, t)
            ts.append(t)
        result.append(ts)
    require(len(result) == 86, "Wrong number of connected components")
    print(f"86 source components. 258 unique triangle fits. {pixels} coloured pixels.")
    print(f"Reverse check passed at all {core} deep-interior pixels.")
    return result


def border(name):
    w, h, pix = gif(name)
    # 18 pixels per unit in the illustration of the intended outline.
    poly = [(21+18*x,20+18*y) for x,y in TARGET]
    count = 0
    for (a,b),(x,y) in zip(poly[-1:]+poly[:-1], poly):
        n = max(abs(x-a),abs(y-b))
        for i in range(n):
            u,v = a*n+i*(x-a),b*n+i*(y-b)
            # Where an ordinate is half-integral either adjacent pixel may be black.
            require(any(pix[j*w+k] == (0,0,0)
                        for j in range(v//n, -(-v//n)+1)
                        for k in range(u//n, -(-u//n)+1)), f"Outline mismatch in {name}")
            count += 1
    print(f"{name} 12 vertices and {count} outline samples checked.")


def need(x, msg):
    if not x:
        raise ValueError(msg)


def transforms():
    for i,(a,b) in enumerate(((1,0),(0,1),(-1,0),(0,-1))):
        for s in (1,-1):
            yield (a,-s*b,b,s*a)


def compare():
    W,H,pixels=gif("3domsparity.gif")
    blobs=components((k%W,k//W) for k,p in enumerate(pixels) if p != (255,255,255))
    sample=[p for p in blobs if 1400<=len(p)<=1650]
    need(len(sample)==86, "Unexpected number of free-standing pieces")
    bank={}
    for i,(_,pts,_) in enumerate(read_inventory(),1):
        for a,b,c,d in transforms():
            shape=[(a*x+b*y,c*x+d*y) for x,y in pts]
            x0,y0=map(min,zip(*shape))
            x1,y1=map(max,zip(*shape))
            t={(x-x0,y-y0) for x,y in shape}
            r=(x1-x0,y1-y0,len(t))
            bank.setdefault(r,[]).append((i,t,a,b,c,d,x0,y0))
    need(len({v[0] for group in bank.values() for v in group})==86,"Bad source count")
    table={}
    for pts in sample:
        u,v=map(min,zip(*pts))
        w,h=map(max,zip(*pts))
        mask={(x-u,y-v) for x,y in pts}
        options=[]
        # The second drawing omits at most three tip pixels per component.
        # Connectedness guarantees that no coordinate extent loses more
        # integer levels than the number of omitted pixels.
        for (dx,dy,n),group in bank.items():
            gap=n-len(mask)
            if not(0<=gap<=3 and w-u<=dx<=w-u+gap and h-v<=dy<=h-v+gap):
                continue
            for ox in range(dx-w+u+1):
                for oy in range(dy-h+v+1):
                    shifted={(x+ox,y+oy)for x,y in mask}
                    for i,t,a,b,c,d,x0,y0 in group:
                        if shifted<=t:
                            options.append((i,u,v,w-u+1,h-v+1,a,b,c,d,u-ox-x0,v-oy-y0,gap))
        labels={q[0] for q in options}
        need(len({r[5]*r[8]-r[6]*r[7] for r in options})==1,"ambiguous parity")
        need(len(labels)==1, f"Second picture at {(u,v)} has matches {labels}")
        best=min(options,key=lambda r:(r[-1], r[5]*r[8]-r[6]*r[7]<0, -r[5]-r[8]))
        k=best[0]
        need(k not in table, "Repeated match")
        table[k]=best
    need(sorted(table)==list(range(1,87)), "Not every label matched")
    rows=[table[i] for i in range(1,87)]
    clipped={k:r[-1] for k,r in table.items() if r[-1]}
    need(clipped=={33:3,45:1,46:1,53:2}, "Unexpected mask differences")
    print("All 86 entries matched in the second diagram. 82 exact masks.")
    print("Omitted pixels in the second diagram:", dict(sorted(clipped.items())))
    for k in (68,75):
        print(f"Entry {k} also present at second-image box {table[k][1:5]}.")
    neg=[r[0] for r in rows if r[5]*r[8]-r[6]*r[7]<0]
    print(f"Reflections relative to the first image ({len(neg)}):",neg)
    return rows



if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 check_drawings.py DIRECTORY_WITH_THREE_GIFS")
    IMAGES = Path(sys.argv[1])
    require(reconstruct() == json.loads((ROOT / "reference.json").read_text()),
            "Reference triangles differ")
    border("pizza3.gif")
    with (ROOT / "second-inventory.csv").open(newline="") as f:
        require(compare() == [tuple(map(int,row)) for row in list(csv.reader(f))[1:]],
                "Second drawing map differs")
    print("DRAWINGS VERIFIED")
