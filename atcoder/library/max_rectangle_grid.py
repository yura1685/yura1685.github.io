def max_rectangle_grid(grid, empty='.'):
    # grid の中で、すべてのマスが empty である長方形の面積の最大値
    H = len(grid)
    W = len(grid[0]) if H else 0
    h = [0] * (W + 1)  # h[j] = 今の行から上に続く空きマスの個数（h[W] = 0 は番兵）
    res = 0
    for i in range(H):
        row = grid[i]
        for j in range(W):
            h[j] = h[j] + 1 if row[j] == empty else 0
        # 今の行を底辺とするヒストグラムで最大の長方形を求める
        st = []
        for j in range(W + 1):
            x = h[j]
            while st and h[st[-1]] >= x:
                k = st.pop()
                l = st[-1] if st else -1
                res = max(res, h[k] * (j - l - 1))
            st.append(j)
    return res
