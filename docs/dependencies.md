# Dependencies

The algorithms compared in this project are separate git repositories. They are
not versioned here: each one is cloned into the path given below, which is listed
in [.gitignore](../.gitignore). The same list, in machine-readable form, is in
[dependencies.txt](../dependencies.txt).

```bash
scripts/fetch_dependencies.sh            # clone all of them
scripts/fetch_dependencies.sh vf3lib     # clone only the entries whose path contains "vf3lib"
```

The script clones each repository on the branch given below and leaves alone a
repository that is already present.

## Algorithms

| Algorithm | Local path | Repository | Branch | Kind |
|-----------|------------|------------|--------|------|
| EGSM | `baseline_algorithms/EGSM` | https://github.com/ciccio42/EGSM | `main` | GPU (CUDA) |
| GSI | `baseline_algorithms/GSI` | https://github.com/ciccio42/GSI | `master` | GPU (CUDA + Python wrapper) |
| T-DFS | `baseline_algorithms/tdfs` | https://github.com/ciccio42/tdfs | `main` | GPU (CUDA, compute capability ≥ 7.0) |
| VF2 | `baseline_algorithms/vf2lib` | https://github.com/MiviaLab/vf2lib | `master` | CPU |
| VF3 | `baseline_algorithms/vf3lib` | https://github.com/MiviaLab/vf3lib | `master` | CPU |
| VF3-parallel | `baseline_algorithms/vf3-parallel` | https://github.com/MiviaLab/vf3-parallel | `master` | CPU, multi-thread |
| FASTiso | `fastiso` | https://gitlab.info.uqam.ca/cbe/fastiso | `FASTiso` | CPU |
| VF-GPU (development) | `vfgpu` | https://github.com/vincarlet/vfgpu | `valgrind_debug` | GPU (CUDA) |
| VF-GPU (published) | `vf_gpu_published/VF-GPU` | https://github.com/MiviaLab/VF-GPU | `main` | GPU (CUDA) |

GRASS is not a dependency: its modified sources are part of this repository
(`baseline_algorithms/GRASS`).

## Docker images

Each algorithm is built and run inside a container, with this repository mounted
on `/graph-matching-analysis`.

| Image | Dockerfile | CUDA / compiler | Used for |
|-------|------------|-----------------|----------|
| `graph_matching` | `docker-files/Dockerfile` | CUDA 10.2, gcc 7, CMake 3.21 | GRASS, VF2, VF3, VF3-parallel, `query_device` |
| `egsm` | `baseline_algorithms/EGSM/docker/Dockerfile` | CUDA 11.7, gcc 11, CMake 3.21 | EGSM, T-DFS |
| `vfgpu_ssh` | `vfgpu/docker/Dockerfile` (same as `vf_gpu_published/VF-GPU/docker`) | CUDA 12.3, gcc 11, CMake 3.22 | VF-GPU, vfgpu, GSI, FASTiso |

To build an image, run `source build_docker.sh` from the folder that contains its
Dockerfile; to start it, `source run_docker.sh`. Every `run_docker.sh` mounts this
repository on `/graph-matching-analysis` (its path is computed from the script location)
and `$DATASET_DIR` (default `/mnt/extra24g/frosa/dataset`) on `/dataset`. GSI and T-DFS also ship their own Dockerfiles (`gsi_image` with
CUDA 12.5, `tdfs` with CUDA 11.6), but the images above are enough to build and run them.

## Build and run

