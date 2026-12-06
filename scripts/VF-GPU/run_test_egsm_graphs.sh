#!/usr/bin/env bash
# run from the folder of this script
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1

DATASET_NAME="dblp"

taskset -c 7 python3 run_test_egsm_graphs.py \
    --bin_path=/graph-matching-analysis/vfgpu/vfgpu \
    --database_root=/dataset/EGSM_GRAPHS \
    --dataset_name="${DATASET_NAME}" \
    --format_folder=VF_format \
    --label=16 \
    --node_induced=0 \
    --undirected=1 \
    --graphs_induced=1 \
    --W=20971520 \
    --query_size=12 \
    --cuda_indx=0
