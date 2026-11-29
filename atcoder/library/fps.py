MOD = 998244353
_INV = [0, 1]  # _INV[i] = i の逆元（必要な分だけ伸ばす）

def _rates():
    # NTT の回転因子の表（原始根 3、MOD - 1 = 2^23 * 119）
    root, iroot = [0] * 24, [0] * 24
    root[23] = pow(3, (MOD - 1) >> 23, MOD)  # 1 の原始 2^23 乗根
    iroot[23] = pow(root[23], MOD - 2, MOD)
    for i in range(22, -1, -1):
        root[i] = root[i + 1] * root[i + 1] % MOD
        iroot[i] = iroot[i + 1] * iroot[i + 1] % MOD
    rate2, irate2 = [0] * 22, [0] * 22
    prod = iprod = 1
    for i in range(22):
        rate2[i] = root[i + 2] * prod % MOD
        irate2[i] = iroot[i + 2] * iprod % MOD
        prod = prod * iroot[i + 2] % MOD
        iprod = iprod * root[i + 2] % MOD
    rate3, irate3 = [0] * 21, [0] * 21
    prod = iprod = 1
    for i in range(21):
        rate3[i] = root[i + 3] * prod % MOD
        irate3[i] = iroot[i + 3] * iprod % MOD
        prod = prod * iroot[i + 3] % MOD
        iprod = iprod * root[i + 3] % MOD
    return root[2], iroot[2], rate2, irate2, rate3, irate3

_IMAG, _IIMAG, _RATE2, _IRATE2, _RATE3, _IRATE3 = _rates()

def _butterfly(a):
    # NTT（長さは 2 べき。結果はビットを逆にした順に並ぶ）。2 段ずつまとめて回す
    mod, imag = MOD, _IMAG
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
    mod, iimag = MOD, _IIMAG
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

def _convolution(a, b):
    # a と b の畳み込み（mod 998244353）。短い方が 40 以下なら素朴に掛ける
    n, m = len(a), len(b)
    if n == 0 or m == 0:
        return []
    if min(n, m) <= 40:
        if n < m:
            a, b, n, m = b, a, m, n
        res = [0] * (n + m - 1)
        for j in range(m):
            y = b[j]
            for i in range(n):
                res[i + j] = (res[i + j] + a[i] * y) % MOD
        return res
    z = 1 << (n + m - 2).bit_length()
    a = [x % MOD for x in a] + [0] * (z - n)
    b = [x % MOD for x in b] + [0] * (z - m)
    _butterfly(a)
    _butterfly(b)
    a = [x * y % MOD for x, y in zip(a, b)]
    _butterfly_inv(a)
    iz = pow(z, MOD - 2, MOD)
    return [a[i] * iz % MOD for i in range(n + m - 1)]

def fps_diff(f):
    # 微分 f'
    return [f[i] * i % MOD for i in range(1, len(f))]

def fps_integral(f):
    # 積分（定数項は 0）
    _inv_table(len(f))
    return [0] + [f[i] * _INV[i + 1] % MOD for i in range(len(f))]

