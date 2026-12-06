#!/bin/bash
# run from the folder of this script
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1

DATASET_NAME="DBLP"

taskset -c 7 python3 run_test.py \
    --database_folder="/dataset/${DATASET_NAME}/EGSM_format" \
    --dataset_name=${DATASET_NAME} \
    --query_size=8 \
    --cuda_indx=0 \
    --resume=1 \
    --resume_file=/graph-matching-analysis/results/EGSM/json/DBLP_query_size_8.json

taskset -c 7 python3 run_test.py \
    --database_folder="/dataset/${DATASET_NAME}/EGSM_format" \
    --dataset_name=${DATASET_NAME} \
    --query_size=16 \
    --cuda_indx=0 \
    --resume=0


# taskset -c 7 python3 run_test.py \
#     --database_folder="/dataset/${DATASET_NAME}/EGSM_format" \
#     --dataset_name=${DATASET_NAME} \
#     --query_size=32 \
#     --cuda_indx=0 \
#     --resume=0

# taskset -c 7 python3 run_test.py \
#     --database_folder="/dataset/${DATASET_NAME}/EGSM_format" \
#     --dataset_name=${DATASET_NAME} \
#     --query_size=64 \
#     --cuda_indx=0



