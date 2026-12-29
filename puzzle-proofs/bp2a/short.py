# BP2a. Each cell carries labels in E,S,W,N order.
from functools import lru_cache
cells = []
for e in range(4):
    for s in [0,1]:
        n = (e + 1 + 2*s) % 4
        for a in range(4):
            z = [0]*4
            z[e] = 1 + s + 2*(a == 3)
            if a < 3:
                z[[e^2,n,n^2][a]] = -(5 + 2*a + s)
            cells.append(z)
        for h in [0,1]:
            for b in [0,1]:
                z = [0]*4
                z[e^2] = -(1 + s + 2*h)
                if h:
                    z[n] = -(11 + s)
                z[[e,n^2][b]] = 5 + 2*b + s
                cells.append(z)

def meet(x,y):
    if min(abs(x),abs(y)) < 5:
        return 0 if x == -y else -1
    if x*y > 0:
        return -1
    a,s = divmod(-min(x,y)-5,2)
    b,t = divmod( max(x,y)-5,2)
    return 1 << (4*a + 2*b + (s^t))

@lru_cache(None)
def next_cells(left,top):
    out = []
    for E,S,W,N in cells:
        i,j = meet(left,W), meet(top,N)
        if i >= 0 and j >= 0 and not (i & j):
            out.append((E,S,i|j))
    return out

visits = [0]*33
def visit(p,left,top,used):
    visits[p] += 1
    if p == 32:
        return
    for E,S,new in next_cells(left,top[0]):
        if (p%4 == 3 and E) or (p >= 28 and S) or (new & used):
            continue
        visit(p+1,E,top[1:]+[S],used|new)

visit(0,0,[0]*4,0)
print(visits[::4])
