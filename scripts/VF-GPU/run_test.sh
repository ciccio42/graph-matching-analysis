#!/bin/bash
# run from the folder of this script
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1
DATASET_NAME="DBLP"

taskset -c 7 python3 run_test.py \
    --node_induced=0 \
    --undirected=1 \
    --graphs_induced=1 \
    --database_folder="/dataset/${DATASET_NAME}" \
    --dataset_name="$DATASET_NAME" \
    --W=20971520 \
    --query_size=16 \
    --cuda_indx=0 \
    --sample_queries=0 \
    --run_on_sampled_queries_set=0 \
    --enumerate_only=1
   
# taskset -c 7 python3 run_test.py \
#     --node_induced=0 \
#     --undirected=0 \
#     --graphs_induced=1 \
#     --database_folder="/dataset/$DATASET_NAME" \
#     --dataset_name="$DATASET_NAME" \
#     --W=20971520 \
#     --query_size=16 \
#     --cuda_indx=0 \
#     --sample_queries=0 \
#     --run_on_sampled_queries_set=0

# taskset -c 7 python3 run_test.py \
#     --node_induced=0 \
#     --undirected=0 \
#     --graphs_induced=1 \
#     --database_folder="/dataset/$DATASET_NAME" \
#     --dataset_name="$DATASET_NAME" \
#     --W=20971520 \
#     --query_size=32 \
#     --cuda_indx=0 \
#     --sample_queries=0 \
#     --run_on_sampled_queries_set=0

# taskset -c 7 python3 run_test.py \
#     --node_induced=0 \
#     --undirected=0 \
#     --graphs_induced=1 \
#     --database_folder="/dataset/$DATASET_NAME" \
#     --dataset_name="$DATASET_NAME" \
#     --W=20971520 \
#     --query_size=64 \
#     --cuda_indx=0 \
#     --sample_queries=0 \
#     --run_on_sampled_queries_set=0 \
#     --resume=1 \
#     --resume_file="/graph-matching-analysis/results/VF-GPU/json/web_Google/web_Google_graphs_induced_1_node_induced_0_W_20971520_undirected_0_query_size_64.json"




