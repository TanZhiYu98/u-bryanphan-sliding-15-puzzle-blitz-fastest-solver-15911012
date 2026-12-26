"""Exact move counts for solvable 4x4 sliding puzzles."""

import os
import zlib
from base64 import b64decode
from heapq import heappop, heappush


GROUPS = ((1, 2, 3, 4, 6), (5, 9, 10, 13, 14), (7, 8, 11, 12, 15))
SHIFT = {tile: 20 * block + 4 * slot
         for block, group in enumerate(GROUPS)
         for slot, tile in enumerate(group)}
FLIP = tuple(4 * (p % 4) + p // 4 for p in range(16))
MIRROR = (0,) + tuple(1 + p for p in FLIP[:-1])
TARGET = 0x0FEDCBA987654321
MASK = (1 << 20) - 1

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "table.txt"), "rb") as data:
    TABLES = tuple(zlib.decompress(b64decode(row)) for row in data)


def estimate(index):
    a, b, c = TABLES
    return a[index & MASK] + b[(index >> 20) & MASK] + c[index >> 40]


def encode(board):
    state = direct = reflected = 0
    for cell, tile in enumerate(board):
        if tile:
            state |= tile << (4 * cell)
            direct |= cell << SHIFT[tile]
            reflected |= FLIP[cell] << SHIFT[MIRROR[tile]]
    return state, board.index(0), direct, reflected


def change(tile, distance):
    shift = SHIFT[tile]
    group = shift // 20
    return TABLES[group], group * 20, distance << shift


def edges(hole):
    for src in range(16):
        if abs(src // 4 - hole // 4) + abs(src % 4 - hole % 4) == 1:
            # Index each legal edge by the tile that slides into the hole.
            updates = [None]
            for tile in range(1, 16):
                updates.append(((tile << (4 * hole)) - (tile << (4 * src)),
                                *change(tile, hole - src),
                                *change(MIRROR[tile], FLIP[hole] - FLIP[src])))
            yield src, 4 * src, updates


MOVES = tuple(tuple(edges(i)) for i in range(16))


def solve(board):
    state, hole, direct, reflected = encode(board)
    if state == TARGET:
        return 0
    h, hr = estimate(direct), estimate(reflected)
    # Low seven bits break ties in favour of deeper paths.
    frontier = [(128 * max(h, hr) + 127, state, hole, -1, direct, reflected, h, hr)]
    best = {state: 0}
    while frontier:
        priority, state, hole, previous, direct, reflected, h, hr = heappop(frontier)
        depth = 127 - (priority & 127)
        if depth != best[state]:
            continue
        step = depth + 1
        for src, offset, updates in MOVES[hole]:
            if src == previous:
                continue
            slide, table, shift, delta, other, pos, diff = updates[(state >> offset) & 15]
            child = state + slide
            # Every non-goal has bound >= 1, so step <= popped f <= optimum.
            if child == TARGET:
                return step
            if best.get(child, 128) <= step:
                continue
            best[child] = step
            forward = direct + delta
            mirror = reflected + diff
            nh = h - table[(direct >> shift) & MASK] + table[(forward >> shift) & MASK]
            nr = hr - other[(reflected >> pos) & MASK] + other[(mirror >> pos) & MASK]
            lower = nh if nh >= nr else nr
            key = 128 * (step + lower) + 127 - step
            heappush(frontier, (key, child, src, hole, forward, mirror, nh, nr))


def main():
    source = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    destination = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isdir(source):
        return
    os.makedirs(destination, exist_ok=True)
    for name in sorted(os.listdir(source)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(source, name), "rb") as stream:
            cells = list(map(int, stream.read().split()))
        with open(os.path.join(destination, name[:-3] + ".out"), "w",
                  encoding="utf-8", newline="\n") as answers:
            for start in range(0, len(cells), 16):
                print(solve(cells[start:start + 16]), file=answers)


if __name__ == "__main__":
    main()
