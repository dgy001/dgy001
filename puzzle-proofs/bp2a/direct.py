"""Second proof, placing the 16 individual shapes.  Pure Python 3.10+."""
from collections import defaultdict
import sys

# Coordinates i=x+8y in the cutting layout, from the top left.
# One line of data per shape: (full cell U, X cell, X key, Y cell, Y key).
# Key 2e+s with directions E,S,W,N=0,1,2,3. See the note for details.
DRAFT = [
    ( 4,12,3, 5,5), ( 6, 5,5, 7,6), (15, 7,6,23,6), ( 9,17,2, 8,7), # A-D
    (10,18,2,17,2), (11,19,2,12,3), (14,22,3,13,7), (16, 8,7,24,6), # E-H
    (21,13,7,20,7), (28,20,7,19,2), (25,26,1,18,2), (29,30,1,22,3), # I-L
    (31,23,6,30,1), (27,35,3,26,1), (32,24,6,33,5), (34,33,5,35,3)  # M-P
]

def variants(p):
    u,v,a,w,b = p
    for r in range(4):
        for f in (0,1):
            def transform(i):
                x,y = i%8-u%8, i//8-u//8
                if f:
                    y = -y
                for _ in range(r):
                    x,y = -y,x
                return x,y
            def key(i):
                d,h = divmod(i,2)
                return 2*((r+(-d if f else d))%4) + (h^f)
            yield transform(v),key(a),transform(w),key(b)

def placements(W,H,holes=0):
    for i,p in enumerate(DRAFT):
        for (dx,dy),a,(ex,ey),b in variants(p):
            for y in range(H):
                for x in range(W):
                    if not (0 <= x+dx < W and 0 <= y+dy < H
                            and 0 <= x+ex < W and 0 <= y+ey < H):
                        continue
                    u = x+W*y
                    v,w = u+dx+W*dy, u+ex+W*ey
                    if not (holes & ((1<<u)|(1<<v)|(1<<w))):
                        yield i,u,v,a,w,b

def cover(W=4,H=8,holes=0):
    P = list(placements(W,H,holes))
    N = W*H
    # Each placement has a bit. Index these bits by the features they use.
    full,X,Y,part = [0]*N,[0]*N,[0]*N,[0]*16
    x,y = defaultdict(int),defaultdict(int)
    for j,(i,u,v,a,w,b) in enumerate(P):
        t = 1<<j
        part[i] |= t
        full[u] |= t
        X[v] |= t
        Y[w] |= t
        x[v,a] |= t
        y[w,b] |= t

    compatible,consume = [],[]
    for i,u,v,a,w,b in P:
        # At v only the matching Y may still be placed. At w only the
        # matching X may still be placed. U is a complete square.
        bad = (part[i] | full[u] | X[u] | Y[u]
               | full[v] | X[v] | (Y[v] ^ y[v,a])
               | full[w] | Y[w] | (X[w] ^ x[w,b]))
        compatible.append(~bad)
        consume.append(((1<<u)|(1<<v), (1<<u)|(1<<w)))

    # Two demands per board cell. U satisfies both.
    choices = [full[i]|X[i] for i in range(N)] + [full[i]|Y[i] for i in range(N)]
    nodes = [0]*17
    def search(A,B,T,k):
        nodes[k] += 1
        if not A:                         # |A|=|B| throughout
            return 1
        r = (A^B) or A                     # prefer the partially filled cells
        best = len(P)+1
        while r:
            p = r & -r
            r -= p
            i = p.bit_length()-1 + (0 if A&p else N)
            q = T & choices[i]
            n = q.bit_count()
            if n < best:
                if not n:
                    return 0
                candidates,best = q,n
        total = 0
        while candidates:
            p = candidates & -candidates
            candidates -= p
            j = p.bit_length()-1
            a,b = consume[j]
            total += search(A^a,B^b,T & compatible[j],k+1)
        return total
    empty = ((1<<N)-1) ^ holes
    total = search(empty,empty,(1<<len(P))-1,0)
    print('Placements:',len(P))
    print('Nodes by depth:',nodes)
    print('Tilings:',total)
    return total

if __name__ == '__main__':
    cover(*map(int,sys.argv[1:]))
