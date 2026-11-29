---
title: Wavelet Matrix
category: データ構造
description: 静的な列で、区間の $k$ 番目の値や範囲内の値の個数・和を $O(\log N)$ で求める
order: 10
---

値を 2 進数で上の桁から見ていき、各桁で、その桁が $0$ のものを前に、 $1$ のものを後ろに（それぞれ元の順番のまま）並べ替えた列を、桁の数だけ作ります。各段で「先頭 $i$ 個のうち、その桁が $1$ のものの個数」を持っておくと、区間が次の段のどの区間に移るかがすぐにわかります。値は先に座標圧縮して、値そのものではなく順位を 2 進数で見るので、段の数は値の種類数 $K$ に対して $\lceil \log_2 K \rceil$ です。各段のビットは 32 個ずつ 1 つの整数に詰め、32 個ごとの 1 の個数の累積と popcount で数えます（大きなリストを何本も持つより、PyPy でのメモリの読み込みが速くなります）。

列の値は整数で、負でもかまいません。区間はすべて半開区間 $[l, r)$ です。

- `WaveletMatrix(a)`: 列 $a$ から前計算。 $O(N \log N)$
- `kth_smallest(l, r, k)`, `kth_largest(l, r, k)`: `a[l:r]` の小さい方・大きい方から $k$ 番目（0-indexed）の値
- `range_freq(l, r, lower, upper)`: `a[l:r]` のうち $\mathrm{lower}$ 以上 $\mathrm{upper}$ 未満の値の個数
- `range_sum(l, r, lower, upper)`: `a[l:r]` のうち $\mathrm{lower}$ 以上 $\mathrm{upper}$ 未満の値の和
- `prev_value(l, r, upper)`: `a[l:r]` のうち $\mathrm{upper}$ 未満の最大値（なければ `None`）
- `next_value(l, r, lower)`: `a[l:r]` のうち $\mathrm{lower}$ 以上の最小値（なければ `None`）
- `sum_smallest(l, r, k)`, `sum_largest(l, r, k)`: `a[l:r]` の小さい方・大きい方から $k$ 個の和（ $0 \le k \le r - l$）
- 計算量: 前計算以外はどれも $O(\log N)$