| Algorithm | Build (from the algorithm folder) | Run |
|-----------|-----------------------------------|-----|
| EGSM | `cmake -S . -B build && cmake --build build` | `./build/EGSM -q <query> -d <data>` |
| GSI | `cd GSI_cpp && make "isomorphism$(python3-config --extension-suffix)" CUDA_PATH=/usr/local/cuda GPU_ARCHITECTURE=sm_61` (needs `pip install pybind11 networkx`) | Python: `from GSI import initGPU, createGraph, findIsomorphism` (see `tests/gsi_test.py`) |
| T-DFS | `(cd bliss && make) && make OPTIONS="-arch=sm_80 -Xptxas -v -maxrregcount 64 -Lbliss -lbliss"` | `./bin/lb.out <data>/snap.txt <pattern>.g` (labelled), `./bin/ulb.out` (unlabelled) |
| VF2 | `bash compile.sh` | `./main.exe <query> <target>` |
| VF3 | `mkdir -p bin && make` | `./bin/vf3 <query> <target> [-e]` |
| VF3-parallel | `mkdir -p bin && make` | `./bin/vf3p2new <query> <target> <threads> <first cpu>` |
| FASTiso | `cmake -S . -B build && cmake --build build` | `./build/bin/Release/FASTiso -A monomorphism\|sub-iso -F grf -G <query> <target>` |
| VF-GPU, vfgpu | `mkdir -p logs && make` | `./vfgpu <query> <target> <W> <undirected 0\|1> <induced 0\|1> <enumerate only 0\|1>` |

Notes:

- **GPU architecture.** The Makefiles target `sm_61` (TITAN Xp), except T-DFS
  (`sm_80`) and the GSI shared library (`sm_86`). Change them to match your GPU.
- **GSI.** The `GSI.exe` target of `GSI_cpp/Makefile` (`main/run.cu`) does not compile
  against the current `Match` API: use the Python wrapper.
- **T-DFS** uses `__nanosleep`, so it runs only on GPUs with compute capability 7.0
  or higher. Its data graphs must be converted to its binary format with
  `graph_converter/` (see the T-DFS README).
- **VF-GPU** reads a sixth argument (`enumerate only`) that its README does not
  mention: without it the program crashes.
- **VF2.** The driver in `main.cc` ignores vertex labels and solves monomorphism
  (`VF2MonoState`).

## Results

The scripts that run the benchmarks and analyse the results are not in the
dependencies any more: they have been moved to `scripts/` of this repository
(see the README) and write to `results/`:

| Script (this repository) | Previous location | Writes / reads |
|--------------------------|-------------------|----------------|
| `scripts/VF3/*` | `baseline_algorithms/vf3lib/scripts/` | `results/VF3/json/<dataset>`, `results/VF3/logs` |
| `scripts/EGSM/*` | `baseline_algorithms/EGSM/scripts/` | `results/EGSM/json/<dataset>`, `results/EGSM/logs` |
| `scripts/VF-GPU/*` | `vfgpu/scripts/` (also in `vf_gpu_published/VF-GPU/scripts/`), `vfgpu/scripts/egsm_graphs_test/` | `results/VF-GPU/json/<dataset>`, `results/VF-GPU/logs` |
| `scripts/GSI/*` | copied from `OLD_GSI/python_scripts/` | `results/GSI/json/<dataset>`, `results/GSI/logs` |
| `scripts/analysis/*` | `vfgpu/scripts/` | read `results/*/json`, save figures in `results/VF-GPU/plots` |

The tools that generate or convert the input graphs (`vfgpu/scripts/graph_generation.py`,
`graphs_generation.ipynb`, `convert_*.py`, `*/conversion_scripts`) stay in the dependencies.
The removal of the moved files is a local change of the dependencies (`vf3lib`, `EGSM`,
`vfgpu`, `VF-GPU`): commit it in their repositories to keep it.

## Input formats

| Format | Algorithms | Test file |
|--------|------------|-----------|
| VF (`.grf`) | VF2, VF3, VF3-parallel, VF-GPU, vfgpu, FASTiso (`-F grf`) | `tests/data/*.grf` |
| EGSM (`t N M` / `v id label degree` / `e u v`) | EGSM | `tests/data/*.egsm` |
| GSI (`t # 0` / `v id label` / `e u v label`, labels ≥ 1) | GSI | `tests/data/*.gsi` |
| RI (`.gfu`) | GRASS | `tests/data/*.gfu` |
| T-DFS binary (`snap.txt.*.bin`) and pattern `.g` | T-DFS | shipped in `baseline_algorithms/tdfs/data` |

Converters from the VF format are in the dependencies:
`baseline_algorithms/EGSM/conversion_scripts/from_vf_to_egsm.py`,
`baseline_algorithms/GSI/conversion_scripts/from_vf_to_gsi.py`,
`baseline_algorithms/tdfs/convertion_scripts/convert_vf_to_tdfs.py`.
