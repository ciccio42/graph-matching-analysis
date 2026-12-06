# Benchmark results

One folder per algorithm, each split by file type:

```
results/<ALGO>/
├── json/    results of the benchmark runs (one JSON per dataset / configuration / query size)
├── logs/    stdout/stderr of the runs (log_*.txt, log_*_error.txt, run_*.txt, nohup.out)
└── plots/   figures produced by the analysis scripts and notebooks (.png, .eps, .pdf)
```

Inside `json/`, `logs/` and `plots/` the sub-folders are the ones the results had in
the original `scripts/` folders (usually the dataset name, e.g. `json/DBLP`, `json/web_Google`).

| Folder | Algorithm | Produced by | Original location |
|--------|-----------|-------------|-------------------|
| `VF3/` | VF3, VF3-Light, VF3-parallel | `baseline_algorithms/vf3lib/scripts/run_test.py` | `baseline_algorithms/vf3lib/scripts/` |
| `EGSM/` | EGSM | `baseline_algorithms/EGSM/scripts/run_test.py`, `run_test_original_egsm_graphs.py` | `baseline_algorithms/EGSM/scripts/`, `baseline_algorithms/EGSM/bash/` |
| `VF-GPU/` | VF-GPU | `vfgpu/scripts/run_test.py` (results); `get_results.ipynb`, `analyze_results_w.py/.ipynb` (plots, speed-ups, comparisons with VF3, EGSM and GSI) | `vfgpu/scripts/`, `vfgpu/bash/`, `vfgpu/logs/` |
| `GSI/` | GSI | `python_scripts/run_test.py` of the old GSI version (OLD_GSI) | copied from `OLD_GSI/python_scripts/` (core dumps excluded) |

The scripts write new results here automatically: the folder is computed from the
script location, or taken from the environment variable `GMA_RESULTS_DIR`
(e.g. `GMA_RESULTS_DIR=/tmp/vf3 python3 run_test.py ...`). Inside the containers it is
`/graph-matching-analysis/results/<ALGO>`.
