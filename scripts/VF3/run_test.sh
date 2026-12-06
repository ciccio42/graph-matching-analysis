#!/bin/bash
# run from the folder of this script
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1
#### ---- Node Induced ---- ####
DATASET_NAME=live_journal

# QUERY SIZE 64
# RUN VF3-Light
# taskset -c 0 python3 run_test.py \
#     --database_foder="/dataset/${DATASET_NAME}" \
#     --dataset_name="${DATASET_NAME}" \
#     --undirected=0 \
#     --query_size=64 \
#     --light=1 \
#     --edge_induced=0 \
#     --resume=1 \
#     --resume_file="/graph-matching-analysis/results/VF3/json/live_journal/live_journal_graphs_induced_1_node_induced_True_undirected_0_vf_light_1_query_size_64.json" &

# # RUN VF3
# taskset -c 1 python3 run_test.py \
#     --database_foder="/dataset/${DATASET_NAME}" \
#     --dataset_name="${DATASET_NAME}" \
#     --undirected=0 \
#     --query_size=64 \
#     --light=0 \
#     --edge_induced=0 \
#     --resume=1 \
#     --resume_file="/graph-matching-analysis/results/VF3/json/live_journal/live_journal_graphs_induced_1_node_induced_True_undirected_0_vf_light_0_query_size_64.json" &

# QUERY SIZE 32
# RUN VF3-Light
# taskset -c 0 python3 run_test.py \
#     --database_foder="/dataset/${DATASET_NAME}" \
#     --dataset_name="${DATASET_NAME}" \
#     --undirected=0 \
#     --query_size=32 \
#     --light=1 \
#     --edge_induced=0 \
#     --resume=1 \
#     --resume_file="/graph-matching-analysis/results/VF3/json/live_journal/live_journal_graphs_induced_1_node_induced_True_undirected_0_vf_light_1_query_size_32.json" &

# # RUN VF3
# taskset -c 1 python3 run_test.py \
#     --database_foder="/dataset/${DATASET_NAME}" \
#     --dataset_name="${DATASET_NAME}" \
#     --undirected=0 \
#     --query_size=32 \
#     --light=0 \
#     --edge_induced=0 \
#     --resume=1 \
#     --resume_file="/graph-matching-analysis/results/VF3/json/live_journal/live_journal_graphs_induced_1_node_induced_True_undirected_0_vf_light_0_query_size_32.json" &

# QUERY SIZE 16
# RUN VF3-Light
# taskset -c 0 python3 run_test.py \
#     --database_foder="/dataset/${DATASET_NAME}" \
#     --dataset_name="${DATASET_NAME}" \
#     --undirected=0 \
#     --query_size=16 \
#     --light=1 \
#     --edge_induced=0 \
#     --edge_induced=0 &

# # RUN VF3
# taskset -c 1 python3 run_test.py \
#     --database_foder="/dataset/${DATASET_NAME}" \
#     --dataset_name="${DATASET_NAME}" \
#     --undirected=0 \
#     --query_size=16 \
#     --light=0 \
#     --edge_induced=0 \

# QUERY SIZE 8
# RUN VF3-Light
taskset -c 0 python3 run_test.py \
    --database_foder="/dataset/${DATASET_NAME}" \
    --dataset_name="${DATASET_NAME}" \
    --undirected=0 \
    --query_size=8 \
    --light=1 \
    --edge_induced=0 &

# # RUN VF3
taskset -c 1 python3 run_test.py \
    --database_foder="/dataset/${DATASET_NAME}" \
    --dataset_name="${DATASET_NAME}" \
    --undirected=0 \
    --query_size=8 \
    --light=0 \
    --edge_induced=0 &

