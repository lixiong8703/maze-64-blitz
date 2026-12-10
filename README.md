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

| input | this solver | reference-shape single BFS | speedup |
|---|---:|---:|---:|
| p1-practice (212k cells, official) | 17.8 ms | 43.4 ms | 2.43x |
| max64 self-built (918k cells, 3.7x kit cap) | 130.7 ms | 315.8 ms | 2.42x |
| random walls (288k cells) | 12.6 ms | 23.9 ms | 1.89x |
| serpentine, answers up to 7,140 | 7.2 ms | 7.5 ms | 1.04x |
| total, 14 test files | 184.9 ms | 416.9 ms | 2.25x |

(The reference shape is the kit's own: layer-by-layer BFS over a flat
wall-padded grid. Local times are not comparable with the grader's clock;
only the ratio on the same machine matters. Python startup is ~80 ms on
this box and is counted inside the 0.75 s cap on the grader.)

## Tests

- Official examples: `ex1-brief`, `ex2-edges`, `p1-practice` — all pass.
- Self-built set (194 mazes, 11 files): 2×2 variants, 2×120 / 120×2
  corridors, boxed-in `S`/`E`, diagonal-only reach, fully open grids,
  serpentine corridors (answers to 7,140), perfect and braided mazes,
  random walls at 4 densities, rooms + doors, cave maps, unreachable
  pockets, and a 64×120×120 stress batch — all checked against an
  independent single-direction BFS oracle, two runs byte-identical.

## Files

- `main.py` — the whole entry (standard library only)
- `LICENSE` — MIT
