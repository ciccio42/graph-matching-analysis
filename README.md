# graph-matching-analysis

Benchmarking and analysis of (sub)graph-matching algorithms on CPU and GPU
(VF2, VF3, VF3-parallel, VF-GPU, GRASS, GSI, EGSM, T-DFS, FASTiso).

This repository contains only the project's own source code. The algorithms
developed elsewhere are **external dependencies**: they are listed, with the
exact revision used, in [dependencies.txt](dependencies.txt), they are ignored
by git, and they are cloned by [scripts/fetch_dependencies.sh](scripts/fetch_dependencies.sh).

## Repository layout

| Path | Content |
|------|---------|
| `baseline_algorithms/GRASS/` | Modified version of [GRASS](https://github.com/InfOmics/GRASS) (CUDA) |
| `baseline_algorithms/cnt_results.py` | Checks which VF3 benchmark configurations completed |
| `utils/` | Query-graph generation (random sampling from a target graph) |
| `query_device.cu` | Prints the properties of the available CUDA devices |
| `docker-files/` | Docker image (CUDA 10.2, Ubuntu 20.04, gcc-7, CMake 3.21) and devcontainer |
| `scripts/fetch_dependencies.sh` | Clones the external repositories |
| `dependencies.txt` | External repositories with their pinned revision |

## 1. Clone and fetch the dependencies

```bash
git clone https://github.com/ciccio42/graph-matching-analysis.git
cd graph-matching-analysis
scripts/fetch_dependencies.sh            # all dependencies
scripts/fetch_dependencies.sh vf3lib     # only the entries matching "vf3lib"
```

| Local path | Repository |
|------------|------------|
| `baseline_algorithms/EGSM` | https://github.com/ciccio42/EGSM |
| `baseline_algorithms/GSI` | https://github.com/ciccio42/GSI |
| `baseline_algorithms/OLD_GSI` | https://github.com/ciccio42/GSI (older revision) |
| `baseline_algorithms/tdfs` | https://github.com/ciccio42/tdfs |
| `baseline_algorithms/vf2lib` | https://github.com/MiviaLab/vf2lib |
| `baseline_algorithms/vf3lib` | https://github.com/MiviaLab/vf3lib |
| `baseline_algorithms/vf3-parallel` | https://github.com/MiviaLab/vf3-parallel |
| `fastiso` | https://gitlab.info.uqam.ca/cbe/fastiso |
| `vfgpu` | https://github.com/vincarlet/vfgpu |
| `vf_gpu_published/VF-GPU` | https://github.com/MiviaLab/VF-GPU |
| `external_libray/cub-1.8.0` | https://github.com/NVIDIA/cub (tag `1.8.0`, used by GSI) |

To use a different revision, edit the third column of `dependencies.txt` and run
the script again.

## 2. Build and run the Docker container

```bash
cd docker-files
source build_docker.sh                   # builds the image "graph_matching"
source run_docker.sh /path/to/dataset    # repo -> /graph-matching-analysis, dataset -> /dataset
```

The dataset folder can also be set with the `DATASET_DIR` environment variable
(default: `./dataset`). The container needs the NVIDIA Container Toolkit (`--gpus all`).
To work inside the container from VS Code, use `docker-files/devcontainer.json`.

All the following commands are run inside the container, from `/graph-matching-analysis`.

## 3. Build the algorithms

### GRASS (in this repository)

```bash
cd baseline_algorithms/GRASS
mkdir -p obj
make                                     # produces GRASS.exe
./GRASS.exe -gff -c <target_graph_file> <query_graph_file>
```

Graphs are in the RI undirected format (see the [RI project](https://github.com/InfOmics/RI)).
The Makefile targets `-arch=sm_61`: change it to match your GPU.
`bash/run_debug.sh [1]` runs GRASS on a test pair; with `1` it starts it under `gdbserver` on port 1235.

### External algorithms

Each dependency is built with its own build system; see its README for details.

| Algorithm | Build |
|-----------|-------|
| GSI | Python version (`GSI.py`, `GSI_cpp/`): see `baseline_algorithms/GSI/README.md` |
| OLD_GSI | `cd baseline_algorithms/OLD_GSI && mkdir -p objs && make` (needs `external_libray/cub-1.8.0`) |
| T-DFS | `cd baseline_algorithms/tdfs && make` |
| VF2 | `cd baseline_algorithms/vf2lib && make` |
| VF3 | `cd baseline_algorithms/vf3lib && make` |
| VF3-parallel | `cd baseline_algorithms/vf3-parallel && make` |
| VF-GPU | `cd vf_gpu_published/VF-GPU && make` (`vfgpu` is the development version, same commands) |
| EGSM | `cd baseline_algorithms/EGSM && mkdir -p build && cd build && cmake .. && make` |
| FASTiso | `cd fastiso && mkdir -p build && cd build && cmake .. && make` |

### CUDA device query

```bash
nvcc query_device.cu -o query_device
./query_device
```

## 4. Generate query graphs

`utils/random_sampling.py` samples connected query graphs from a target graph;
`utils/delete_last_line.py` post-processes the generated query files.
They need Python 3 with `networkx`, `numpy` and `tqdm`.

```bash
cd utils
python random_sampling.py --data_in <target_graph_file> --query_path <output_query_dir>
python delete_last_line.py --query_path <output_query_dir>
```

`utils/generate_query.sh` runs both steps: set `TARGET_PATH` and `QUERY_PATH` at the top of the file first.

## 5. Check the benchmark results

```bash
python baseline_algorithms/cnt_results.py
```

It lists the VF3 configurations (JSON files in `JSON_FOLDER`, set at the top of the script)
that have not completed.

## Datasets

Datasets are not versioned; put them in the folder mounted on `/dataset`.

- [Enron](https://snap.stanford.edu/data/email-Enron.html)
- [Gowalla](https://snap.stanford.edu/data/loc-Gowalla.html)
- [delaunay_n13](https://sparse.tamu.edu/DIMACS10/delaunay_n13)
- [Road networks](https://snap.stanford.edu/data/#road)
- [delaunay](https://www.cc.gatech.edu/dimacs10/archive/delaunay.shtml)
- [kronecker](https://www.cc.gatech.edu/dimacs10/archive/kronecker.shtml)
- MIVIA: Biograph, [graphsdb](https://mivia.unisa.it/datasets/graph-database/arg-database/documentation/)
