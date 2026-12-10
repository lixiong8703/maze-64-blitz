# 64-Maze Blitz: Fastest Python Solver Wins

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/lixiong8703/maze-64-blitz/rank.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/lixiong8703/maze-64-blitz/reward.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path solver for batches of grid mazes, written for speed:
bidirectional BFS, layer by layer, alternating sides, over a flat grid padded
with a wall ring (no bounds checks). The first layer in which the two
frontiers meet yields the optimum. The wall map is folded into the distance
array at C speed (`bytes.translate` + `list()`), so the inner loop does a
single array lookup per neighbour.

## Run

The grader runs `python3 -P -s main.py` with the test batch mounted at
`/input/<id>.in`; answers go to `/output/<id>.out`. With no file in `/input`
it reads stdin and writes stdout, so the listing's sample check works too:

```sh
python3 main.py < sample.txt
```

## Method

- Parse the whole batch as bytes; build each maze as a flat bytes grid with a
  `#` ring around it, so all four neighbours of any cell always exist.
- `dist` array per maze: `0` = unvisited open, `1` = wall, `>= 2` = visited
  from `S` (value = distance + 2), `<= -2` = visited from `E`
  (value = −(distance + 2)). Built in one C-level pass, no Python loop.
- Expand one layer from `S`, then one layer from `E`, alternating. The
  minimum meeting candidate found in a layer is the shortest path length
  (a shorter path would have met in an earlier layer). If either frontier
  runs dry, the answer is `-1`.
- Complexity: O(cells) time, O(cells) memory per maze; single process,
  standard library only, no network.

## Measured speed (local, Python 3.12, min of 31 runs each)

Reproducible with `tests/bench_min31.py` (asserts solver == reference ==
expected output and two runs byte-identical before timing; sub-millisecond
rows measured in batches of 100). Every file is listed, including the two
categories where bidirectional search does not help: unreachable pockets
(both frontiers exhaust the grid) and perfect mazes (unique path).

| input | this solver | reference-shape single BFS | speedup |
|---|---:|---:|---:|
| ex1-brief (official) | 0.010 ms | 0.009 ms | 0.93x |
| ex2-edges (official) | 0.19 ms | 0.21 ms | 1.10x |
| p1-practice (212k cells, official) | 17.6 ms | 41.6 ms | 2.37x |
| braided | 2.89 ms | 5.31 ms | 1.84x |
| caves | 0.90 ms | 1.37 ms | 1.52x |
| edges | 0.14 ms | 0.15 ms | 1.10x |
| max64 (918k cells, 3.7x kit cap) | 78.3 ms | 158.9 ms | 2.03x |
| open | 4.44 ms | 7.17 ms | 1.61x |
| perfect | 3.23 ms | 3.10 ms | 0.96x |
| pockets (all unreachable) | 0.50 ms | 0.25 ms | 0.50x |
| random_walls (288k cells) | 12.2 ms | 23.0 ms | 1.89x |
| rooms | 1.66 ms | 3.57 ms | 2.15x |
| serpentine, answers up to 7,140 | 7.11 ms | 7.45 ms | 1.05x |
| single120 (T=1, 120x120) | 1.88 ms | 3.71 ms | 1.97x |
| small64 | 2.47 ms | 3.90 ms | 1.58x |
| total, 12 self-built files | 115.7 ms | 217.9 ms | 1.88x |
| total, all 15 files | 133.4 ms | 259.7 ms | 1.95x |

(The reference shape is the kit's own: layer-by-layer BFS over a flat
wall-padded grid. Local times are not comparable with the grader's clock;
only the ratio on the same machine matters. The same check under
Python 3.13 gives identical outputs and a 1.85x total ratio.)

## Tests

- Official examples: `ex1-brief`, `ex2-edges`, `p1-practice` — all pass.
- Self-built set (195 mazes, 12 files): 2×2 variants, 2×120 / 120×2
  corridors, boxed-in `S`/`E`, diagonal-only reach, fully open grids,
  serpentine corridors (answers to 7,140), perfect and braided mazes,
  random walls at 4 densities, rooms + doors, cave maps, unreachable
  pockets, a single 120×120 maze (T=1), and a 64×120×120 stress
  batch — all checked against an independent single-direction BFS
  oracle, two runs byte-identical.

## Files

- `main.py` — the whole entry (standard library only)
- `LICENSE` — MIT
