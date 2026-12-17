"""Fastest maze shortest-path solver.

Reads the single .in file from the input directory (MAKEFUN_INPUT_DIR or
/input), writes one answer per maze to the matching .out file in the
output directory (MAKEFUN_OUTPUT_DIR or /output). Mazes in the file are
separated by one empty line; each answer is the number of moves in a
shortest S->E path, or -1 when E is unreachable.

Three search engines, routed per maze by cheap sampled features:
- bitset BFS: frontier as a Python int bitmask, expanded by shifts.
  Wins when the path is short relative to the grid (open grids, random
  walls, rooms, lattices). If the frontier stays narrow for many levels
  (corridor signature) it converts to the cell search mid-flight.
- deque BFS on a padded byte grid: wins on long corridors/serpentines.
- bidirectional BFS expanding the smaller frontier: wins on perfect /
  looped corridor mazes where both ends meet in the middle.
"""
import os
from collections import deque

# '.'/'S'/'E' -> '1', everything else -> '0', for int(bits, 2) masks.
_BITS = bytes(49 if c in b'.SE' else 48 for c in range(256))
# '1' -> '.', '0' -> '#', for turning a remaining-cells mask back to a grid.
_GRID = bytes.maketrans(b'10', b'.#')


def _cell_bfs(grid, stride, front, goal, dist):
    """Deque BFS on a padded byte grid. Open cells are 46 ('.'); visited
    cells are overwritten with 35 ('#'). `front` holds the cells at
    distance `dist` from S; goal is recognised by index on discovery."""
    if len(front) == 1:
        # Walk a lone corridor without queue overhead until it branches,
        # ends, or reaches the goal (serpentine mazes are all corridor).
        p = front[0]
        while True:
            count = 0
            last = -1
            n = p - 1
            if grid[n] == 46:
                if n == goal:
                    return dist + 1
                count += 1
                last = n
            n = p + 1
            if grid[n] == 46:
                if n == goal:
                    return dist + 1
                count += 1
                last = n
            n = p - stride
            if grid[n] == 46:
                if n == goal:
                    return dist + 1
                count += 1
                last = n
            n = p + stride
            if grid[n] == 46:
                if n == goal:
                    return dist + 1
                count += 1
                last = n
            if count == 0:
                return -1
            if count > 1:
                front = []
                for n in (p - 1, p + 1, p - stride, p + stride):
                    if grid[n] == 46:
                        grid[n] = 35
                        front.append(n)
                dist += 1
                break
            p = last
            grid[p] = 35
            dist += 1
    queue = deque(front)
    queue.append(-1)  # level sentinel
    append = queue.append
    popleft = queue.popleft
    while True:
        p = popleft()
        if p < 0:
            if not queue:
                return -1
            dist += 1
            append(-1)
            continue
        n = p - 1
        if grid[n] == 46:
            if n == goal:
                return dist + 1
            grid[n] = 35
            append(n)
        n = p + 1
        if grid[n] == 46:
            if n == goal:
                return dist + 1
            grid[n] = 35
            append(n)
        n = p - stride
        if grid[n] == 46:
            if n == goal:
                return dist + 1
            grid[n] = 35
            append(n)
        n = p + stride
        if grid[n] == 46:
            if n == goal:
                return dist + 1
            grid[n] = 35
            append(n)


def _padded(data, stride, start, goal):
    """Byte grid with a wall row above and below. The newline bytes in
    the maze act as walls too, so neighbour checks need no bounds tests
    and can never wrap around a row end or the grid edge."""
    grid = bytearray(b'#' * stride + data + b'#' * stride)
    grid[start + stride] = 35
    grid[goal + stride] = 46
    return grid


def _deque_solve(data, stride, start, goal):
    grid = _padded(data, stride, start, goal)
    return _cell_bfs(grid, stride, [start + stride], goal + stride, 0)


