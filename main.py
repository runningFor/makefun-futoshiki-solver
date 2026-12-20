import sys, os

def read_input():
    data = sys.stdin.read()
    if data.strip():
        return data, None
    try:
        for name in os.listdir('/input'):
            if name.endswith('.in'):
                with open('/input/' + name, encoding='utf-8') as f:
                    return f.read(), '/output/' + name[:-3] + '.out'
    except OSError:
        pass
    return data, None

def solve(n, grid, less, greater):
    # less[i]: cells that must be > cell i ; greater[i]: cells that must be < cell i
    row_mask = [0] * n
    col_mask = [0] * n
    empties = []
    for r in range(n):
        for c in range(n):
            v = grid[r * n + c]
            if v:
                bit = 1 << v
                row_mask[r] |= bit
                col_mask[c] |= bit
            else:
                empties.append(r * n + c)
    full = (1 << (n + 1)) - 2  # bits 1..n

    sys.setrecursionlimit(10000)

    def candidates(i):
        r, c = divmod(i, n)
        mask = full & ~row_mask[r] & ~col_mask[c]
        lo, hi = 1, n
        for j in less[i]:       # grid[i] < grid[j]
            v = grid[j]
            if v:
                if v - 1 < hi: hi = v - 1
            elif hi > n - 1:
                hi = n - 1
        for j in greater[i]:    # grid[i] > grid[j]
            v = grid[j]
            if v:
                if v + 1 > lo: lo = v + 1
            elif lo < 2:
                lo = 2
        if lo > hi:
            return 0
        return mask & (((1 << (hi + 1)) - 1) ^ ((1 << lo) - 1))

    def dfs(k):
        if k == len(empties):
            return True
        # MRV: pick remaining empty with fewest candidates
        best, best_mask, best_cnt = -1, 0, 99
        for idx in range(k, len(empties)):
            i = empties[idx]
            m = candidates(i)
            cnt = m.bit_count()
            if cnt == 0:
                return False
            if cnt < best_cnt:
                best, best_mask, best_cnt = idx, m, cnt
                if cnt == 1:
                    break
        empties[k], empties[best] = empties[best], empties[k]
        i = empties[k]
        r, c = divmod(i, n)
        m = best_mask
        while m:
            bit = m & -m
            m ^= bit
            v = bit.bit_length() - 1
            grid[i] = v
            row_mask[r] |= bit
            col_mask[c] |= bit
            if dfs(k + 1):
                return True
            row_mask[r] &= ~bit
            col_mask[c] &= ~bit
            grid[i] = 0
        empties[k], empties[best] = empties[best], empties[k]
        return False

    dfs(0)
    return grid

def main():
    data, out_path = read_input()
    nums = list(map(int, data.split()))
    if not nums:
        return
    pos = 0
    t = nums[pos]; pos += 1
    out_lines = []
    for _ in range(t):
        n, k = nums[pos], nums[pos + 1]; pos += 2
        grid = nums[pos:pos + n * n]; pos += n * n
        less = [[] for _ in range(n * n)]
        greater = [[] for _ in range(n * n)]
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]; pos += 4
            a, b = r1 * n + c1, r2 * n + c2  # grid[a] < grid[b]
            less[a].append(b)
            greater[b].append(a)
        g = solve(n, grid, less, greater)
        for r in range(n):
            out_lines.append(' '.join(map(str, g[r * n:(r + 1) * n])))
    text = '\n'.join(out_lines) + '\n'
    if out_path:
        os.makedirs('/output', exist_ok=True)
        with open(out_path, 'w') as f:
            f.write(text)
    else:
        sys.stdout.write(text)

if __name__ == '__main__':
    main()
