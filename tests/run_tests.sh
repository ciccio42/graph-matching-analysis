#!/usr/bin/env bash
# Build every algorithm inside its Docker container and run it on the test files.
#
# Usage: tests/run_tests.sh [algorithm ...]
#   algorithms: query_device grass vf2 vf3 vf3p fastiso egsm tdfs gsi vfgpu vf-gpu
#   (default: all). Logs are written to tests/logs/<algorithm>.log
#
# Docker images (override with the environment variables below):
#   IMG_MAIN  (graph_matching, docker-files/Dockerfile, CUDA 10.2): query_device, GRASS, VF2, VF3, VF3-parallel
#   IMG_EGSM  (egsm, baseline_algorithms/EGSM/docker, CUDA 11.7):    EGSM, T-DFS
#   IMG_VFGPU (vfgpu_ssh, vfgpu/docker, CUDA 12.3):                  VF-GPU, vfgpu, GSI, FASTiso
#
# GPU_ARCH (default 61) is the CUDA architecture used to build GSI; TDFS_ARCH overrides
# the one used for T-DFS (default: the GPU's, at least 80).

set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMG_MAIN="${IMG_MAIN:-graph_matching}"
IMG_EGSM="${IMG_EGSM:-egsm}"
IMG_VFGPU="${IMG_VFGPU:-vfgpu_ssh}"
GPU_ARCH="${GPU_ARCH:-61}"
LOG_DIR="${ROOT}/tests/logs"
D=/graph-matching-analysis/tests/data   # test data path inside the container
mkdir -p "${LOG_DIR}"

# run_in <image> <log name> <script>: run <script> with bash in <image>, repo mounted on /graph-matching-analysis
run_in() {
    local image="$1" name="$2" script="$3"
    docker run --rm --gpus all \
        --user "$(id -u):$(id -g)" -e HOME=/tmp \
        -v "${ROOT}":/graph-matching-analysis -w /graph-matching-analysis \
        --entrypoint /bin/bash "${image}" -c "set -e; ${script}" \
        > "${LOG_DIR}/${name}.log" 2>&1
}