def _inv_table(n):
    # _INV を n 以上の長さに伸ばす
    while len(_INV) <= n:
        i = len(_INV)
        _INV.append(-(MOD // i) * _INV[MOD % i] % MOD)

def fps_inv(f, n):
    # 1 / f の最初の n 項（f[0] は 0 でない）
    mod = MOD
    g = [pow(f[0], mod - 2, mod)]
    m = 1
    while m < n:
        # g (2 - f g)。f g は m 次未満が 1, 0, 0, ... なので、m 次から 2m - 1 次だけを使う
        # 長さ 2m の巡回畳み込みであふれる項は m 次未満に落ちるので、2m の NTT で足りる
        a = [x % mod for x in f[:2 * m]]
        a += [0] * (2 * m - len(a))
        b = g + [0] * m
        _butterfly(a)
        _butterfly(b)
        a = [x * y % mod for x, y in zip(a, b)]
        _butterfly_inv(a)
        a[:m] = [0] * m
        _butterfly(a)
        a = [x * y % mod for x, y in zip(a, b)]
        _butterfly_inv(a)
        iz = pow(2 * m, mod - 2, mod)
        iz = -iz * iz % mod  # 逆変換 2 回分の 1 / (2m) と符号
        g += [x * iz % mod for x in a[m:]]
        m *= 2
    return g[:n]

def fps_log(f, n):
    # log f の最初の n 項（f[0] = 1）
    if n <= 1:
        return [0] * n
    g = _convolution(fps_diff(f[:n]), fps_inv(f, n - 1))[:n - 1]
    return fps_integral(g + [0] * (n - 1 - len(g)))

def fps_exp(f, n):
    # exp f の最初の n 項（f[0] = 0）
    # b は exp f、c は 1 / b を、x^m 未満まで正しく持ち、NTT した列を次の段でも使い回す
    mod = MOD
    if n <= 1:
        return [1] * n
    f = [x % mod for x in f[:n]] + [0] * (n - len(f))
    _inv_table(2 * n)
    inv = _INV
    b = [1, f[1]]
    c = [1]
    z2 = [1, 1]  # c の NTT（長さ m）
    m = 2
    while m < n:
        y = b + [0] * m
        _butterfly(y)
        # c を x^m 未満まで正しくする（ c (2 - b c) ）
        z1 = z2
        z = [y[i] * z1[i] % mod for i in range(m)]
        _butterfly_inv(z)
        z[:m >> 1] = [0] * (m >> 1)
        _butterfly(z)
        iz = inv[m] * inv[m] % mod
        for i in range(m):
            z[i] = -z[i] * z1[i] % mod
        _butterfly_inv(z)
        c += [x * iz % mod for x in z[m >> 1:]]
        z2 = c + [0] * m
        _butterfly(z2)
        # q = f' - b' / b を x^(2m - 1) 未満まで求める（m - 1 次未満は 0）
        x = [f[i] * i % mod for i in range(1, m)] + [0]
        _butterfly(x)
        x = [x[i] * y[i] % mod for i in range(m)]
        _butterfly_inv(x)
        im = inv[m]
        for i in range(m):
            x[i] = x[i] * im % mod
        for i in range(1, m):
            x[i - 1] -= b[i] * i
        x += x
        x[-1] = 0
        x[:m - 1] = [0] * (m - 1)
        _butterfly(x)
        x = [x[i] * z2[i] % mod for i in range(2 * m)]
        _butterfly_inv(x)
        im = inv[2 * m]
        # 積分して f を足すと f - log b（m 次以上）
        for i in range(2 * m - 1, m - 1, -1):
            x[i] = x[i - 1] * im % mod * inv[i] % mod
        x[:m] = [0] * m
        for i in range(m, min(n, 2 * m)):
            x[i] += f[i]
        # b (1 + f - log b) の m 次以上
        _butterfly(x)
        x = [x[i] * y[i] % mod for i in range(2 * m)]
        _butterfly_inv(x)
        im = inv[2 * m]
        b += [v * im % mod for v in x[m:]]
        m *= 2
    return b[:n]

def fps_pow(f, k, n):
    # f^k の最初の n 項（k >= 0。k = 0 なら 1）
    if k == 0:
        return [1] + [0] * (n - 1) if n > 0 else []
    d = 0  # f の 0 でない最初の項の次数
    while d < len(f) and d < n and f[d] % MOD == 0:
        d += 1
    if d == len(f) or d * k >= n:
        return [0] * n
    # f = c x^d g（g[0] = 1）として、f^k = c^k x^(dk) exp(k log g)
    m = n - d * k
    c = f[d] % MOD
    ic = pow(c, MOD - 2, MOD)
    g = fps_log([x * ic % MOD for x in f[d:d + m]], m)
    g = fps_exp([x * (k % MOD) % MOD for x in g], m)
    ck = pow(c, k, MOD)
    return [0] * (d * k) + [x * ck % MOD for x in g]

def fps_sqrt(f, n):
    # f[0] = 1 のとき、定数項が 1 の f^(1/2) の最初の n 項
    return fps_exp([x * ((MOD + 1) // 2) % MOD for x in fps_log(f, n)], n)
