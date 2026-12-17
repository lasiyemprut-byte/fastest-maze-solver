"""Correctness tests: run main.py the way the grader does (env dirs,
stdin closed) and compare against an independent oracle."""
import os
import random
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_solver(data: bytes) -> bytes:
    with tempfile.TemporaryDirectory() as td:
        inp, out = os.path.join(td, 'in'), os.path.join(td, 'out')
        os.mkdir(inp)
        os.mkdir(out)
        with open(os.path.join(inp, 'case.in'), 'wb') as f:
            f.write(data)
        env = dict(os.environ, MAKEFUN_INPUT_DIR=inp, MAKEFUN_OUTPUT_DIR=out)
        subprocess.run([sys.executable, '-P', '-s',
                        os.path.join(ROOT, 'main.py')],
                       env=env, stdin=subprocess.DEVNULL, check=True,
                       timeout=30)
        with open(os.path.join(out, 'case.out'), 'rb') as f:
            return f.read()


def check(mazes):
    expected = ''.join(f'{gen.oracle(m)}\n' for m in mazes).encode()
    got = run_solver(gen.encode(mazes))
    assert got == expected, f'\nexpected {expected!r}\ngot      {got!r}\n{mazes}'


def test_edges():
    cases = [
        ['SE'], ['S', 'E'], ['S.', '.E'], ['S#', '#E'],
        ['..S', 'E..'],            # wrap trap: row end -> next row start
        ['S..', '###', 'E..'],     # wrap trap: top -> bottom
        ['S#E'], ['E', '.', '#', 'S'],
        ['S' + '.' * 28 + 'E'],
        ['#####', '#S#.#', '#.#.#', '#...#', '###E#'],
        ['.....', '.###.', '.#E#.', '.#.#.', '.....', '..S..'],
        ['S....', '.....', '.....', '....E'],
        ['S'],  # invalid per spec (needs E too); not used
    ]
    check(cases[:-1])
    check([cases[0]])  # single maze file


def test_fuzz_small():
    rng = random.Random(1234)
    mazes = []
    for _ in range(300):
        rows, cols = rng.randint(1, 14), rng.randint(1, 14)
        if rows * cols < 2:
            cols = 2
        kind = rng.choice(list(gen.CATEGORIES))
        try:
            mazes.append(gen.CATEGORIES[kind](rows, cols, rng))
        except Exception:
            mazes.append(gen.random_walls(rows, cols, 0.3, rng))
    # batch in files of 50 like a real test
    for i in range(0, len(mazes), 50):
        check(mazes[i:i + 50])


def test_fuzz_medium():
    rng = random.Random(99)
    for kind in gen.CATEGORIES:
        mazes = [gen.CATEGORIES[kind](rng.randint(30, 90),
                                      rng.randint(30, 90), rng)
                 for _ in range(4)]
        check(mazes)


def test_deterministic():
    mazes = gen.holdout_file(seed=3)
    data = gen.encode(mazes)
    assert run_solver(data) == run_solver(data)


if __name__ == '__main__':
    test_edges()
    print('edges ok')
    test_fuzz_small()
    print('fuzz small ok')
    test_fuzz_medium()
    print('fuzz medium ok')
    test_deterministic()
    print('deterministic ok')
