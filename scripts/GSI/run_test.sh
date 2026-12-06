#!/bin/bash
# run from the folder of this script
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1
# QUERY_SIZE
DATASET_NAME=live_journal

taskset -c 7 python3 run_test.py \
    --database_foder=/dataset/$DATASET_NAME/GSI_format \
    --dataset_name=$DATASET_NAME \
    --query_size=64 \
    --filter=0 \
    --resume=True \
    --resume_file=/graph-matching-analysis/results/GSI/json/live_journal/live_journal_query_size_64_filter_0.json

taskset -c 7 python3 run_test.py \
    --database_foder=/dataset/$DATASET_NAME/GSI_format \
    --dataset_name=$DATASET_NAME \
    --query_size=32 \
    --filter=0 \
    --resume=True \
    --resume_file=/graph-matching-analysis/results/GSI/json/live_journal/live_journal_query_size_32_filter_0.json

taskset -c 7 python3 run_test.py \
    --database_foder=/dataset/$DATASET_NAME/GSI_format \
    --dataset_name=$DATASET_NAME \
    --query_size=16 \
    --filter=0 \
    --resume=True \
    --resume_file=/graph-matching-analysis/results/GSI/json/live_journal/live_journal_query_size_16_filter_0.json

taskset -c 7 python3 run_test.py \
    --database_foder=/dataset/$DATASET_NAME/GSI_format \
    --dataset_name=$DATASET_NAME \
    --query_size=8 \
    --filter=0 \
    --resume=True \
    --resume_file=/graph-matching-analysis/results/GSI/json/live_journal/live_journal_query_size_8_filter_0.json


taskset -c 7 python3 run_test.py \
    --database_foder=/dataset/$DATASET_NAME/GSI_format \
    --dataset_name=$DATASET_NAME \
    --query_size=64 \
    --filter=1 \
    --resume=True \
    --resume_file=/graph-matching-analysis/results/GSI/json/live_journal/live_journal_query_size_64_filter_1.json

taskset -c 7 python3 run_test.py \
    --database_foder=/dataset/$DATASET_NAME/GSI_format \
    --dataset_name=$DATASET_NAME \
    --query_size=32 \
    --filter=1

taskset -c 7 python3 run_test.py \
    --database_foder=/dataset/$DATASET_NAME/GSI_format \
    --dataset_name=$DATASET_NAME \
    --query_size=16 \
    --filter=1

taskset -c 7 python3 run_test.py \
    --database_foder=/dataset/$DATASET_NAME/GSI_format \
    --dataset_name=$DATASET_NAME \
    --query_size=8 \
    --filter=1

