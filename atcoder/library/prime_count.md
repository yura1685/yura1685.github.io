---
title: 素数の個数（Lucy DP）
category: 整数論
description: $n$ 以下の素数の個数 $\pi(n)$ を $O(n^{3/4} / \log n)$ で求める
order: 8
---

$S(v, p)$ を「 $2$ 以上 $v$ 以下の整数のうち、素数であるか、最小素因数が $p$ より大きいものの個数」とします。 $S(v, 1) = v - 1$ から始めて $p$ を小さい順に増やすと、 $p$ が素数で $p^2 \le v$ のときだけ $S(v, p) = S(v, p - 1) - (S(\lfloor v / p \rfloor, p - 1) - S(p - 1, p - 1))$ と変わり、 $p^2 > v$ になったところで $S(v, p) = \pi(v)$ になります。 $\lfloor \lfloor n / i \rfloor / p \rfloor = \lfloor n / (ip) \rfloor$ なので、 $v$ は $\lfloor n / i \rfloor$ の形の $O(\sqrt{n})$ 個の値（[floor(n/i) の商列挙](floor_quotients.html) を参照）だけを持てば足ります。 $\sqrt{n}$ 以下の $v$ は $v$ を添字に、それより大きい $v = \lfloor n / i \rfloor$ は $i$ を添字にして、2 つのリストで持ちます。

`prime_count` では、さらに 3 つの工夫で数倍速くしています。偶数は最初から除いて奇数だけを数えます。大きい側の値は、まだふるい落とされていない $i$ の分だけを持ちます（ $\lfloor n / i \rfloor$ の値が後で使われるのは、そういう $i$ だけです）。ふるう素数 $p$ が $p^4 > n$ になったら DP を打ち切ります。このとき残っている合成数は最小素因数が $n^{1/4}$ より大きく、素因数は 2 個か 3 個なので、その個数を DP の値から数えて引きます。`prime_sum` は上の DP のままです。

- `prime_count(n)`: $n$ 以下の素数の個数 $\pi(n)$。 $O(n^{3/4} / \log n)$（PyPy で $n = 10^{11}$ のとき約 $0.1$ 秒）
- `prime_sum(n)`: $n$ 以下の素数の和。同じ DP で、個数の代わりに和を持つ。 $O(n^{3/4} / \log n)$

$n = 10^{11}$ 程度までが目安です。メモリは $O(\sqrt{n})$ です。 $n$ が大きいと `prime_sum` の値は $2^{63}$ を超えるので、PyPy では少し遅くなります（必要なら途中で mod を取ります）。

例:

```python
print(prime_count(pow(10, 10)))  # 455052511
```
