# Two puzzles by Livio Zucca

| Problem | Result | Scope |
|---|---|---|
| [Big Pizza](https://www.iread.it/lz/polymultiforms.html) | An exact tiling of the inner dodecagon with all 86 pieces | Pieces may be turned over. |
| [Big Pizza · no turnovers](big-pizza/no-flips.md) | Impossible for either inventory. Every solution requires an odd number of turnovers. | Arbitrary rotations and translations are allowed. |
| [Break & Paste Dominoes, BP2a](https://www.iread.it/lz/polymultiforms3.html) | No tiling of the 4 × 8 rectangle with all 16 pieces | Each irregular fracture must meet its exact complement. Turnovers are allowed. |

These are AI-assisted constructions, arguments, and verification programs. The puzzles are due to Livio Zucca. This note makes no claim to priority, acceptance or a prize.

**中文摘要**　Big Pizza 在允许翻面的规则下有完整拼法。[禁止翻面时，两版均无解](big-pizza/no-flips.md)，且任何完整解都必须翻奇数件。BP2a 在断口只能与精确互补断口配对的规则下无解，即使允许翻面也成立。换用允许额外对接的切口，结论需要重审。两题均使用了 AI 辅助，奖金及首解资格由出题方判断。

## Reproduce the checks

With Python 3.10 or newer, run the following from this directory. No network access, search logs, or third-party packages are needed.

```sh
python3 run.py
```

The script compares the CSV and JSON coordinates, runs two geometric checks, verifies both handedness counts, computes the 4 × 8 result in two ways, and checks the solvable 4 × 7 control. The original puzzle images are linked for comparison and are not bundled.

## Big Pizza

[Why turnovers are necessary · 禁翻面无解证明](big-pizza/no-flips.md) · [Parity check](big-pizza/no_flips.py)

![Numbered layout of all 86 pieces](big-pizza/layout.svg)

[Triangle coordinates](big-pizza/triangles.csv) · [Rigid motions](big-pizza/poses.csv) · [Reference triangles](big-pizza/reference.json) · [Original inventory](https://www.geocities.ws/liviozuc/images/3hemido2.gif) · [Target](https://www.geocities.ws/liviozuc/images/pizza3.gif) · [Question](https://www.mathpuzzle.com/prizes.html)

Take the short leg of one triangle as one unit and let the vertical coordinate increase downwards. The target has successive vertices

```text
(0,6) (2,2) (6,0) (12,0) (16,2) (18,6)
(18,11) (16,15) (12,17) (6,17) (2,15) (0,11).
```

Coordinates in the data files use fifths of this unit. The three triangles in entry i of the inventory (index i−1 in the reference array) travel together. Row i of the motion table sends (x,y) to ((ax+by+e)/denominator, (cx+dy+f)/denominator). Each linear part is orthogonal. Relative to the reference drawing, 41 motions preserve orientation and 45 reverse it. The congruent entries 68 and 75 each occur once.

[The triangle checker](big-pizza/verify.py) checks the inventory, rigidity, containment in the convex target, and interior disjointness of all 33,153 triangle pairs using integer arithmetic. The 258 triangles have area one each. The polygon also has area 258. The union of finitely many closed triangles is closed, so any missing point would give a nonempty relatively open subset of the polygon of positive area. This contradicts area equality.

[A second check](big-pizza/crosscheck.py) uses the reference poses, cancellation of directed edges, and 848 intervals in 36 vertical slabs. The drawing above is for reading the solution. The proof uses the exact coordinates.

## Break & Paste Dominoes

[Cutting diagram](https://www.iread.it/lz/images/bpddraft.gif) · [Placement enumeration](bp2a/direct.py) · [Row enumeration](bp2a/short.py) · [Optional diagram check](bp2a/check_draft.py)

### From continuous geometry to a finite grid

Undo the straight pastes and rejoin the matching irregular edges in a hypothetical tiling. By the exact-complement assumption this restores sixteen ordinary 1 × 2 dominoes. The graph of positive-length edge contacts is connected because a path between interior points can avoid the finitely many vertices and cross edges transversely. A boundary contact fixes the axes of one domino and each successive contact preserves the axes. A horizontal slice avoiding vertices consists of intervals of length 1 or 2 measured from the left boundary. Taking such a slice through each vertical side shows that all vertical sides have integer coordinates. Vertical slices give the other coordinates. Thus the grid is forced even if the pieces initially move freely.

### Check 1 · Place the actual pieces

A restored domino has a full cell U and a split cell containing X and Y. Its large fragment comprises U and X. In the original puzzle piece this fragment is pasted to a small fragment Y. The table DRAFT in direct.py uses tuples (U, X cell, X key, Y cell, Y key) with cell index x+8y in the cutting plan, starting at the top left. Directions E, S, W, N are numbered 0 to 3. For X let e point from U to X. Its straight sides face −e and a perpendicular direction n. The key is 2e+s, with s equal to 0 for a clockwise turn from e to n and 1 otherwise. A Y takes the key of the X that fits it.

Try every translation of all four quarter turns and both faces of each piece inside the board. This gives **2,656 placements**. Each cell needs one X and one Y with matching keys, or a whole cell U satisfying both demands. Branch on one unsatisfied demand, trying every remaining placement meeting it. Discard only repetitions of a piece, double uses of a demand and incompatible key pairs. Every valid completion must follow one of the branches. Each placement consumes two demands of each kind. Therefore a completed board uses all 16 pieces. The enumeration reaches 1,318 nodes after 15 pieces and **zero** after 16.

A positive control with 14 of the pieces on a 4 × 7 board yields 24 oriented arrangements, or six classes under the four board symmetries. Each piece is distinct and asymmetric, so the action is free.

### Check 2 · Read four cells per row

The large fragment offers four possible paste edges, indexed by a in the order U facing −e, n, −n and X facing n. The small fragment offers two edges, indexed by b in the order Y facing e, −n in its own frame. The two handedness bits s and t either agree or differ. With the large fragment fixed, the edge pair and this relative handedness specify the small fragment uniquely. The 16 types are indexed by 4a + 2b + (s XOR t).

In short.py each cell has four signed side labels. Zero faces zero or the board exterior. Opposite labels of magnitude 1 through 4 join U to its split cell and encode handedness and whether X receives the paste. A negative paste label −(5+2a+s) must meet a positive one +(5+2b+t). Record the resulting type and reject repeats. There are 32 full-cell states and 32 split-cell states. Every keyed tiling produces an admissible sequence, so zero complete sequences suffices for impossibility. The numbers of prefixes after each complete row, including the empty prefix, are

```text
1   216   786   5028   17616   44310   56362   26312   0
```

To check the transcription separately, obtain the linked cutting diagram and run the following with Pillow installed and assertions enabled.

```sh
python3 bp2a/check_draft.py /path/to/bpddraft.gif
```

The reference GIF has SHA-256 `93ca2c95fb5728fd89b665c7b4d9b197a38901fa0a8b6157b98a81c0ed66059f`. The pixel test recovers the sixteen tuples and eight compatible orientations out of 64 ordered pairs. A raster drawing alone cannot determine which physical seam tolerances the puzzle setter intended.
