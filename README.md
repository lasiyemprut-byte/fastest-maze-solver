# fastest-maze-solver

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/lasiyemprut-byte/fastest-maze-solver/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/lasiyemprut-byte/fastest-maze-solver/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

A Python 3.13 maze shortest-path solver built for least CPU time. It routes each maze to one of three search engines by cheap sampled features: a bitset BFS (frontier as a Python int bitmask, expanded by shifts) for open grids, random walls, rooms and lattices, with an adaptive mid-flight switch to a cell search when the frontier stays narrow; a deque BFS on a padded byte grid with a corridor walk for serpentines; and a bidirectional BFS expanding the smaller frontier for perfect and looped corridor mazes. A wall-free maze is answered directly with the Manhattan distance.

## Run it

```sh
python3 -P -s main.py
```

The program reads the single `.in` file from `/input` (or `$MAKEFUN_INPUT_DIR`) and writes one answer per maze to the matching `.out` file in `/output` (or `$MAKEFUN_OUTPUT_DIR`): the number of moves in a shortest S-to-E path, or -1 when E is unreachable. Mazes in the file are separated by one empty line.

Tests and benchmarks live in `tests/` (`python3 tests/test_solver.py`, `python3 tests/bench.py`); the design notes are in `PLAN.md`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