def _bidir_solve(data, stride, start, goal):
    grid = bytearray(b'#' * stride + data + b'#' * stride)
    start += stride
    goal += stride
    grid[start] = 1
    grid[goal] = 2
    front_a, front_b = [start], [goal]
    dist_a = dist_b = 0
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            dist_a += 1
            nxt = []
            append = nxt.append
            for p in front_a:
                n = p - 1
                v = grid[n]
                if v == 46:
                    grid[n] = 1
                    append(n)
                elif v == 2:
                    return dist_a + dist_b
                n = p + 1
                v = grid[n]
                if v == 46:
                    grid[n] = 1
                    append(n)
                elif v == 2:
                    return dist_a + dist_b
                n = p - stride
                v = grid[n]
                if v == 46:
                    grid[n] = 1
                    append(n)
                elif v == 2:
                    return dist_a + dist_b
                n = p + stride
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
                n = p - 1
                v = grid[n]
                if v == 46:
                    grid[n] = 2
                    append(n)
                elif v == 1:
                    return dist_a + dist_b
                n = p + 1
                v = grid[n]
                if v == 46:
                    grid[n] = 2
                    append(n)
                elif v == 1:
                    return dist_a + dist_b
                n = p - stride
                v = grid[n]
                if v == 46:
                    grid[n] = 2
                    append(n)
                elif v == 1:
                    return dist_a + dist_b
                n = p + stride
                v = grid[n]
                if v == 46:
                    grid[n] = 2
                    append(n)
                elif v == 1:
                    return dist_a + dist_b
            front_b = nxt
    return -1


def _bitset_solve(data, stride, start, goal):
    n = len(data)
    open_mask = int(data.translate(_BITS), 2)
    frontier = 1 << (n - 1 - start)
    target = 1 << (n - 1 - goal)
    remaining = open_mask ^ frontier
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
        if dist & 63 == 0 and frontier.bit_count() <= (4 if dist < 512 else 16):
            # Narrow frontier for many levels: a corridor. Convert the
            # remaining-cells mask back to a byte grid (C-speed format +
            # translate) and finish with the cell search from here.
            cells = format(remaining, 'b').zfill(n).encode().translate(_GRID)
            grid = bytearray(b'#' * stride + cells + b'#' * stride)
            front = []
            f = frontier
            while f:
                lsb = f & -f
                front.append(n - lsb.bit_length() + stride)
                f ^= lsb
            return _cell_bfs(grid, stride, front, goal + stride, dist)


def _sample(data, stride):
    """Sampled (open fraction, mean open degree, straight-corridor
    fraction) from 128 spread-out cells."""
    n = len(data)
    step = (n // 128) | 1
    open_count = 0
    degree_sum = 0
    straight = 0
    for i in range(128):
        p = (i * step + step // 2) % n
        if data[p] != 46:
            continue
        open_count += 1
        left = p > 0 and data[p - 1] != 35 and data[p - 1] != 10
        right = p + 1 < n and data[p + 1] != 35 and data[p + 1] != 10
        up = p >= stride and data[p - stride] != 35
        down = p + stride < n and data[p + stride] != 35
        degree_sum += left + right + up + down
        if (left and right and not up and not down) or \
                (up and down and not left and not right):
            straight += 1
    if not open_count:
        return 0.0, 0.0, 0.0
    return open_count / 128, degree_sum / open_count, straight / open_count


def solve_maze(data):
    """Shortest path length for one maze given as raw bytes (rows joined
    by b'\\n', no trailing newline)."""
    width = data.find(b'\n')
    if width < 0:
        width = len(data)
    stride = width + 1
    start = data.find(b'S')
    goal = data.find(b'E')
    if len(data) >= 4000:
        open_frac, mean_degree, straight = _sample(data, stride)
        if open_frac > 0.98 and b'#' not in data:
            # No walls at all: the answer is the Manhattan distance.
            sr, sc = divmod(start, stride)
            gr, gc = divmod(goal, stride)
            return abs(sr - gr) + abs(sc - gc)
        if mean_degree <= 2.45 and open_frac < 0.62:
            # Perfect / looped / dense corridor family.
            if straight > 0.9:
                return _deque_solve(data, stride, start, goal)
            return _bidir_solve(data, stride, start, goal)
        if open_frac < 0.58 and mean_degree > 2.9:
            # Wide serpentine corridors between wall bands.
            return _deque_solve(data, stride, start, goal)
    return _bitset_solve(data, stride, start, goal)


def solve(data):
    if data.endswith(b'\n'):
        data = data[:-1]
    return [solve_maze(maze) for maze in data.split(b'\n\n')]


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), 'rb') as f:
        data = f.read()
    answers = solve(data)
    out_name = name[:-3] + '.out' if name.endswith('.in') else name + '.out'
    with open(os.path.join(out_dir, out_name), 'wb') as f:
        f.write(('\n'.join(map(str, answers)) + '\n').encode())


if __name__ == '__main__':
    main()
