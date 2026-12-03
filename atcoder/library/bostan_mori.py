_MOD = 998244353  # この mod のときだけ NTT で掛け算をする

def _rates():
    # NTT の回転因子の表（原始根 3、_MOD - 1 = 2^23 * 119）
    root, iroot = [0] * 24, [0] * 24
    root[23] = pow(3, (_MOD - 1) >> 23, _MOD)  # 1 の原始 2^23 乗根
    iroot[23] = pow(root[23], _MOD - 2, _MOD)
    for i in range(22, -1, -1):
        root[i] = root[i + 1] * root[i + 1] % _MOD
        iroot[i] = iroot[i + 1] * iroot[i + 1] % _MOD
    rate2, irate2 = [0] * 22, [0] * 22
    prod = iprod = 1
    for i in range(22):
        rate2[i] = root[i + 2] * prod % _MOD
        irate2[i] = iroot[i + 2] * iprod % _MOD
        prod = prod * iroot[i + 2] % _MOD
        iprod = iprod * root[i + 2] % _MOD
    rate3, irate3 = [0] * 21, [0] * 21
    prod = iprod = 1
    for i in range(21):
        rate3[i] = root[i + 3] * prod % _MOD
        irate3[i] = iroot[i + 3] * iprod % _MOD
        prod = prod * iroot[i + 3] % _MOD
        iprod = iprod * root[i + 3] % _MOD
    return root[2], iroot[2], rate2, irate2, rate3, irate3

_IMAG, _IIMAG, _RATE2, _IRATE2, _RATE3, _IRATE3 = _rates()

def _butterfly(a):
    # NTT（長さは 2 べき。結果はビットを逆にした順に並ぶ）。2 段ずつまとめて回す
    mod, imag = _MOD, _IMAG
    h = len(a).bit_length() - 1
    ln = 0
    while ln < h:
        if h - ln == 1:
            p = 1 << (h - ln - 1)
            rot = 1
            for s in range(1 << ln):
                off = s << (h - ln)
                for i in range(off, off + p):
                    l = a[i]
                    r = a[i + p] * rot % mod
                    a[i] = (l + r) % mod
                    a[i + p] = (l - r) % mod
                rot = rot * _RATE2[(~s & (s + 1)).bit_length() - 1] % mod
            ln += 1
        else:
            p = 1 << (h - ln - 2)
            rot = 1
            for s in range(1 << ln):
                rot2 = rot * rot % mod
                rot3 = rot2 * rot % mod
                off = s << (h - ln)
                for i in range(off, off + p):
                    a0 = a[i]
                    a1 = a[i + p] * rot
                    a2 = a[i + 2 * p] * rot2
                    a3 = a[i + 3 * p] * rot3
                    x = (a1 - a3) % mod * imag
                    a[i] = (a0 + a2 + a1 + a3) % mod
                    a[i + p] = (a0 + a2 - a1 - a3) % mod
                    a[i + 2 * p] = (a0 - a2 + x) % mod
                    a[i + 3 * p] = (a0 - a2 - x) % mod
                rot = rot * _RATE3[(~s & (s + 1)).bit_length() - 1] % mod
            ln += 2

def _butterfly_inv(a):
    # _butterfly の逆変換（長さ倍されたまま）
    mod, iimag = _MOD, _IIMAG
    h = len(a).bit_length() - 1
    ln = h
    while ln:
        if ln == 1:
            p = 1 << (h - 1)
            irot = 1
            for s in range(1 << (ln - 1)):
                off = s << h
                for i in range(off, off + p):
                    l = a[i]
                    r = a[i + p]
                    a[i] = (l + r) % mod
                    a[i + p] = (l - r) * irot % mod
                irot = irot * _IRATE2[(~s & (s + 1)).bit_length() - 1] % mod
            ln -= 1
        else:
            p = 1 << (h - ln)
            irot = 1
            for s in range(1 << (ln - 2)):
                irot2 = irot * irot % mod
                irot3 = irot2 * irot % mod
                off = s << (h - ln + 2)
                for i in range(off, off + p):
                    a0 = a[i]
                    a1 = a[i + p]
                    a2 = a[i + 2 * p]
                    a3 = a[i + 3 * p]
                    x = (a2 - a3) * iimag % mod
                    a[i] = (a0 + a1 + a2 + a3) % mod
                    a[i + p] = (a0 - a1 + x) * irot % mod
                    a[i + 2 * p] = (a0 + a1 - a2 - a3) * irot2 % mod
                    a[i + 3 * p] = (a0 - a1 - x) * irot3 % mod
                irot = irot * _IRATE3[(~s & (s + 1)).bit_length() - 1] % mod
            ln -= 2

def _mul(f, g, mod):
    # 多項式の積。mod が 998244353 で両方が長いときは NTT、それ以外は素朴に O(len(f) len(g))
    n, m = len(f), len(g)
    if n == 0 or m == 0:
        return []
    if mod == _MOD and min(n, m) > 40:
        z = 1 << (n + m - 2).bit_length()
        a = [x % _MOD for x in f] + [0] * (z - n)
        b = [x % _MOD for x in g] + [0] * (z - m)
        _butterfly(a)
        _butterfly(b)
        a = [x * y % _MOD for x, y in zip(a, b)]
        _butterfly_inv(a)
        iz = pow(z, _MOD - 2, _MOD)
        return [a[i] * iz % _MOD for i in range(n + m - 1)]
    res = [0] * (n + m - 1)
    for i, x in enumerate(f):
        if x:
            for j, y in enumerate(g):
                res[i + j] = (res[i + j] + x * y) % mod
    return res

