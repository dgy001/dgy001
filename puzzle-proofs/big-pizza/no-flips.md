# Big Pizza requires an odd number of turnovers

**Result.** Fix the visible face of each of Livio Zucca's 86 pieces as in either of the two inventory drawings below. No translations and rotations, even through arbitrary angles, can tile the inner dodecagon. More strongly, every complete tiling must turn over an odd number of pieces relative to either drawing. The [construction allowing turnovers](../README.md#big-pizza) shows that the two rule sets give different answers.

**结论**　以任一张清单图所示的面为准，只平移和旋转都无法拼满目标十二边形。任何完整拼法都必须翻转奇数件。下方附中文证明。

## Counting the two orientations

Split every piece along its drawn lines into three right triangles with legs 1 and 2. Let O be the right angle, S the endpoint of the short leg and L the endpoint of the long leg. Use the sign of det(S−O, L−O) for handedness, with x increasing rightwards and y downwards. Reversing the coordinate convention just interchanges the two signs. A direct rigid motion preserves each sign.

| Configuration | Positive | Negative | Pieces turned over to reach the displayed tiling |
|---|---:|---:|---:|
| [First drawing · 3hemido2.gif](https://www.geocities.ws/liviozuc/images/3hemido2.gif) | 119 | 139 | 45 |
| [Second drawing · 3domsparity.gif](https://www.geocities.ws/liviozuc/images/3domsparity.gif) | 119 | 139 | 47 |
| [Tiling · layout.svg](layout.svg) | 126 | 132 | 0 |

## Why both counts must be even

**Lemma.** In any finite tiling of a centrally symmetric polygon by right triangles with legs 1 and 2, the two handedness counts are even. In fact this holds separately in each short-leg direction class modulo a quarter turn.

1. Traverse every triangle boundary in the same sense. For each unoriented line direction, choose a positive sense and sum the directed lengths of all parallel edges. Interior segments cancel pairwise, subdividing at endpoints if necessary. Opposite boundary segments of the polygon cancel by central symmetry. Thus for the signed counts of whole edges of lengths 1, 2 and √5 we have

   $$a+2b+c\sqrt{5}=0.$$

   Irrationality gives c = 0 and a = −2b. Signed and unsigned counts agree modulo two. In every direction both the number of short legs and the number of hypotenuses are therefore even. This argument also covers partial edge contacts.

2. Combine perpendicular directions. For each short-leg direction x modulo π/2, let p(x) and m(x) be the positive and negative triangle counts reduced modulo two. Put α = arctan(1/2). With the short leg along the positive x-axis, the two possible hypotenuse vectors from S to L are (−1, 2) and (−1, −2). Their directions modulo π/2 are α and −α. Rotating the triangle adds x to these angles. The two evenness statements imply

   $$p(x)=m(x),\qquad p(x-\alpha)=m(x+\alpha).$$

   Hence p(x) = p(x + 2α).

3. The step 2α has infinite order modulo π/2. Indeed, exp(2iα) = (3 + 4i)/5. If n > 0 steps gave a multiple of π/2, some integer k would satisfy

   $$(3+4i)^n=5^n i^k.$$

   Map Gaussian integers to integers modulo 5 by sending i to 2. This preserves multiplication because 2² ≡ −1 modulo 5. The left side maps to 1, the right to 0. This is impossible.

4. A value p(x) = 1 would force infinitely many occupied direction classes. A finite tiling has only finitely many. Thus p and m vanish everywhere, proving the lemma.

The [target](https://www.geocities.ws/liviozuc/images/pizza3.gif) is centrally symmetric about (9, 17/2), as can also be checked from its [listed vertices](../README.md#big-pizza). Both inventories have odd counts, ruling out a tiling without turnovers. Turning over a piece with r positive triangles changes the positive count by 3 − 2r, an odd integer. Thus precisely an odd number of pieces must reverse orientation in any solution. This necessary condition alone does not determine the minimum number of turnovers.

## Reproducing the finite input

Run the following from the directory containing this note, with Python 3.10 or newer.

```sh
python3 no_flips.py
```

The script infers O, S and L from squared distances in [reference.json](reference.json). It uses the signs of the linear determinants in [second-inventory.csv](second-inventory.csv) to obtain the second count. It then checks the [placement](poses.csv) and its individual direction classes as a positive control. The mathematical argument above does not depend on finding that particular placement.

For an optional check against the drawings, save the three linked GIFs under their original names in a separate folder. The repository contains no original GIFs. Run

```sh
python3 check_drawings.py /path/to/folder
```

The script checks file hashes, reconstructs 258 triangles from the first drawing using [the piece boxes](first-boxes.csv), samples the target outline and compares all 86 masks to the second drawing. Of the 86 masks, 82 match exactly. The remaining four lack 7 tip pixels in total. Every permitted match for a given mask agrees on the piece ID and determinant sign. These raster checks document how the geometric inputs were read. The proof concerns the exact triangles.

Under the first drawing's numbering the second reverses pieces 31, 37, 42, 43, 48, 49, 51, 53, 57, 68, 71, 72, 78 and 84. Six of these are also turned over in the first drawing's solution, giving 45 + 14 − 2 × 6 = 47 relative to the second.

## 中文证明

每片沿原图细分为三个直角边长为 1 和 2 的小三角形。以直角顶点为 O、短边和长边的另一端分别为 S、L，按行列式 det(S−O, L−O) 的正负区分手性。平移和旋转保持手性。

让所有三角形边界按相同绕向行走。固定任一平行方向，内部公共边段在细分后相互抵消，中心对称外框的对边也相互抵消。三种整边的有向条数满足 a + 2b + c√5 = 0，故 c = 0，a = −2b。模 2 时正负号相同，因此每个方向的短边数与斜边数都为偶数。

把垂直的方向合并，角度按 π/2 取模。令 p(x)、m(x) 分别表示短边方向为 x 的两种手性三角形数量模 2 的值。记 α = arctan(1/2)，两种手性的斜边方向分别为 x + α 和 x − α。由短边和斜边的偶性，p(x) = m(x)，且 p(x − α) = m(x + α)。于是 p(x) = p(x + 2α)。

若沿 2α 走 n 个正整数步回到同一方向类，则 (3 + 4i)ⁿ = 5ⁿ iᵏ，其中 k 为整数。模 5 时可把 i 代成 2，因为 2² ≡ −1。左边为 1，右边为 0，矛盾。因此只要一个 p(x) 为 1，就需要无穷多个方向类，与三角形数目有限矛盾。故每一方向类两种手性的数量分别为偶数。

目标关于 (9, 17/2) 中心对称。两张原图均有 119 个正手性和 139 个负手性三角形，完全禁翻面时无解。每翻一件，三个小三角形均改变手性，正手性总数的奇偶性随之改变。故任一完整拼法都须翻奇数件。

This proof and the checks were developed with AI assistance. No claim of priority, prize eligibility or acceptance is made.
