#!/usr/bin/env python3
"""Run GSI (Python wrapper of baseline_algorithms/GSI) on a query/data pair in GSI format.
Usage: python3 tests/gsi_test.py <query.gsi> <data.gsi>
(GSI_DIR: folder with GSI.py and the built GSI_cpp, default baseline_algorithms/GSI)"""
import os
import sys

sys.path.insert(0, os.environ.get(
    "GSI_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "baseline_algorithms", "GSI")))
from GSI import initGPU, createGraph, findIsomorphism  # noqa: E402


def read_graph(path):
    ids, labels, edges, edge_labels = [], [], [], []
    with open(path) as f:
        for line in f:
            p = line.split()
            if p and p[0] == "v":
                ids.append(int(p[1]))
                labels.append(int(p[2]))
            elif p and p[0] == "e":
                edges.append((int(p[1]), int(p[2])))
                edge_labels.append(int(p[3]))
    return ids, labels, edges, edge_labels


if __name__ == "__main__":
    initGPU(dev=0)
    query = createGraph(*read_graph(sys.argv[1]), column_oriented=False)
    data = createGraph(*read_graph(sys.argv[2]), column_oriented=True)
    _, mappings = findIsomorphism(query, data)
    print(f"# Matches: {len(mappings)}")
