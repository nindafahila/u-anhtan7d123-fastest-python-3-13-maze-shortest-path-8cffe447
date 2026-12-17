"""Fastest maze shortest-path solver.

Hybrid strategy, chosen per maze from measured costs:

* Bidirectional breadth-first search over a padded byte grid, always
  expanding the smaller frontier.  This is the safe default: it visits
  each open cell at most once, so corridors, perfect mazes and enclosed
  exits (where one frontier dies quickly) are all handled in time
  proportional to the number of cells actually reached.
* Bitset breadth-first search over Python integers (one bit per cell,
  the newline at each row end acting as the extra wall column).  Each
  level widens the whole frontier with a handful of big-integer shifts,
  so it wins when the frontier is wide and the path is short compared
  with the grid (open grids, sparse random walls, lattices), and loses
  badly when the path is long (serpentines, perfect mazes).

The search starts bidirectional.  When both frontiers have grown wide,
the remaining cost of each method is estimated from the grid size, the
open-cell count, the visited count and a Manhattan lower bound on the
remaining path; the bitset search (restarted from S, which is cheap
because the switch happens early) is used only when it is predicted to
be clearly cheaper and the path is not already proving to be much
longer than the Manhattan distance.  The bitset search also runs under
a level budget derived from the estimated bidirectional cost: if the
budget is exhausted the bidirectional search is run instead, so a maze
that turns into a long corridor after an open start can never make the
bitset search run away.
"""

import os
import sys

# Bytes '.' (46), 'S' (83) and 'E' (69) become '1'; everything else '0'.
_TO_BITS = bytes(49 if i in (46, 83, 69) else 48 for i in range(256))


def _bitset(block, stride, s, e, budget):
    """Bitset BFS from S.  Returns the distance, -1, or None if the
    level budget is exhausted before the search finishes."""
    total = len(block)
    remaining = int(block.translate(_TO_BITS), 2)
    frontier = 1 << (total - 1 - s)
    target = 1 << (total - 1 - e)
    remaining ^= frontier
    dist = 0
    while frontier:
        dist += 1
        frontier = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << stride)
            | (frontier >> stride)
        ) & remaining
        if frontier & target:
            return dist
        if dist == budget:
            return None
        remaining ^= frontier
    return -1


def _bidirectional(block, stride, s, e, info):
    """Bidirectional BFS over a padded grid.

    ``info`` is None to run to completion, or a tuple
    (cells, open_cells, manhattan, s_row, s_col, e_row, e_col) enabling
    the early switch to the bitset search; in that case the return
    value may be None, meaning "switch to bitset".
    """
    grid = bytearray(b"#" * stride)
    grid += block
    grid += b"#" * (stride + 1)
    start = s + stride
    goal = e + stride
    grid[start] = 1
    grid[goal] = 2
    front_a = [start]
    front_b = [goal]
    size_a = 1
    size_b = 1
    dist_a = 0
    dist_b = 0
    visited = 2
    threshold = 32 if info is not None else 1 << 30
    convert_at = 10000
    while size_a and size_b:
        if size_a <= size_b:
            dist_a += 1
            nxt = []
            append = nxt.append
            for p in front_a:
                q = p - 1
                c = grid[q]
                if c > 35:
                    grid[q] = 1
                    append(q)
                elif c == 2:
                    return dist_a + dist_b
                q = p + 1
                c = grid[q]
                if c > 35:
                    grid[q] = 1
                    append(q)
                elif c == 2:
                    return dist_a + dist_b
                q = p - stride
                c = grid[q]
                if c > 35:
                    grid[q] = 1
                    append(q)
                elif c == 2:
                    return dist_a + dist_b
                q = p + stride
                c = grid[q]
                if c > 35:
                    grid[q] = 1
                    append(q)
                elif c == 2:
                    return dist_a + dist_b
            size_a = len(nxt)
            visited += size_a
            front_a = nxt
            if size_a >= threshold:
                if _should_switch(info, stride, front_a, front_b,
                                  size_a, size_b, dist_a, dist_b, visited):
                    return None
                threshold *= 2
            if visited > convert_at:
                # A list of small ints indexes a little faster than a
                # bytearray; converting is only worth it once many
                # cells remain to be visited.
                grid = list(grid)
                convert_at = 1 << 62
        else:
            dist_b += 1
            nxt = []
            append = nxt.append
            for p in front_b:
                q = p - 1
                c = grid[q]
                if c > 35:
                    grid[q] = 2
                    append(q)
                elif c == 1:
                    return dist_a + dist_b
                q = p + 1
                c = grid[q]
                if c > 35:
                    grid[q] = 2
                    append(q)
                elif c == 1:
                    return dist_a + dist_b
                q = p - stride
                c = grid[q]
                if c > 35:
                    grid[q] = 2
                    append(q)
                elif c == 1:
                    return dist_a + dist_b
                q = p + stride
                c = grid[q]
                if c > 35:
                    grid[q] = 2
                    append(q)
                elif c == 1:
                    return dist_a + dist_b
            size_b = len(nxt)
            visited += size_b
            front_b = nxt
            if size_b >= threshold:
                if _should_switch(info, stride, front_a, front_b,
                                  size_a, size_b, dist_a, dist_b, visited):
                    return None
                threshold *= 2
            if visited > convert_at:
                grid = list(grid)
                convert_at = 1 << 62
    return -1


