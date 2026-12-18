"""Maze shortest paths: bidirectional BFS, bitset BFS when wide.

A test file holds several mazes separated by one empty line; the
answer is one shortest-path length (or -1) per maze.

Two engines, chosen per maze by the shape of the search itself:

* Bidirectional breadth-first search over a padded bytearray grid,
  always expanding the smaller frontier.  This is the safe default:
  corridors, perfect mazes and walled-off exits all keep one frontier
  tiny, so almost no cell is ever touched twice.
* Bitset BFS: the whole grid becomes one Python int (one bit per
  cell, the newline kept as a wall column so left/right shifts can
  never wrap into the next row) and one BFS level is four bigint
  shifts.  This wins when the frontier is wide and the path is short
  relative to the grid — open rooms, lattices, sparse random walls —
  and loses badly on long corridors, where it pays a full-width
  shift per step of path.

The bidirectional search therefore runs first; if a frontier grows
past a few thousand cells while the depth so far is still well under
the Manhattan distance, the maze is restarted with the bitset engine.
Trivial shapes never search at all: no walls means the Manhattan
distance, and a single row or column is one scan for a wall between
S and E.
"""

import os
import sys

WALL = 35  # '#'
START = 83  # 'S'
EXIT = 69  # 'E'

# Byte translation for bitset packing: open cells -> '1', walls and
# newlines -> '0', so int(text, 2) builds the open-cell bitmask in C.
_TO_BITS = bytes(
    48 if byte in (WALL, 10) else 49 for byte in range(256)
)


def bitset_distance(rows, width, start, goal):
    """BFS where the frontier is one bigint; rows keep their newlines."""
    stride = width + 1
    text = b"\n".join(rows).translate(_TO_BITS)
    open_cells = int(text, 2)
    total = len(text)
    goal_bit = 1 << (total - 1 - goal)
    frontier = 1 << (total - 1 - start)
    seen = frontier
    distance = 0
    while frontier:
        distance += 1
        frontier = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << stride)
            | (frontier >> stride)
        ) & open_cells & ~seen
        if frontier & goal_bit:
            return distance
        seen |= frontier
    return -1


def bidirectional_distance(grid, width, start, goal, switch_at):
    """Expand the smaller frontier; return None to request bitset.

    ``grid`` is a bytearray with a wall border (stride width+2), so
    neighbour offsets need no edge checks.  Marks: 1 = reached from
    S, 2 = reached from E; ``depth`` records each cell's distance
    from its own side so a meeting can be priced exactly.
    """
    stride = width + 2
    depth = [0] * len(grid)
    grid[start] = 1
    grid[goal] = 2
    front_a = [start]
    front_b = [goal]
    dist_a = dist_b = 0
    manhattan = abs(start // stride - goal // stride) + abs(
        start % stride - goal % stride
    )
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            front, mark, other, dist = front_a, 1, 2, dist_a
            dist_a += 1
        else:
            front, mark, other, dist = front_b, 2, 1, dist_b
            dist_b += 1
        if len(front) > switch_at and dist_a + dist_b < manhattan:
            return None  # wide and shallow: bitset territory
        nxt = []
        append = nxt.append
        nd = dist + 1
        for cell in front:
            for nb in (cell - stride, cell + stride, cell - 1, cell + 1):
                state = grid[nb]
                if state == other:
                    return nd + depth[nb]
                if state == 46:  # '.' — open and unreached ('#' is 35)
                    grid[nb] = mark
                    depth[nb] = nd
                    append(nb)
        if mark == 1:
            front_a = nxt
        else:
            front_b = nxt
    return -1


def solve_maze(rows):
    height = len(rows)
    width = len(rows[0])
    flat = b"".join(rows)
    start = flat.index(START)
    goal = flat.index(EXIT)
    sr, sc = divmod(start, width)
    gr, gc = divmod(goal, width)
    manhattan = abs(sr - gr) + abs(sc - gc)
    if manhattan == 1:
        return 1
    if flat.find(WALL) == -1:
        return manhattan
    if height == 1 or width == 1:
        lo, hi = (start, goal) if start < goal else (goal, start)
        return -1 if flat.find(WALL, lo, hi) != -1 else hi - lo
    # Pad with a wall border so neighbour arithmetic is branch-free.
    stride = width + 2
    grid = bytearray(b"#" * (stride * (height + 2)))
    for r, row in enumerate(rows):
        base = (r + 1) * stride + 1
        grid[base:base + width] = row
    padded_start = (sr + 1) * stride + sc + 1
    padded_goal = (gr + 1) * stride + gc + 1
    cells = height * width
    switch_at = 4096 if cells > 60000 else 1 << 30
    answer = bidirectional_distance(
        grid, width, padded_start, padded_goal, switch_at
    )
    if answer is not None:
        return answer
    return bitset_distance(
        rows, width, sr * (width + 1) + sc, gr * (width + 1) + gc
    )


def run(data):
    if not data.strip():
        return b""
    mazes = data.strip(b"\n").split(b"\n\n")
    answers = [str(solve_maze(maze.split(b"\n"))) for maze in mazes]
    return ("\n".join(answers) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    if os.path.isdir(in_dir):
        names = [name for name in os.listdir(in_dir) if name.endswith(".in")]
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as fh:
                answer = run(fh.read())
            with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
                fh.write(answer)
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
