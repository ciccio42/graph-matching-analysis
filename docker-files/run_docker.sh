#! /bin/bash
# Run the container, mounting the repository on /graph-matching-analysis
# and the dataset folder on /dataset.
# Usage: source run_docker.sh [dataset_dir]   (default: $DATASET_DIR or /mnt/extra24g/frosa/dataset)

DOCKER_NAME="graph_matching"
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATASET_DIR="${1:-${DATASET_DIR:-/mnt/extra24g/frosa/dataset}}"

docker rm -f ${DOCKER_NAME}

docker run --name ${DOCKER_NAME} --rm \
            -v "${REPO_DIR}":/graph-matching-analysis \
            -v "${DATASET_DIR}":/dataset \
            --gpus all \
            -it \
            --detach-keys=ctrl-d \
            ${DOCKER_NAME} /bin/bash