def _should_switch(info, stride, front_a, front_b, size_a, size_b,
                   dist_a, dist_b, visited):
    cells, open_cells, manhattan, s_row, s_col, e_row, e_col = info
    # Both frontiers must be wide: a narrow frontier on one side means
    # that side is in a corridor or a small enclosed region, which the
    # bidirectional search finishes cheaply on its own.
    if min(size_a, size_b) * 2 < max(size_a, size_b):
        return False
    # Manhattan lower bound on the whole path, from each frontier.
    rem_a = min(
        abs(p // stride - 1 - e_row) + abs(p % stride - e_col)
        for p in front_a
    )
    rem_b = min(
        abs(p // stride - 1 - s_row) + abs(p % stride - s_col)
        for p in front_b
    )
    lower = max(manhattan, dist_a + rem_a, dist_b + rem_b)
    # A path already proving much longer than the Manhattan distance is
    # corridor-like; the bitset search pays per level, so stay put.
    if lower * 4 > manhattan * 5:
        return False
    # Estimated costs in microseconds, from local measurements:
    # one bitset level costs about 0.5 + cells * 0.000155, and the
    # bidirectional search about 0.29 per cell it still has to visit.
    level_cost = 0.5 + cells * 0.000155
    bitset_cost = lower * level_cost
    byte_cost = (open_cells - visited) * 0.29
    return bitset_cost < byte_cost * 0.75


def solve(block):
    """Shortest S-to-E path length in one maze (rows joined by '\\n',
    no trailing newline), or -1 when E cannot be reached."""
    newline = block.find(10)
    cols = newline if newline != -1 else len(block)
    stride = cols + 1
    rows = (len(block) + 1) // stride
    s = block.find(83)
    e = block.find(69)
    s_row, s_col = divmod(s, stride)
    e_row, e_col = divmod(e, stride)
    manhattan = abs(s_row - e_row) + abs(s_col - e_col)
    if manhattan == 1:
        return 1
    if rows == 1 or cols == 1:
        lo, hi = (s, e) if s < e else (e, s)
        return -1 if block.find(35, lo, hi) != -1 else manhattan
    if block.find(35) == -1:
        return manhattan
    cells = rows * cols
    # Estimate the open-cell count from a strided sample: counting every
    # wall in a large maze costs about as much as visiting thousands of
    # cells, and the estimate only feeds the cost heuristics below.
    step = len(block) // 4096 or 1
    sample = block[::step]
    wall_share = sample.count(35) * stride / (len(sample) * cols)
    open_cells = int(cells * (1.0 - wall_share) * 1.05) + 10
    if open_cells > cells:
        open_cells = cells
    level_cost = 0.5 + cells * 0.000155
    # Level budget for any bitset run: a little more than the estimated
    # cost of the whole bidirectional search, so the fallback below
    # bounds the total work even on a maze that changes character.
    budget = int(open_cells * 0.34 / level_cost) + 1
    if cells <= 2000 and wall_share < 0.4:
        # Tiny, fairly open maze: packing the bitset is nearly free and
        # its levels are cheap, while the per-cell loop is not.
        if manhattan * level_cost < open_cells * 0.16:
            answer = _bitset(block, stride, s, e, budget)
            if answer is not None:
                return answer
            return _bidirectional(block, stride, s, e, None)
    info = (cells, open_cells, manhattan, s_row, s_col, e_row, e_col)
    answer = _bidirectional(block, stride, s, e, info)
    if answer is not None:
        return answer
    answer = _bitset(block, stride, s, e, budget)
    if answer is not None:
        return answer
    return _bidirectional(block, stride, s, e, None)


def main(argv):
    if len(argv) > 2:
        in_path, out_path = argv[1], argv[2]
    else:
        in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        name = os.listdir(in_dir)[0]
        in_path = in_dir + "/" + name
        out_path = out_dir + "/" + (name[:-3] + ".out"
                                    if name.endswith(".in")
                                    else name + ".out")
    with open(in_path, "rb") as handle:
        data = handle.read()
    answers = []
    for block in data.split(b"\n\n"):
        if block.endswith(b"\n"):
            block = block[:-1]
        if block:
            answers.append(str(solve(block)))
    with open(out_path, "wb") as handle:
        handle.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main(sys.argv)
