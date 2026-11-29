from bisect import bisect_left

def _popcount(x):
    # 32 ビット以下の整数の、1 のビットの個数
    x -= (x >> 1) & 0x55555555
    x = (x & 0x33333333) + ((x >> 2) & 0x33333333)
    x = (x + (x >> 4)) & 0x0F0F0F0F
    return (x * 0x01010101) >> 24 & 0x3F

class WaveletMatrix:
    # 整数の列 a に対する区間のクエリ（値の更新はできない）
    # 値は座標圧縮してから、順位を 2 進数で上の桁から見ていく
    def __init__(self, a):
        n = len(a)
        self.vals = vals = sorted(set(a))  # 値の種類（小さい順）。順位 i の値が vals[i]
        idx = {x: i for i, x in enumerate(vals)}
        self.log = log = max((len(vals) - 1).bit_length(), 1)
        self.pre = [0] * (n + 1)  # a の累積和
        for i, x in enumerate(a):
            self.pre[i + 1] = self.pre[i] + x
        # 段 j の先頭 i 個のうち見ているビットが 1 のものの個数は
        # cnt[j][i >> 5] + (bits[j][i >> 5] の上から i & 31 ビットの 1 の個数)
        self.bits = []   # bits[j][b] = 段 j の 32b 番目から 32 個のビットを、上の桁から並べたもの
        self.cnt = []    # cnt[j][b] = 段 j の先頭 32b 個のうち、見ているビットが 1 のものの個数
        self.zeros = []  # zeros[j] = 段 j で見ているビットが 0 のものの個数
        self.sums = []   # sums[j][i] = 段 j で並べ替えたあとの先頭 i 個の（元の値の）和
        m = (n >> 5) + 1
        cur = [idx[x] for x in a]
        for d in range(log - 1, -1, -1):
            bits = [0] * m
            zero = []
            one = []
            for i, x in enumerate(cur):
                if x >> d & 1:
                    bits[i >> 5] |= 1 << (31 - (i & 31))
                    one.append(x)
                else:
                    zero.append(x)
            cnt = [0] * m
            for b in range(m - 1):
                cnt[b + 1] = cnt[b] + _popcount(bits[b])
            cur = zero + one
            s = [0] * (n + 1)
            t = 0
            for i, x in enumerate(cur):
                t += vals[x]
                s[i + 1] = t
            self.bits.append(bits)
            self.cnt.append(cnt)
            self.zeros.append(len(zero))
            self.sums.append(s)

    def _ones(self, j, i):
        # 段 j の先頭 i 個のうち、見ているビットが 1 のものの個数
        return self.cnt[j][i >> 5] + _popcount(self.bits[j][i >> 5] >> (32 - (i & 31)))

    def kth_smallest(self, l, r, k):
        # a[l:r] の小さい方から k 番目（0-indexed）
        # よく使うので _ones を中に展開している（PyPy で 2 割ほど速い）
        bits, cnt, zeros = self.bits, self.cnt, self.zeros
        res = 0
        for j in range(self.log):
            bj, cj = bits[j], cnt[j]
            x = bj[l >> 5] >> (32 - (l & 31))
            x -= (x >> 1) & 0x55555555
            x = (x & 0x33333333) + ((x >> 2) & 0x33333333)
            x = (x + (x >> 4)) & 0x0F0F0F0F
            ol = cj[l >> 5] + ((x * 0x01010101) >> 24 & 0x3F)
            x = bj[r >> 5] >> (32 - (r & 31))
            x -= (x >> 1) & 0x55555555
            x = (x & 0x33333333) + ((x >> 2) & 0x33333333)
            x = (x + (x >> 4)) & 0x0F0F0F0F
            orr = cj[r >> 5] + ((x * 0x01010101) >> 24 & 0x3F)
            z = (r - orr) - (l - ol)  # [l, r) のうち見ているビットが 0 のものの個数
            res <<= 1
            if k < z:
                l -= ol
                r -= orr
            else:
                k -= z
                res |= 1
                l = zeros[j] + ol
                r = zeros[j] + orr
        return self.vals[res]

    def kth_largest(self, l, r, k):
        # a[l:r] の大きい方から k 番目（0-indexed）
        return self.kth_smallest(l, r, r - l - 1 - k)

    def sum_smallest(self, l, r, k):
        # a[l:r] の小さい方から k 個の和
        if k == 0:
            return 0
        k -= 1
        res = 0
        rank = 0
        for j in range(self.log):
            ol, orr = self._ones(j, l), self._ones(j, r)
            zl, zr = l - ol, r - orr
            rank <<= 1
            if k < zr - zl:
                l, r = zl, zr
            else:
                k -= zr - zl
                res += self.sums[j][zr] - self.sums[j][zl]
                rank |= 1
                l, r = self.zeros[j] + ol, self.zeros[j] + orr
        return res + (k + 1) * self.vals[rank]

    def sum_largest(self, l, r, k):
        # a[l:r] の大きい方から k 個の和
        return self.pre[r] - self.pre[l] - self.sum_smallest(l, r, r - l - k)

    def _less(self, l, r, upper):
        # a[l:r] のうち upper 未満の値の (個数, 和)
        u = bisect_left(self.vals, upper)  # upper 未満の値の種類数（順位が u 未満なら upper 未満）
        if u == 0:
            return 0, 0
        if u == len(self.vals):
            return r - l, self.pre[r] - self.pre[l]
        cnt = 0
        s = 0
        for j in range(self.log):
            ol, orr = self._ones(j, l), self._ones(j, r)
            zl, zr = l - ol, r - orr
            if u >> (self.log - 1 - j) & 1:
                cnt += zr - zl
                s += self.sums[j][zr] - self.sums[j][zl]
                l, r = self.zeros[j] + ol, self.zeros[j] + orr
            else:
                l, r = zl, zr
        return cnt, s

    def range_freq(self, l, r, lower, upper):
        # a[l:r] のうち lower 以上 upper 未満の値の個数
        if lower >= upper:
            return 0
        return self._less(l, r, upper)[0] - self._less(l, r, lower)[0]

    def range_sum(self, l, r, lower, upper):
        # a[l:r] のうち lower 以上 upper 未満の値の和
        if lower >= upper:
            return 0
        return self._less(l, r, upper)[1] - self._less(l, r, lower)[1]

    def prev_value(self, l, r, upper):
        # a[l:r] のうち upper 未満の最大値（なければ None）
        c = self._less(l, r, upper)[0]
        return None if c == 0 else self.kth_smallest(l, r, c - 1)

    def next_value(self, l, r, lower):
        # a[l:r] のうち lower 以上の最小値（なければ None）
        c = self._less(l, r, lower)[0]
        return None if c == r - l else self.kth_smallest(l, r, c)
