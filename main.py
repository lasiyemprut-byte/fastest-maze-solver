"""Fastest maze shortest-path solver.

Reads the single .in file from the input directory (MAKEFUN_INPUT_DIR or
/input), writes one answer per maze to the matching .out file in the
output directory (MAKEFUN_OUTPUT_DIR or /output). Mazes in the file are
separated by one empty line; each answer is the number of moves in a
shortest S->E path, or -1 when E is unreachable.
"""
import os


def solve_maze(data):
    """Shortest path length for one maze given as raw bytes (rows joined
    by b'\\n', no trailing newline)."""
    width = data.find(b'\n')
    if width < 0:
        width = len(data)
    stride = width + 1
    start = data.find(b'S')
    goal = data.find(b'E')
    # Pad with a wall row above and below. The newline bytes inside the
    # maze act as walls too, so no neighbour check needs bounds tests:
    # left/right can never wrap past a newline or the padding, and
    # up/down from the edge rows land in the padding.
    grid = bytearray(b'#' * stride + data + b'#' * stride)
    start += stride
    goal += stride
    grid[start] = 35   # '#': visited
    grid[goal] = 46    # '.': open, recognised by index when discovered
    queue = [start]
    append = queue.append
    head = 0
    dist = 0
    while head < len(queue):
        dist += 1
        end = len(queue)
        for i in range(head, end):
            p = queue[i]
            n = p - 1
            if grid[n] == 46:
                if n == goal:
                    return dist
                grid[n] = 35
                append(n)
            n = p + 1
            if grid[n] == 46:
                if n == goal:
                    return dist
                grid[n] = 35
                append(n)
            n = p - stride
            if grid[n] == 46:
                if n == goal:
                    return dist
                grid[n] = 35
                append(n)
            n = p + stride
            if grid[n] == 46:
                if n == goal:
                    return dist
                grid[n] = 35
                append(n)
        head = end
    return -1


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
