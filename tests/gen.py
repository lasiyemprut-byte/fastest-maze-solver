"""Maze generators mimicking the hidden-test categories, plus an oracle.

Used only by tests/benchmarks; main.py never imports this.
"""
import random
from collections import deque


def oracle(maze):
    """Independent plain BFS on (row, col) pairs. maze: list of str."""
    rows, cols = len(maze), len(maze[0])
    start = goal = None
    for r, line in enumerate(maze):
        for c, ch in enumerate(line):
            if ch == 'S':
                start = (r, c)
            elif ch == 'E':
                goal = (r, c)
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        d = dist[(r, c)]
        if (r, c) == goal:
            return d
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < rows and 0 <= nc < cols and maze[nr][nc] != '#' \
                    and (nr, nc) not in dist:
                dist[(nr, nc)] = d + 1
                q.append((nr, nc))
    return -1


def _place(grid, rng, far=True):
    rows, cols = len(grid), len(grid[0])
    open_cells = [(r, c) for r in range(rows) for c in range(cols)
                  if grid[r][c] == '.']
    while len(open_cells) < 2:  # carve cells so S and E both fit
        r, c = rng.randrange(rows), rng.randrange(cols)
        if grid[r][c] == '#':
            grid[r][c] = '.'
            open_cells.append((r, c))
    if far:
        s = min(open_cells, key=lambda p: p[0] + p[1])
        e = max(open_cells, key=lambda p: p[0] + p[1])
        if s == e:
            e = open_cells[-1]
    else:
        s, e = rng.sample(open_cells, 2)
    grid[s[0]][s[1]] = 'S'
    grid[e[0]][e[1]] = 'E'
    return [''.join(row) for row in grid]


def random_walls(rows, cols, wall_p, rng, border=False):
    g = [['#' if rng.random() < wall_p else '.' for _ in range(cols)]
         for _ in range(rows)]
    if border:
        for c in range(cols):
            g[0][c] = g[-1][c] = '#'
        for r in range(rows):
            g[r][0] = g[r][-1] = '#'
    return _place(g, rng)


def open_grid(rows, cols, rng):
    return _place([['.'] * cols for _ in range(rows)], rng)


def lattice(rows, cols, rng, extra=0.0):
    g = [['#' if (r % 2 and c % 2) or rng.random() < extra else '.'
          for c in range(cols)] for r in range(rows)]
    return _place(g, rng)


def perfect(rows, cols, rng, open_p=0.0, border=True):
    """Perfect maze on odd grid; open_p>0 knocks extra walls (loops)."""
    if rows < 3 or cols < 3:
        return random_walls(rows, cols, 0.3, rng)
    if rows % 2 == 0:
        rows -= 1
    if cols % 2 == 0:
        cols -= 1
    g = [['#'] * cols for _ in range(rows)]
    stack = [(1, 1)]
    g[1][1] = '.'
    while stack:
        r, c = stack[-1]
        nxt = [(r + dr, c + dc) for dr, dc in
               ((-2, 0), (2, 0), (0, -2), (0, 2))
               if 0 < r + dr < rows and 0 < c + dc < cols
               and g[r + dr][c + dc] == '#']
        if not nxt:
            stack.pop()
            continue
        nr, nc = rng.choice(nxt)
        g[(r + nr) // 2][(c + nc) // 2] = '.'
        g[nr][nc] = '.'
        stack.append((nr, nc))
    if open_p:
        for r in range(1, rows - 1):
            for c in range(1, cols - 1):
                if g[r][c] == '#' and rng.random() < open_p:
                    g[r][c] = '.'
    if not border and rows >= 5 and cols >= 5:  # shave the outer wall ring
        g = [row[1:-1] for row in g[1:-1]]
    return _place(g, rng)


def serpentine(rows, cols, rng, width=1):
    g = [['#'] * cols for _ in range(rows)]
    r = 0
    left_to_right = True
    while r < rows:
        for rr in range(r, min(r + width, rows)):
            for c in range(cols):
                g[rr][c] = '.'
        nr = r + width
        if nr < rows:
            gap = cols - 1 if left_to_right else 0
            for rr in range(nr, min(nr + width, rows)):
                g[rr][gap] = '.'
            left_to_right = not left_to_right
        r += 2 * width
    return _place(g, rng)


def rooms(rows, cols, rng, room=12):
    g = [['.'] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if (r % room == room - 1 and r != rows - 1) or \
               (c % room == room - 1 and c != cols - 1):
                g[r][c] = '#'
    # doors: 1-3 per wall segment
    for r in range(room - 1, rows - 1, room):
        for c0 in range(0, cols, room):
            for _ in range(rng.randint(1, 3)):
                g[r][min(cols - 1, c0 + rng.randrange(room))] = '.'
    for c in range(room - 1, cols - 1, room):
        for r0 in range(0, rows, room):
            for _ in range(rng.randint(1, 3)):
                g[min(rows - 1, r0 + rng.randrange(room))][c] = '.'
    return _place(g, rng)


def wall_line(rows, cols, rng, gap=True):
    g = [['.'] * cols for _ in range(rows)]
    mid = cols // 2
    for r in range(rows):
        g[r][mid] = '#'
    if gap:
        g[rng.randrange(rows)][mid] = '.'
    g[0][0] = 'S'
    g[-1][-1] = 'E'
    return [''.join(row) for row in g]


def diagonal(rows, cols, rng):
    g = [['.'] * cols for _ in range(rows)]
    for i in range(min(rows, cols)):
        g[i][i] = '#'
    g[0][cols - 1] = 'S'
    g[rows - 1][0] = 'E'
    return [''.join(row) for row in g]


CATEGORIES = {
    'random12': lambda r, c, rng: random_walls(r, c, 0.12, rng),
    'random25': lambda r, c, rng: random_walls(r, c, 0.25, rng),
    'random37': lambda r, c, rng: random_walls(r, c, 0.37, rng),
    'dense55': lambda r, c, rng: random_walls(r, c, 0.55, rng),
    'open': open_grid,
    'open2': lambda r, c, rng: random_walls(r, c, 0.02, rng),
    'lattice': lattice,
    'perfect': perfect,
    'perfect_noborder': lambda r, c, rng: perfect(r, c, rng, border=False),
    'looped': lambda r, c, rng: perfect(r, c, rng, open_p=0.15),
    'serpentine': serpentine,
    'serpentine3': lambda r, c, rng: serpentine(r, c, rng, width=3),
    'rooms': rooms,
    'wall_line_gap': wall_line,
    'wall_line': lambda r, c, rng: wall_line(r, c, rng, gap=False),
    'diagonal': diagonal,
}


def holdout_file(seed=7):
    """One file of mixed mazes, ~320k cells like a hidden test."""
    rng = random.Random(seed)
    specs = [
        ('perfect', 401, 401), ('random37', 300, 300),
        ('open2', 250, 250), ('serpentine', 200, 400),
        ('looped', 301, 301), ('lattice', 200, 200),
    ]
    mazes = [CATEGORIES[k](r, c, rng) for k, r, c in specs]
    return mazes


def encode(mazes):
    return ('\n\n'.join('\n'.join(m) for m in mazes) + '\n').encode()
