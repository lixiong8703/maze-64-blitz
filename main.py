#!/usr/bin/env python3
"""64-Maze Blitz: fastest Python shortest-path solver for batches of grid mazes.

Method: bidirectional breadth-first search, layer by layer, alternating sides,
over a flat grid padded with a ring of walls (so no bounds checks are needed).
The first layer expansion in which the two frontiers meet yields the optimum:
expanding in strict level order, the minimum meeting candidate found in that
layer equals the shortest-path length (any shorter path would have met in an
earlier layer). If either frontier runs dry, the exit is unreachable (-1).

Speed: the wall map is folded into the distance array at C speed
(bytes.translate + list()), so the inner loop does a single array lookup per
neighbour and no separate grid lookup:
  dist[v] = 0            unvisited open cell
  dist[v] = 1            wall
  dist[v] = dist + 2     visited from the start side (value >= 2)
  dist[v] = -(dist + 2)  visited from the goal side (value <= -2)

I/O (kit overrides the listing's sample check): read /input/<id>.in, write
/output/<id>.out. When /input holds no .in file (local sample check), fall back
to stdin/stdout so `python3 main.py < sample.txt` also works.
"""

import os
import sys

# bytes.translate table: '#' -> 1, every other byte -> 0.
_WALL_TABLE = bytes([0]) * 35 + b"\x01" + bytes([0]) * 220


def solve_maze(grid, width, start, goal):
    """Shortest 4-directional path length from start to goal, or -1.

    grid: bytes of the padded grid (width * height). start, goal: flat indexes.
    """
    dist = list(grid.translate(_WALL_TABLE))
    dist[start] = 2
    dist[goal] = -2
    cur_s = [start]
    cur_e = [goal]
    ds = 0
    de = 0
    w = width
    d = dist
    while True:
        # ---- expand one layer from the start side ----
        nxt = []
        ap = nxt.append
        nd = ds + 3  # stored value = distance + 2
        best = -1
        for u in cur_s:
            v = u - w
            dv = d[v]
            if dv == 0:
                d[v] = nd
                ap(v)
            elif dv < -1 and (best < 0 or ds - dv - 1 < best):
                best = ds - dv - 1
            v = u + w
            dv = d[v]
            if dv == 0:
                d[v] = nd
                ap(v)
            elif dv < -1 and (best < 0 or ds - dv - 1 < best):
                best = ds - dv - 1
            v = u - 1
            dv = d[v]
            if dv == 0:
                d[v] = nd
                ap(v)
            elif dv < -1 and (best < 0 or ds - dv - 1 < best):
                best = ds - dv - 1
            v = u + 1
            dv = d[v]
            if dv == 0:
                d[v] = nd
                ap(v)
            elif dv < -1 and (best < 0 or ds - dv - 1 < best):
                best = ds - dv - 1
        if best >= 0:
            return best
        if not nxt:
            return -1
        cur_s = nxt
        ds += 1
        # ---- expand one layer from the goal side ----
        nxt = []
        ap = nxt.append
        nd = -(de + 3)  # stored value = -(distance + 2)
        best = -1
        for u in cur_e:
            v = u - w
            dv = d[v]
            if dv == 0:
                d[v] = nd
                ap(v)
            elif dv > 1 and (best < 0 or de + dv - 1 < best):
                best = de + dv - 1
            v = u + w
            dv = d[v]
            if dv == 0:
                d[v] = nd
                ap(v)
            elif dv > 1 and (best < 0 or de + dv - 1 < best):
                best = de + dv - 1
            v = u - 1
            dv = d[v]
            if dv == 0:
                d[v] = nd
                ap(v)
            elif dv > 1 and (best < 0 or de + dv - 1 < best):
                best = de + dv - 1
            v = u + 1
            dv = d[v]
            if dv == 0:
                d[v] = nd
                ap(v)
            elif dv > 1 and (best < 0 or de + dv - 1 < best):
                best = de + dv - 1
        if best >= 0:
            return best
        if not nxt:
            return -1
        cur_e = nxt
        de += 1


def solve_all(data):
    """Parse the whole batch (bytes) and return the answers as one string."""
    lines = data.split(b"\n")
    n = len(lines)
    pos = 1  # lines[0] is T
    t = int(lines[0])
    out = []
    for _ in range(t):
        # skip any blank line defensively (spec says there are none)
        while pos < n and lines[pos] == b"":
            pos += 1
        rc = lines[pos].split()
        pos += 1
        r = int(rc[0])
        c = int(rc[1])
        w = c + 2
        pad = b"#" * w
        # padded grid: wall ring + '#' + rows joined by '##' + '#' + wall ring
        # (two '#' between rows: end-of-row wall + start-of-next-row wall)
        grid = pad + b"#" + b"##".join(lines[pos:pos + r]) + b"#" + pad
        pos += r
        s = grid.find(b"S")
        e = grid.find(b"E")
        out.append(str(solve_maze(grid, w, s, e)))
    return "\n".join(out) + "\n"


def main():
    # Grading mounts the case at /input and collects /output; the local
    # process driver instead stages them under MAKEFUN_INPUT_DIR /
    # MAKEFUN_OUTPUT_DIR. Honour the env vars when set, else the mounts.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_path = None
    out_path = None
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            in_path = os.path.join(in_dir, name)
            out_path = os.path.join(out_dir, name[:-3] + ".out")
            break
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
        result = solve_all(data)
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError:
            pass
        with open(out_path, "wb") as f:
            f.write(result.encode("ascii"))
    else:
        # Local sample check: stdin in, stdout out.
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve_all(data))


if __name__ == "__main__":
    main()
