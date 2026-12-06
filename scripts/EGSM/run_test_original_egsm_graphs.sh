#!/bin/bash
# run from the folder of this script
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1

DATASET_NAME="dblp"

# #### EGSM Query ####
taskset -c 7 python3 run_test_original_egsm_graphs.py \
    --bin_path=../../baseline_algorithms/EGSM/build/EGSM \
    --database_root=/dataset/EGSM_GRAPHS \
    --dataset_name=${DATASET_NAME} \
    --label=16 \
    --query_size=12 \
    --cuda_indx=0 \


