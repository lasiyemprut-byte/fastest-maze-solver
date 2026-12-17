# Plan — Fastest Python 3.13 Maze Shortest-Path Solver

## Acceptance matrix
| Requirement | Proof |
|---|---|
| main.py at repo root, Python 3.13 stdlib only, run as `python3 -P -s main.py` | inspect + run locally (3.12 here; no 3.13-only syntax) |
| Reads the only file in /input (`<id>.in`), writes /output/<id>.out; env MAKEFUN_INPUT_DIR/MAKEFUN_OUTPUT_DIR override, stdin closed | harness-style local runs with env dirs |
| File = mazes separated by one empty line; one integer answer per maze, moves S->E or -1 | public examples byte-identical |
| No wrap (row end / grid edge), no border assumption, 1xN / Nx1, S/E on edge | fuzz vs independent BFS oracle incl. wrap traps |
| Deterministic: two runs same bytes | double-run diff |
| Least CPU net of null, cap 1.9 s/test, ~320k cells/test, maze <=400k cells | interleaved timing vs reference-style BFS on practice + generated holdout |
| Repo <=1 MiB, README 3 live badges, About/homepage/topics, OSI LICENSE | gh checks after push |

## Brainstorming (algorithm options)
Reference (deque BFS + distance list): 1.75 s CPU / 10 hidden tests.
Known from brief: bidirectional level BFS padded byte grid 1.62 s;
A* heap 3.07 s (loses); bitset level BFS fast except long corridors
(timeout there, 0.97 s on the other 9); whole-grid sweeps hopeless.

Ideas ranked:
1. **Bitset BFS** (frontier as Python int bitmask, expand by 4 shifts,
   mask with open cells): per level O(cells/word) in C. Wins when the
   path length (levels) is small vs cell count: open grids, random
   walls, rooms, lattices, dense no-path.
2. **Cell BFS on padded bytearray** (mutate visited to wall, list queue,
   level loop, no bounds checks thanks to wall padding + newline walls):
   wins when levels are huge vs frontier width: perfect mazes,
   serpentine corridors. Bidirectional variant halves explored area in
   open space but adds a branch per neighbour; measure both.
3. **Adaptive hybrid**: start bitset; if levels run long while the
   frontier stays narrow (corridor signature), convert visited mask to
   a byte grid (C-level format/translate) and finish with cell BFS from
   the current frontier. Best of both, one code path decides per maze.
4. Shortcuts with C-speed scans: no walls at all -> Manhattan distance;
   S/E same row/col with clear segment -> Manhattan; 1-row/1-col direct.
5. Small mazes: cell BFS directly (bitset setup overhead not worth it).

Risks: bitset construction cost (translate + int(x,2) parse), switch
threshold tuning, frontier popcount cost per level, conversion cost.
All measured, not guessed; max 10 experiments.

## Steps (Superpowers)
1. Failing tests first (oracle fuzz + public examples + IO contract).
2. v1: optimized cell BFS. Measure vs reference-style baseline.
3. Bitset BFS + hybrid switch. Measure per category on generated
   holdout mimicking the 10 hidden test kinds + practice file.
4. Micro-optimizations only where measurements say so.
5. README/LICENSE/About, push, verify, report. No bundle/submit here.
