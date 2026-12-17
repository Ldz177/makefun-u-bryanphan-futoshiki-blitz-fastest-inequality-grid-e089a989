from os import environ, listdir

# Futoshiki solver: bitmask domains (bit v set = value v possible),
# queue propagation (singleton elimination + inequality bound trimming),
# hidden singles on dirty rows/columns, MRV branching with degree tie-break.

_CACHE = {}
_DIGITS = bytes.maketrans(bytes(range(9)), b"012345678")
_TEMPLATES = {n: b"0 " * (n - 1) + b"0" for n in range(4, 9)}


def _setup(n):
    got = _CACHE.get(n)
    if got is None:
        peers, units, unit_mask = [], [], []
        for r in range(n):
            units.append(tuple(r * n + j for j in range(n)))
        for c in range(n):
            units.append(tuple(j * n + c for j in range(n)))
        for r in range(n):
            for c in range(n):
                peers.append(tuple([r * n + j for j in range(n) if j != c] +
                                   [j * n + c for j in range(n) if j != r]))
                unit_mask.append((1 << r) | (1 << (n + c)))
        full = (1 << (n + 1)) - 2
        gt_keep = [full & ~((1 << (v + 1)) - 1) for v in range(n + 1)]
        lt_keep = [(1 << v) - 1 for v in range(n + 1)]
        got = (peers, units, unit_mask, full, gt_keep, lt_keep)
        _CACHE[n] = got
    return got


def solve(n, givens, ineq):
    """givens: list of n*n ints (0 empty). ineq: list of (a, b), a < b.
    Returns list of n*n values."""
    peers, units, unit_mask, full, gt_keep, lt_keep = _setup(n)
    nn = n * n
    gt = [[] for _ in range(nn)]  # gt[x]: cells that must exceed x
    lt = [[] for _ in range(nn)]  # lt[x]: cells that must be below x
    deg = [0] * nn
    for a, b in ineq:
        gt[a].append(b)
        lt[b].append(a)
        deg[a] += 1
        deg[b] += 1

    def propagate(dom, stack, fired):
        """Returns bitmask of rows/columns whose cells changed, -1 on
        contradiction."""
        dirty = 0
        while stack:
            x = stack.pop()
            m = dom[x]
            if m & (m - 1) == 0 and not fired[x]:
                fired[x] = 1
                for p in peers[x]:
                    pm = dom[p]
                    if pm & m:
                        pm &= ~m
                        if not pm:
                            return -1
                        dom[p] = pm
                        dirty |= unit_mask[p]
                        stack.append(p)
            if gt[x]:
                keep = gt_keep[(m & -m).bit_length() - 1]
                for other in gt[x]:
                    om = dom[other]
                    nm = om & keep
                    if nm != om:
                        if not nm:
                            return -1
                        dom[other] = nm
                        dirty |= unit_mask[other]
                        stack.append(other)
            if lt[x]:
                keep = lt_keep[m.bit_length() - 1]
                for other in lt[x]:
                    om = dom[other]
                    nm = om & keep
                    if nm != om:
                        if not nm:
                            return -1
                        dom[other] = nm
                        dirty |= unit_mask[other]
                        stack.append(other)
        return dirty

    def strengthen(dom, fired, dirty):
        """Hidden singles on dirty rows/columns, to a fixed point."""
        while dirty:
            stack = []
            d = dirty
            dirty = 0
            ui = 0
            while d:
                if d & 1:
                    unit = units[ui]
                    once = twice = assigned = 0
                    for i in unit:
                        m = dom[i]
                        twice |= once & m
                        once |= m
                        if m & (m - 1) == 0:
                            assigned |= m
                    if once != full:
                        return False
                    todo = once & ~twice & ~assigned
                    if todo:
                        for i in unit:
                            hit = dom[i] & todo
                            if hit and dom[i] != hit:
                                if hit & (hit - 1):
                                    return False
                                dom[i] = hit
                                stack.append(i)
                                dirty |= unit_mask[i]
                d >>= 1
                ui += 1
            if stack:
                pd = propagate(dom, stack, fired)
                if pd < 0:
                    return False
                dirty |= pd
        return True

    def search(dom, fired):
        best, best_cnt, best_mask, best_deg = -1, 99, 0, -1
        for i, m in enumerate(dom):
            c = m.bit_count()
            if 1 < c < best_cnt or (c == best_cnt and deg[i] > best_deg):
                best, best_cnt, best_mask, best_deg = i, c, m, deg[i]
        if best < 0:
            return dom
        m = best_mask
        while m:
            bit = m & -m
            m ^= bit
            child = dom[:]
            child[best] = bit
            fa = bytearray(fired)
            fa[best] = 0
            d = propagate(child, [best], fa)
            if d >= 0 and strengthen(child, fa, d | unit_mask[best]):
                got = search(child, fa)
                if got is not None:
                    return got
        return None

    dom0 = [full] * nn
    stack0 = []
    for i, v in enumerate(givens):
        if v:
            dom0[i] = 1 << v
            stack0.append(i)
    for a, b in ineq:
        stack0.append(a)
        stack0.append(b)
    fired0 = bytearray(nn)
    if propagate(dom0, stack0, fired0) < 0:
        return [0] * nn  # never happens on valid inputs
    if not strengthen(dom0, fired0, (1 << (2 * n)) - 1):
        return [0] * nn
    solved = search(dom0, fired0)
    return [m.bit_length() - 1 for m in solved]


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = [f for f in listdir(in_dir) if f.endswith(".in")][0]
    with open(in_dir + "/" + name, "rb") as fh:
        nums = list(map(int, fh.read().split()))
    rows = []
    idx = 1
    for _ in range(nums[0]):
        n = nums[idx]
        k = nums[idx + 1]
        idx += 2
        nn = n * n
        givens = nums[idx:idx + nn]
        idx += nn
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[idx:idx + 4]
            idx += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        vals = solve(n, givens, ineq)
        template = _TEMPLATES[n]
        for r in range(n):
            row = bytearray(template)
            row[::2] = bytes(vals[r * n:(r + 1) * n]).translate(_DIGITS)
            rows.append(bytes(row))
    with open(out_dir + "/" + name[:-3] + ".out", "wb") as fh:
        fh.write(b"\n".join(rows) + b"\n")


main()
