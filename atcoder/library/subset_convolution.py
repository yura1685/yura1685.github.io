def subset_convolution(f, g, mod=998244353):
    # h[S] = (T ⊆ S についての f[T] g[S - T] の和)。f と g の長さは同じ 2 べき
    size = len(f)
    n = size.bit_length() - 1
    pc = [0] * size  # pc[S] = S の要素数
    for s in range(1, size):
        pc[s] = pc[s >> 1] + (s & 1)
    # F[i * size + S] = (S の部分集合 T で要素数が i のものについての f[T] の和)。G も同じ
    # 要素数 i の段では、S < 2^i - 1 なら |S| < i なので 0 のまま。そこは飛ばす
    F = [0] * ((n + 1) * size)
    G = [0] * ((n + 1) * size)
    for s in range(size):
        F[pc[s] * size + s] = f[s] % mod
        G[pc[s] * size + s] = g[s] % mod
    for i in range(n + 1):
        lo = i * size + (1 << i) - 1
        hi = (i + 1) * size
        for b in range(n):
            bit = 1 << b
            s = lo | bit
            while s < hi:  # s は bit が立っているものだけを小さい順に動く
                F[s] += F[s ^ bit]
                G[s] += G[s ^ bit]
                s = (s + 1) | bit
    F = [x % mod for x in F]
    G = [x % mod for x in G]
    # 要素数 k の段を、i + j = k についての F[i] G[j] の和で上書きする（k の大きい方から）
    # S > 2^n - 2^(n - k) は上の k ビットがすべて立っていて |S| > k なので、使わない
    for k in range(n, -1, -1):
        x = k * size
        for s in range(size):
            F[x + s] = F[x + s] * G[s] % mod
        hi = size - (1 << (n - k)) + 1
        for i in range(k):
            y = i * size
            z = (k - i) * size
            for s in range((1 << max(i, k - i)) - 1, hi):
                F[x + s] += F[y + s] * G[z + s] % mod
    # 各段をメビウス変換して、要素数が段と同じ S の値を取り出す
    for k in range(n + 1):
        lo = k * size
        hi = lo + size - (1 << (n - k)) + 1
        for b in range(n):
            bit = 1 << b
            s = lo | bit
            while s < hi:
                F[s] -= F[s ^ bit]
                s = (s + 1) | bit
    return [F[pc[s] * size + s] % mod for s in range(size)]
