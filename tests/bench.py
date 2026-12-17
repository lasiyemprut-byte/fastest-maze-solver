"""Interleaved timing: candidate solvers vs a reference-style BFS.

Reference style (from the brief): rows joined into one string, deque of
cell numbers, list of distances, stop when E leaves the queue.
Usage: python3 tests/bench.py [rounds]
"""
import os
import statistics
import sys
import time
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gen
import main as solver


def reference(data):
    if data.endswith(b'\n'):
        data = data[:-1]
    out = []
    for maze in data.split(b'\n\n'):
        rows = maze.decode().split('\n')
        cols = len(rows[0])
        flat = ''.join(rows)
        start, goal = flat.index('S'), flat.index('E')
        dist = [-1] * len(flat)
        dist[start] = 0
        q = deque([start])
        ans = -1
        while q:
            p = q.popleft()
            if p == goal:
                ans = dist[p]
                break
            r, c = divmod(p, cols)
            for n in (p - cols if r else -1, p + cols if r < len(rows) - 1 else -1,
                      p - 1 if c else -1, p + 1 if c < cols - 1 else -1):
                if n >= 0 and flat[n] != '#' and dist[n] < 0:
                    dist[n] = dist[p] + 1
                    q.append(n)
        out.append(ans)
    return out


def datasets():
    kit = os.path.expanduser(
        '~/workspace/makefun/fastest-maze/'
        'u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447-kit')
    sets = {}
    with open(os.path.join(kit, 'examples/input/p1-practice.in'), 'rb') as f:
        sets['practice'] = f.read()
    sets['holdout'] = gen.encode(gen.holdout_file(seed=7))
    sets['holdout2'] = gen.encode(gen.holdout_file(seed=21))
    import random
    rng = random.Random(5)
    for kind in ('perfect', 'serpentine', 'open', 'random37', 'looped',
                 'lattice', 'rooms', 'dense55'):
        sets[kind] = gen.encode([gen.CATEGORIES[kind](400, 400, rng)])
    return sets


def main():
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    for name, data in datasets().items():
        ref_ans = reference(data)
        got_ans = solver.solve(data)
        assert got_ans == ref_ans, (name, got_ans, ref_ans)
        times = {'ref': [], 'ours': []}
        for _ in range(rounds):  # interleaved to cancel machine drift
            for key, fn in (('ref', reference), ('ours', solver.solve)):
                t0 = time.process_time()
                fn(data)
                times[key].append(time.process_time() - t0)
        ref = statistics.median(times['ref'])
        ours = statistics.median(times['ours'])
        print(f'{name:12s} cells={len(data):7d} ref={ref*1000:8.1f}ms '
              f'ours={ours*1000:8.1f}ms ratio={ours/ref:.3f} ans={got_ans}')


if __name__ == '__main__':
    main()
