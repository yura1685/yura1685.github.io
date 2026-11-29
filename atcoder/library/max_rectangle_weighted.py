def max_rectangle_weighted(grid, weight, empty='.'):
    # grid の中で、すべてのマスが empty である長方形の重み weight[i][j]（0 以上）の和の最大値
    H = len(grid)
    W = len(grid[0]) if H else 0
    S = [[0] * (W + 1) for _ in range(H + 1)]  # 2 次元累積和
    for i in range(H):
        Si, Si1, wi = S[i], S[i + 1], weight[i]
        for j in range(W):
            Si1[j + 1] = Si1[j] + Si[j + 1] - Si[j] + wi[j]
    h = [0] * (W + 1)
    res = 0
    for i in range(H):
        row = grid[i]
        for j in range(W):
            h[j] = h[j] + 1 if row[j] == empty else 0
        bottom = S[i + 1]
        st = []
        for j in range(W + 1):
            x = h[j]
            while st and h[st[-1]] >= x:
                k = st.pop()
                l = st[-1] if st else -1
                if h[k]:
                    # 行 i - h[k] + 1, ..., i、列 l + 1, ..., j - 1 の長方形
                    top = S[i + 1 - h[k]]
                    s = bottom[j] - top[j] - bottom[l + 1] + top[l + 1]
                    if s > res:
                        res = s
            st.append(j)
    return res
