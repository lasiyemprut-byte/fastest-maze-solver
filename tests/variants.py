"""Algorithm variants for experiments; not shipped in main.py."""
TABLE = bytes(49 if c in b'.SE' else 48 for c in range(256))


def bitset(data):
    width = data.find(b'\n')
    if width < 0:
        width = len(data)
    stride = width + 1
    n = len(data)
    open_mask = int(data.translate(TABLE), 2)
    start = 1 << (n - 1 - data.find(b'S'))
    target = 1 << (n - 1 - data.find(b'E'))
    remaining = open_mask ^ start
    frontier = start
    dist = 0
    while True:
        dist += 1
        frontier = ((frontier << 1) | (frontier >> 1) |
                    (frontier << stride) | (frontier >> stride)) & remaining
        if frontier & target:
            return dist
        if not frontier:
            return -1
        remaining ^= frontier


def bidir(data):
    width = data.find(b'\n')
    if width < 0:
        width = len(data)
    stride = width + 1
    start, goal = data.find(b'S'), data.find(b'E')
    grid = bytearray(b'#' * stride + data + b'#' * stride)
    start += stride
    goal += stride
    grid[start] = 1
    grid[goal] = 2
    front_a, front_b = [start], [goal]
    dist_a = dist_b = 0
    while front_a and front_b:
        # expand the smaller frontier one level
        if len(front_a) <= len(front_b):
            dist_a += 1
            nxt = []
            append = nxt.append
            for p in front_a:
                for n in (p - 1, p + 1, p - stride, p + stride):
                    v = grid[n]
                    if v == 46:
                        grid[n] = 1
                        append(n)
                    elif v == 2:
                        return dist_a + dist_b
            front_a = nxt
        else:
            dist_b += 1
            nxt = []
            append = nxt.append
            for p in front_b:
                for n in (p - 1, p + 1, p - stride, p + stride):
                    v = grid[n]
                    if v == 46:
                        grid[n] = 2
                        append(n)
                    elif v == 1:
                        return dist_a + dist_b
            front_b = nxt
    return -1
