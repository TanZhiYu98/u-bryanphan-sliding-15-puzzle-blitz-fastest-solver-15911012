# Blitz15 — exact A* over three blank-aware 5-tile pattern tables + mirror reading (15 tiles, 3×5 partition, 7/7 kit exact)

[![make.fun](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/TanZhiYu98/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/TanZhiYu98/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Run `python3.13 -P -s main.py` with the standard library. Each `<id>.in` in
`MAKEFUN_INPUT_DIR` (default `/input`) contains consecutive row-major boards
of 16 integers with zero for the blank. Each corresponding `<id>.out` in
`MAKEFUN_OUTPUT_DIR` (default `/output`) gets one exact move count per line.

## Why the answer is optimal

Each slide moves a tile in exactly one group. A table bounds the number of
slides charged to its group, so the three values add to a lower bound.
Transposing the cells and renaming each tile by its transposed home cell
preserves the goal and every legal slide. The larger of the two sums is
therefore safe. A slide changes only one group per reading, so the solver
updates the two sums incrementally.

Minimizing over blank positions can make the bound inconsistent. A* reopens
any board reached in fewer moves and skips stale heap entries. Until a goal
is found, the frontier contains a prefix of an optimal path at its true cost.
Thus the minimum priority cost `g + h` never exceeds the optimum. Every
unsolved board has at least one misplaced tile, so `h >= 1`. When a slide
reaches the goal, its length `g + 1` is at most that priority cost and must
be optimal. The solved input returns zero directly. There are no guesses,
search cutoffs or stored answers.

## Rebuilding table.txt

Process the groups in this order, preserving the tile order within each group.

| Tiles | Valid placements | Maximum |
| --- | ---: | ---: |
| 1, 2, 3, 4, 6 | 524,160 | 23 |
| 5, 9, 10, 13, 14 | 524,160 | 22 |
| 7, 8, 11, 12, 15 | 524,160 | 22 |

1. Number cells 0 through 15 in reading order. Pack the five cell numbers
   into a 20-bit index, first tile in the lowest four bits. Append the blank
   as four new low bits for the search. Initialize all distances to 255.
2. Start a 0–1 BFS at distance zero with each tile at its number minus one
   and blank at 15. For each orthogonal neighbor, swap it with the blank.
   A tracked tile costs one, all others cost zero. On improvement, queue
   zero-cost moves at the front and unit-cost moves at the back.
3. For each index in ascending order, emit the smallest distance over all
   16 blank positions as one byte. Overlapping placements stay at 255.
   Compress the 1,048,576 bytes with zlib level 9, encode in standard base64
   and append one LF. Concatenate the three lines.

The shipped file has SHA-256
`ac82a4057d273cd8a9349f9baf9b957dc07f9a2455fead48ae0707a9e8d3097a`.

## Local checks

All 73 answers across seven files matched the kit byte for byte on two runs.
An independent BFS through depth 14 agreed on 500 distinct random-walk
boards and the solved board. Both readings stayed within the exact distances
on all 60 practice boards.

Median wall seconds over three runs per file on Python 3.13.18, including
startup and unpacking. Each run was paired with an empty Python command.
Expansions count non-stale boards whose neighbors were examined.

| File | Empty | Full sums (v1) | Incremental (v2) | Expansions (v2) |
| --- | ---: | ---: | ---: | ---: |
| p1-practice | 0.018 | 0.416 | 0.390 | 75,167 |
| p2-practice | 0.018 | 0.314 | 0.275 | 53,139 |
| p3-practice | 0.019 | 0.208 | 0.197 | 33,939 |
| p4-practice | 0.018 | 0.325 | 0.296 | 57,651 |
| p5-longest | 0.018 | 0.318 | 0.282 | 57,193 |

Empty-command medians are from the v2 pairs. These local measurements
do not predict hidden-test performance on the grader.
