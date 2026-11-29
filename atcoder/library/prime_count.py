from math import isqrt

def prime_count(n):
    # n 以下の素数の個数 π(n)
    # 奇数だけの Lucy DP を、ふるう素数 p が p^4 > n になったところで止め、残りは素因数の個数で数える
    if n < 4:
        return max(n - 1, 0)
    r = isqrt(n)
    # small[v] = v 以下の奇数のうち、まだふるい落とされていないもの（1 とふるった素数を含む）の個数
    small = [(v + 1) >> 1 for v in range(r + 1)]
    # rough = r 以下の奇数で、まだふるい落とされていないもの（ふるった素数は除く、1 は含む）
    # large[k] = n // rough[k] 以下の奇数のうち、まだふるい落とされていないものの個数
    size = (r + 1) >> 1
    rough = [2 * i + 1 for i in range(size)]
    large = [(n // (2 * i + 1) + 1) >> 1 for i in range(size)]
    sieved = [False] * (r + 1)
    cnt = 0  # ふるった奇素数の個数（ループを抜けたときは、抜けた p も含む）
    p = 3
    while p <= r:
        if sieved[p]:
            p += 2
            continue
        cnt += 1
        if p ** 4 > n:
            break
        sieved[p] = True
        for v in range(p * p, r + 1, 2 * p):
            sieved[v] = True
        # rough から p の倍数を除きながら、large を p でふるった値にする
        k2 = 0
        for k in range(size):
            d = rough[k]
            if sieved[d]:
                continue
            dp = d * p
            # n // dp 以下の個数。dp <= r なら n // dp は large の、そうでなければ small の値
            c = large[small[dp] - cnt] if dp <= r else small[n // dp]
            large[k2] = large[k] + cnt - c
            rough[k2] = d
            k2 += 1
        size = k2
        # small[v] -= small[v // p] - (p 未満の奇素数の個数 + 1)（v >= p^2）
        v = r
        for j in range(r // p, p - 1, -1):
            c = small[j] - cnt
            while v >= j * p:
                small[v] -= c
                v -= 1
        p += 2
    # large[0] は、n 以下の奇数で最小素因数が p 以上のもの（1 とふるった素数を含む）の個数
    # p^4 > n なので、そのうちの合成数は素因数が 2 個か 3 個。その個数を rough と small から数えて引く
    res = large[0] + ((size + 2 * (cnt - 1)) * (size - 1) >> 1) - sum(large[1:size])
    for a in range(1, size):
        q = rough[a]
        m = n // q
        e = small[m // q] - cnt
        if e <= a:
            break
        t = 0
        for b in range(a + 1, e + 1):
            t += small[m // rough[b]]
        res += t - (e - a) * (cnt + a - 1)
    return res

def prime_sum(n):
    # n 以下の素数の和（prime_count と同じ DP で、個数の代わりに和を持つ）
    if n < 2:
        return 0
    r = isqrt(n)
    small = [v * (v + 1) // 2 - 1 for v in range(r + 1)]
    large = [0] + [(n // i) * (n // i + 1) // 2 - 1 for i in range(1, r + 1)]
    for p in range(2, r + 1):
        if small[p] == small[p - 1]:
            continue
        c = small[p - 1]  # p 未満の素数の和
        m = min(r, n // (p * p))
        b = min(m, r // p)
        large[1:b + 1] = [large[i] - p * (large[i * p] - c) for i in range(1, b + 1)]
        large[b + 1:m + 1] = [large[i] - p * (small[n // (i * p)] - c) for i in range(b + 1, m + 1)]
        small[p * p:] = [small[v] - p * (small[v // p] - c) for v in range(p * p, r + 1)]
    return large[1]
