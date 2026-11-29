def max_rectangle_weighted(A):
    # 整数のグリッド A の中で、負の値（使えないマス、-inf など）を含まない長方形の A の和の最大値
    H = len(A)
    W = len(A[0]) if H else 0
    S = [[0] * (W + 1) for _ in range(H + 1)]  # 2 次元累積和（使えないマスは 0 として足す）
    for i in range(H):
        Si, Si1, Ai = S[i], S[i + 1], A[i]
        for j in range(W):
            Si1[j + 1] = Si1[j] + Si[j + 1] - Si[j] + (Ai[j] if Ai[j] >= 0 else 0)
    h = [0] * (W + 1)
    res = 0
    for i in range(H):
        Ai = A[i]
        for j in range(W):
            h[j] = h[j] + 1 if Ai[j] >= 0 else 0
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
