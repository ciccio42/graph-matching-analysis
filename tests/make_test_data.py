#!/usr/bin/env python3
"""Generate a small undirected, vertex-labelled query/target pair in the input
format of every algorithm, and compute the expected number of matches by brute force.

Usage: python3 tests/make_test_data.py [--out tests/data] [--seed 7]

Output files (same graphs, different formats):
  *.grf  VF format (VF2, VF3, VF3-parallel, VF-GPU, vfgpu, FASTiso); every edge in both directions
  *.egsm EGSM format ("t N M", "v id label degree", "e u v")
  *.gsi  GSI format ("t # 0", "N M #vlabels #elabels", "v id label+1", "e u v 1", both directions)
  *.gfu  RI/GRASS format ("#name", N, one label per line, M, "u v")
  expected.txt  number of monomorphisms and of node-induced isomorphisms (automorphisms included),
                with and without vertex labels
"""
import argparse
import itertools
import os
import random


def make_graphs(seed):
    rng = random.Random(seed)
    n, n_labels = 24, 2
    labels = [rng.randrange(n_labels) for _ in range(n)]
    edges = set()
    for v in range(1, n):  # random spanning tree -> connected
        u = rng.randrange(v)
        edges.add((u, v))
    while len(edges) < 48:  # extra random edges
        u, v = sorted(rng.sample(range(n), 2))
        edges.add((u, v))
    target = (labels, sorted(edges))

    # query: connected 5-node subgraph of the target (BFS from a random node), induced edges
    adj = {v: set() for v in range(n)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    start = rng.randrange(n)
    nodes, frontier = [start], [start]
    while len(nodes) < 5:
        cand = sorted({w for x in frontier for w in adj[x]} - set(nodes))
        w = rng.choice(cand)
        nodes.append(w)
        frontier.append(w)
    idx = {v: i for i, v in enumerate(nodes)}
    q_edges = sorted((min(idx[u], idx[v]), max(idx[u], idx[v]))
                     for u, v in edges if u in idx and v in idx)
    query = ([labels[v] for v in nodes], q_edges)
    return query, target


def count_matches(query, target):
    (ql, qe), (tl, te) = query, target
    tadj = {frozenset(e) for e in te}
    qadj = {frozenset(e) for e in qe}
    mono = induced = 0
    for perm in itertools.permutations(range(len(tl)), len(ql)):
        if any(ql[i] != tl[perm[i]] for i in range(len(ql))):
            continue
        if all(frozenset((perm[u], perm[v])) in tadj for u, v in qe):
            mono += 1
            pairs = itertools.combinations(range(len(ql)), 2)
            if all((frozenset((a, b)) in qadj) == (frozenset((perm[a], perm[b])) in tadj)
                   for a, b in pairs):
                induced += 1
    return mono, induced


def write_grf(path, g):
    labels, edges = g
    out = {v: [] for v in range(len(labels))}
    for u, v in edges:
        out[u].append(v)
        out[v].append(u)
    with open(path, "w") as f:
        f.write(f"{len(labels)}\n")
        for v, l in enumerate(labels):
            f.write(f"{v} {l}\n")
        for v in range(len(labels)):
            f.write(f"{len(out[v])}\n")
            for w in sorted(out[v]):
                f.write(f"{v} {w}\n")


def write_egsm(path, g):
    labels, edges = g
    deg = [0] * len(labels)
    for u, v in edges:
        deg[u] += 1
        deg[v] += 1
    with open(path, "w") as f:
        f.write(f"t {len(labels)} {len(edges)}\n")
        for v, l in enumerate(labels):
            f.write(f"v {v} {l} {deg[v]}\n")
        for u, v in edges:
            f.write(f"e {u} {v}\n")


def write_gsi(path, g):
    labels, edges = g
    directed = sorted(edges + [(v, u) for u, v in edges])
    with open(path, "w") as f:
        f.write("t # 0\n")
        f.write(f"{len(labels)} {len(directed)} {len(set(labels))} 1\n")
        for v, l in enumerate(labels):
            f.write(f"v {v} {l + 1}\n")  # GSI labels must be positive
        for u, v in directed:
            f.write(f"e {u} {v} 1\n")
        f.write("t # -1\n")


def write_gfu(path, g, name):
    labels, edges = g
    with open(path, "w") as f:
        f.write(f"#{name}\n{len(labels)}\n")
        for l in labels:
            f.write(f"{l}\n")
        f.write(f"{len(edges)}\n")
        for u, v in edges:
            f.write(f"{u} {v}\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "data"))
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)

    query, target = make_graphs(args.seed)
    for name, g in (("query", query), ("target", target)):
        write_grf(os.path.join(args.out, f"{name}.grf"), g)
        write_egsm(os.path.join(args.out, f"{name}.egsm"), g)
        write_gsi(os.path.join(args.out, f"{name}.gsi"), g)
        write_gfu(os.path.join(args.out, f"{name}.gfu"), g, name)

    mono, induced = count_matches(query, target)
    with open(os.path.join(args.out, "expected.txt"), "w") as f:
        f.write(f"query: {len(query[0])} nodes, {len(query[1])} edges; "
                f"target: {len(target[0])} nodes, {len(target[1])} edges\n")
        f.write(f"monomorphisms (edge-induced): {mono}\n")
        f.write(f"node-induced isomorphisms: {induced}\n")
        unl = count_matches(([0] * len(query[0]), query[1]), ([0] * len(target[0]), target[1]))
        f.write(f"ignoring labels: {unl[0]} monomorphisms, {unl[1]} node-induced\n")
    print(open(os.path.join(args.out, "expected.txt")).read(), end="")


if __name__ == "__main__":
    main()