def _bostan_mori_ntt(P, Q, n):
    # mod 998244353 の bostan_mori。P, Q を長さ z = 2 half の NTT した値のまま持ち、
    # 1 回の操作で長さ half の値に縮めてから、長さ z に戻す（逆変換と NTT を長さ half で 2 回ずつ）
    mod = _MOD
    P = [x % mod for x in P[:n + 1]]
    Q = [x % mod for x in Q[:n + 1]]
    if not P:
        return 0
    half = 1 << (max(len(P), len(Q)) - 1).bit_length()
    z = 2 * half
    h = half.bit_length() - 1
    rev = [0] * half  # rev[i] = i の下 h ビットを逆順にしたもの
    for i in range(1, half):
        rev[i] = (rev[i >> 1] >> 1) | ((i & 1) << (h - 1))
    iw = pow(pow(3, (mod - 1) // z, mod), mod - 2, mod)  # 1 の原始 z 乗根の逆元
    inv2 = (mod + 1) // 2
    w = [0] * half  # w[i] = 1 / (2 x)（x は、ビットを逆にした順で 2i 番目の点）
    f = inv2
    for i in rev:
        w[i] = f
        f = f * iw % mod
    sc = [1] * half  # 長さ half から z に伸ばすときに、i 次の係数に掛ける (1 の原始 z 乗根)^i / half
    sc[0] = pow(half, mod - 2, mod)
    r = pow(3, (mod - 1) // z, mod)
    for i in range(1, half):
        sc[i] = sc[i - 1] * r % mod
    a = P + [0] * (z - len(P))
    b = Q + [0] * (z - len(Q))
    _butterfly(a)
    _butterfly(b)
    while True:
        # 添字 2i と 2i + 1 が x と -x での値。Q(x) Q(-x) と、P(x) Q(-x) の偶数次（n が奇数なら奇数次）の部分を求める
        v = [b[2 * i] * b[2 * i + 1] % mod for i in range(half)]
        if n & 1:
            u = [(a[2 * i] * b[2 * i + 1] - a[2 * i + 1] * b[2 * i]) % mod * w[i] % mod for i in range(half)]
        else:
            u = [(a[2 * i] * b[2 * i + 1] + a[2 * i + 1] * b[2 * i]) % mod * inv2 % mod for i in range(half)]
        n >>= 1
        if n < half:
            break
        for c in (u, v):
            t = c[:]
            _butterfly_inv(t)
            t = [x * y % mod for x, y in zip(t, sc)]
            _butterfly(t)
            c += t
        a, b = u, v
    # n が half より小さくなったら係数に戻し、x^n までに切り詰めて続ける
    _butterfly_inv(u)
    _butterfly_inv(v)
    ih = sc[0]
    return bostan_mori([x * ih % mod for x in u], [x * ih % mod for x in v], n, mod)

def bostan_mori(P, Q, n, mod):
    # 形式的冪級数 P(x) / Q(x) の x^n の係数（Q[0] は mod で逆元を持つ）
    P = P[:n + 1]  # x^n より上の項は答えに関係しない
    Q = Q[:n + 1]
    if mod == _MOD and len(Q) > 40:
        return _bostan_mori_ntt(P, Q, n)
    while n:
        R = [q if i % 2 == 0 else -q % mod for i, q in enumerate(Q)]  # Q(-x)
        P = _mul(P, R, mod)[n & 1::2]
        Q = _mul(Q, R, mod)[::2]
        n >>= 1
    return P[0] * pow(Q[0], -1, mod) % mod if P else 0

def linear_recurrence(a, c, n, mod):
    # a[i] = c[0] a[i - 1] + c[1] a[i - 2] + ... + c[d - 1] a[i - d]（i >= d）を満たす数列の第 n 項
    # a は最初の d 項（d = len(c)）
    d = len(c)
    if d == 0:
        return 0
    Q = [1] + [-x % mod for x in c]
    P = _mul(a[:d], Q, mod)[:d]
    return bostan_mori(P, Q, n, mod)

def berlekamp_massey(a, mod):
    # 数列 a を満たす最短の線形漸化式の係数 c（a[i] = c[0] a[i - 1] + ... + c[d - 1] a[i - d]）。mod は素数
    C = [1]  # 今の漸化式 1 - c[0] x - c[1] x^2 - ...
    B = [1]  # 最後に長さが変わる前の漸化式
    L = 0
    m = 1
    b = 1
    for i in range(len(a)):
        d = a[i]  # 今の漸化式で a[i] を予測したときのずれ
        for j in range(1, L + 1):
            d = (d + C[j] * a[i - j]) % mod
        if d == 0:
            m += 1
            continue
        coef = d * pow(b, mod - 2, mod) % mod
        T = C[:]
        if len(C) < len(B) + m:
            C += [0] * (len(B) + m - len(C))
        for j, x in enumerate(B):
            C[j + m] = (C[j + m] - coef * x) % mod
        if 2 * L <= i:
            L = i + 1 - L
            B = T
            b = d
            m = 1
        else:
            m += 1
    return [-x % mod for x in C[1:L + 1]]
