"""Optional check from Zucca's own GIF. Requires Pillow, makes no network requests."""
from PIL import Image
from collections import Counter
from direct import DRAFT
import sys

# Assign components in raster order, ignoring the white background outside.
def components(path):
    im = Image.open(path).convert('L')
    w,h = im.size
    assert (w,h) == (1235,782)
    a = bytearray(im.tobytes())
    n = 0
    for i in range(w*h):
        if a[i]!=255:
            continue
        n += 1
        a[i] = n
        stack = [i]
        while stack:
            j = stack.pop()
            for k in (j-1,j+1,j-w,j+w):
                if 0 <= k < w*h and a[k]==255 and (k//w==j//w or k%w==j%w):
                    a[k]=n
                    stack.append(k)
    assert n==17
    assert all(a.count(i)==40331 for i in range(2,18))
    return a,w

def turn(mask,key):
    # From key zero to key 2e+s, on the 142 x 142 inner pixel array.
    e,s = divmod(key,2)
    if s:
        mask = {(x,141-y) for x,y in mask}
    for _ in range(e):
        mask = {(141-y,x) for x,y in mask}
    return mask

def inspect(path):
    a,w = components(path)
    pieces = [{} for _ in range(16)]
    split = {}
    for p in range(40):
        x0,y0 = 42+143*(p%8),26+143*(p//8)
        ids = [a[(y0+y)*w+x0+x] for y in range(142) for x in range(142)]
        cnt = Counter(ids)
        for i,num in cnt.items():
            if i>=2:
                assert num not in pieces[i-2]
                pieces[i-2][num] = p
        if 7254 in cnt.values():
            assert sorted(cnt.values()) == [281,7254,12629]
            split[p] = tuple({(j%142,j//142) for j,i in enumerate(ids) if cnt[i]==size}
                             for size in (7254,12629))
    key = {}
    masks = {}
    for item in pieces:
        u,v = item[20164],item[7254]
        e = [(1,0),(0,1),(-1,0),(0,-1)].index((v%8-u%8,v//8-u//8))
        X,Y = split[v]
        sides = [sum(x==141 for x,y in X),sum(y==141 for x,y in X),
                 sum(x==0 for x,y in X),sum(y==0 for x,y in X)]
        n, = [d for d in ((e+1)%4,(e+3)%4) if sides[d]>100]
        k = 2*e + int(n==(e+3)%4)
        key[v] = k
        assert masks.setdefault(k,(X,Y)) == (X,Y)
    # Generate all 8 orientations, including any absent from the layout.
    ref = tuple(turn(m,1) for m in masks[1])
    for k in range(8):
        pair = tuple(turn(m,k) for m in ref)
        assert masks.setdefault(k,pair)==pair
    for i,(X,_) in masks.items():
        for j,(_,Y) in masks.items():
            assert X.isdisjoint(Y) == (i==j)
    print('16 components, 8 orientations of each cut, 8 of 64 matches')
    for i,item in enumerate(pieces):
        u,v,w = (item[n] for n in (20164,7254,12629))
        p = (u,v,key[v],w,key[w])
        print(chr(65+i),p)
        assert DRAFT[i]==p
    print('Exact match to DRAFT in direct.py')

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O.')
    inspect(sys.argv[1] if len(sys.argv)>1 else 'bpddraft.gif')