t_query_device() { run_in "$IMG_MAIN" query_device '
    nvcc query_device.cu -o query_device && ./query_device'; }

t_grass() { run_in "$IMG_MAIN" grass '
    cd baseline_algorithms/GRASS && mkdir -p obj && make clean >/dev/null 2>&1 || true
    make -j && ./GRASS.exe -gff -c '"$D"'/target.gfu '"$D"'/query.gfu'; }

t_vf2() { run_in "$IMG_MAIN" vf2 '
    cd baseline_algorithms/vf2lib && bash compile.sh
    # the driver ignores labels and prints every mapping followed by an empty line
    ./main.exe '"$D"'/query.grf '"$D"'/target.grf > /tmp/vf2.out
    echo "solutions (labels ignored): $(awk "/^Matching/{f=1;next} f&&/^\$/{c++} END{print c+0}" /tmp/vf2.out)"'; }

t_vf3() { run_in "$IMG_MAIN" vf3 '
    cd baseline_algorithms/vf3lib && mkdir -p bin && make vf3
    echo "--- node-induced";  ./bin/vf3 '"$D"'/query.grf '"$D"'/target.grf
    echo "--- edge-induced";  ./bin/vf3 '"$D"'/query.grf '"$D"'/target.grf -e'; }

t_vf3p() { run_in "$IMG_MAIN" vf3p '
    cd baseline_algorithms/vf3-parallel && mkdir -p bin && make
    # usage: <pattern> <target> <threads> <first cpu>; prints "<solutions> <time>" on the last line
    for v in vf3p1new vf3p2new; do echo; echo "--- $v (node-induced)"; ./bin/$v '"$D"'/query.grf '"$D"'/target.grf 4 0 | tail -n 1; done'; }

t_fastiso() { run_in "$IMG_VFGPU" fastiso '
    cd fastiso && cmake -S . -B build -DCMAKE_BUILD_TYPE=Release >/dev/null && cmake --build build -j
    echo "--- monomorphism"; ./build/bin/Release/FASTiso -A monomorphism -F grf -G '"$D"'/query.grf '"$D"'/target.grf
    echo "--- sub-iso";      ./build/bin/Release/FASTiso -A sub-iso -F grf -G '"$D"'/query.grf '"$D"'/target.grf'; }

t_egsm() { run_in "$IMG_EGSM" egsm '
    # built in /tmp: build/ is versioned in the EGSM repository
    cd baseline_algorithms/EGSM && cmake -S . -B /tmp/egsm-build -DCMAKE_BUILD_TYPE=Release >/dev/null && cmake --build /tmp/egsm-build -j
    /tmp/egsm-build/EGSM -q '"$D"'/query.egsm -d '"$D"'/target.egsm'; }

# T-DFS reads its own binary format: test on the data shipped with the repository.
# It needs compute capability >= 7.0 (__nanosleep): on older GPUs it is only compiled.
t_tdfs() {
    local cc; cc="$(nvidia-smi --query-gpu=compute_cap --format=csv,noheader -i 0 | tr -d .)"
    local arch="${TDFS_ARCH:-$(( cc >= 70 ? cc : 80 ))}"
    local run='./bin/lb.out ./data/bin_graph/com-youtube.ungraph/snap.txt ./data/pattern/1.g'
    (( cc < 70 )) && run="echo \"build OK; run skipped: GPU compute capability ${cc} < 70\""
    run_in "$IMG_EGSM" tdfs '
    cd baseline_algorithms/tdfs && (cd bliss && make -j >/dev/null) && (make clean >/dev/null 2>&1 || true)
    make OPTIONS="-arch=sm_'"$arch"' -Xptxas -v -maxrregcount 64 -Lbliss -lbliss" DEBUG=-O3
    '"$run"; }

# GSI is used through its Python wrapper (pybind11). It is built in a copy under /tmp, so the
# repository (which versions some build products) is not modified; pybind11 and networkx go in /tmp/py
t_gsi() { run_in "$IMG_VFGPU" gsi '
    pip3 install -q --target /tmp/py pybind11 networkx && export PYTHONPATH=/tmp/py
    mkdir -p /tmp/gsi && cp -r baseline_algorithms/GSI/GSI.py baseline_algorithms/GSI/GSI_cpp /tmp/gsi/
    cd /tmp/gsi/GSI_cpp && rm -f objs/*.o isomorphism*.so
    make "isomorphism$(python3-config --extension-suffix)" CUDA_PATH=/usr/local/cuda GPU_ARCHITECTURE=sm_'"$GPU_ARCH"'
    cd /graph-matching-analysis && GSI_DIR=/tmp/gsi python3 tests/gsi_test.py '"$D"'/query.gsi '"$D"'/target.gsi'; }

t_vf-gpu() { run_in "$IMG_VFGPU" vf-gpu '
    cd vf_gpu_published/VF-GPU && mkdir -p logs && make -B
    # usage: <query> <target> <W> <undirected 0|1> <induced 0|1> <enumerate only 0|1>
    echo "--- edge-induced"; ./vfgpu '"$D"'/query.grf '"$D"'/target.grf 100000000 1 0 1
    echo "--- node-induced"; ./vfgpu '"$D"'/query.grf '"$D"'/target.grf 100000000 1 1 1'; }

t_vfgpu() { run_in "$IMG_VFGPU" vfgpu '
    cd vfgpu && mkdir -p logs && make -B
    echo "--- edge-induced"; ./vfgpu '"$D"'/query.grf '"$D"'/target.grf 100000000 1 0 1
    echo "--- node-induced"; ./vfgpu '"$D"'/query.grf '"$D"'/target.grf 100000000 1 1 1'; }

ALL=(query_device grass vf2 vf3 vf3p fastiso egsm tdfs gsi vf-gpu vfgpu)
SELECTED=("${@:-${ALL[@]}}")

echo "Expected results:"; sed 's/^/  /' "${ROOT}/tests/data/expected.txt"
status=0
for t in "${SELECTED[@]}"; do
    printf '%-14s' "${t}"
    if "t_${t}"; then echo "OK";
    else echo "FAILED"; status=1; fi
    tail -n 6 "${LOG_DIR}/${t}.log" | sed 's/^/    | /'
done
exit ${status}
