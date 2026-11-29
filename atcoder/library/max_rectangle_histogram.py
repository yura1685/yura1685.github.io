def max_rectangle_histogram(h):
    # 高さ h[i]（幅 1）の棒を並べたヒストグラムに含まれる長方形の面積の最大値
    n = len(h)
    res = 0
    st = []  # 高さが単調増加になるように添字を持つ
    for i in range(n + 1):
        x = h[i] if i < n else 0
        while st and h[st[-1]] >= x:
            j = st.pop()
            l = st[-1] if st else -1
            # h[j] を高さとする長方形は列 l + 1, ..., i - 1 まで伸ばせる
            res = max(res, h[j] * (i - l - 1))
        st.append(i)
    return res
