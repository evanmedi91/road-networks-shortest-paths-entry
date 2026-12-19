"""Shortest paths from dispatch hubs across weighted road maps.

Reads the single case file in the input directory (MAKEFUN_INPUT_DIR,
default /input) and writes, for each map, one line with the number of
reachable nodes and the sum of their shortest distances to the matching
.out file in the output directory (MAKEFUN_OUTPUT_DIR, default /output).

Multi-source Dijkstra over a binary heap. The heap operations come from
the C accelerator module directly, so no Python-level heapq wrapper is
compiled on each run. Input is parsed in one pass over the raw bytes.
"""

import os
from _heapq import heappop, heappush

_INF = 1 << 62


def solve(data):
    numbers = list(map(int, data.split()))
    pos = 0
    maps = numbers[pos]
    pos += 1
    lines = []
    for _ in range(maps):
        n, m, s = numbers[pos], numbers[pos + 1], numbers[pos + 2]
        pos += 3
        hubs = numbers[pos : pos + s]
        pos += s
        if m == 0:
            # No roads: only the hubs themselves are reachable, at 0.
            lines.append(f"{len(set(hubs))} 0")
            continue
        adjacency = [[] for _ in range(n)]
        for _ in range(m):
            u = numbers[pos]
            v = numbers[pos + 1]
            w = numbers[pos + 2]
            pos += 3
            if u != v:
                adjacency[u].append((v, w))
        dist = [_INF] * n
        heap = []
        for hub in hubs:
            if dist[hub] != 0:
                dist[hub] = 0
                heap.append((0, hub))
        # The heap holds at most ten hubs, all at distance 0, so it is
        # already heap-ordered.
        push = heappush
        pop = heappop
        while heap:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            for v, w in adjacency[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))
        reachable = 0
        total = 0
        for d in dist:
            if d != _INF:
                reachable += 1
                total += d
        lines.append(f"{reachable} {total}")
    return "\n".join(lines) + "\n"


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(name for name in os.listdir(input_dir) if name.endswith(".in"))
    os.makedirs(output_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(input_dir, name), "rb") as fh:
            answer = solve(fh.read())
        out_name = name[: -len(".in")] + ".out"
        with open(os.path.join(output_dir, out_name), "w", encoding="utf-8") as fh:
            fh.write(answer)


if __name__ == "__main__":
    main()
