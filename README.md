# u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/nindafahila/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/nindafahila/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

A fast Python 3.13 maze shortest-path solver. It reads the mazes in
`/input/<id>.in` (several grids separated by one empty line) and writes one
answer per maze to `/output/<id>.out`: the number of moves in a shortest
path from `S` to `E`, or `-1` when `E` cannot be reached.

The search is hybrid. It starts as a bidirectional breadth-first search
over a padded byte grid, always expanding the smaller frontier, which is
the safe default for corridors, perfect mazes and enclosed exits. When
both frontiers grow wide and the estimated remaining cost says so, it
switches to a bitset breadth-first search over Python integers (one bit
per cell, each row's newline acting as the extra wall column), which
widens the whole frontier with a few big-integer shifts per level and
wins on open grids, sparse random walls and lattices. The bitset search
runs under a level budget derived from the estimated bidirectional
cost, with the bidirectional search as fallback, so a maze that turns
into a long corridor after an open start cannot make it run away.

## Run it

```sh
python3 -P -s main.py
```

With no arguments it reads the only file in `/input` (or
`$MAKEFUN_INPUT_DIR`) and writes the matching `.out` file in `/output`
(or `$MAKEFUN_OUTPUT_DIR`). For local testing, explicit paths also work:

```sh
python3 -P -s main.py input.in output.out
```

Standard library only, no network.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
