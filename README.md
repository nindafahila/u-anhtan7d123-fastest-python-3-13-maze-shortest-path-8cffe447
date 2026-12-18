# Fastest Python 3.13 Maze Shortest-Path Solver

Entry for the make.fun bounty
`u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447`.

`main.py` (Python 3.13, standard library only) reads the mazes in the
single `.in` file in `/input` (or `$MAKEFUN_INPUT_DIR`) — several
grids separated by one empty line — and writes one shortest-path
length (or `-1`) per maze to the matching `.out` file in `/output`
(or `$MAKEFUN_OUTPUT_DIR`).

Two search engines, chosen per maze by the shape of the search:

- **Bidirectional BFS** over a padded bytearray grid, always
  expanding the smaller frontier, is the safe default. Corridors,
  perfect mazes and walled-off exits keep one frontier tiny, so
  almost no cell is touched twice. The wall border makes neighbour
  arithmetic branch-free, and each cell records its distance from its
  own side so a meeting of the frontiers is priced exactly.
- **Bitset BFS** packs the grid into one Python int (one bit per
  cell, the newline kept as a wall column so shifts never wrap into
  the next row); a whole BFS level is four bigint shifts. It wins
  when the frontier is wide and the path short — open rooms,
  lattices, sparse random walls — and loses on long corridors.

The bidirectional search runs first; if a frontier grows past a few
thousand cells while the depth is still well under the Manhattan
distance, the maze restarts on the bitset engine. Trivial shapes skip
search entirely: no walls means the Manhattan distance, and a single
row or column is one scan for a wall between S and E.

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/nindafahila/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/nindafahila/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Bounty page: https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447
