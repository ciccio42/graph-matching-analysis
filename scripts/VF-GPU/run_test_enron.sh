#!/bin/bash
# run from the folder of this script
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1
taskset -c 6 python3 run_test.py \
    --database_foder=/dataset/EGSM_datasets_and_querysets/dblp/label_16 \
    --dataset_name=dblp \
    --node_induced=0 \
    --graphs_induced=True \
    --W=100000000 \
    --undirected=True \
    --query_size=12 \
    --cuda_indx=3 \
    --resume=True \
    --resume_file="/graph-matching-analysis/results/VF-GPU/json/dblp_graphs_induced_True_node_induced_0_W_100000000_undirected_True_query_size_12.json"

taskset -c 6 python3 run_test.py \
    --database_foder=/dataset/EGSM_datasets_and_querysets/enron/label_16 \
    --dataset_name=enron \
    --node_induced=0 \
    --graphs_induced=True \
    --W=100000000 \
    --undirected=True \
    --query_size=8 \
    --cuda_indx=3 \
    --resume=True \
    --resume_file="/graph-matching-analysis/results/VF-GPU/json/enron_graphs_induced_True_node_induced_0_W_100000000_undirected_True_query_size_8.json"

taskset -c 6 python3 run_test.py \
    --database_foder=/dataset/EGSM_datasets_and_querysets/enron/label_16 \
    --dataset_name=enron \
    --node_induced=0 \
    --graphs_induced=True \
    --W=100000000 \
    --undirected=True \
    --query_size=10 \
    --cuda_indx=3 \
    --resume=True \
    --resume_file="/graph-matching-analysis/results/VF-GPU/json/enron_graphs_induced_True_node_induced_0_W_100000000_undirected_True_query_size_10.json"

taskset -c 6 python3 run_test.py \
    --database_foder=/dataset/EGSM_datasets_and_querysets/enron/label_16 \
    --dataset_name=enron \
    --node_induced=0 \
    --graphs_induced=True \
    --W=100000000 \
    --undirected=True \
    --query_size=12 \
    --cuda_indx=3 \
    --resume=True \
    --resume_file="/graph-matching-analysis/results/VF-GPU/json/enron_graphs_induced_True_node_induced_0_W_100000000_undirected_True_query_size_12.json"

taskset -c 6 python3 run_test.py \
    --database_foder=/dataset/EGSM_datasets_and_querysets/enron/label_16 \
    --dataset_name=enron \
    --node_induced=0 \
    --graphs_induced=True \
    --W=100000000 \
    --undirected=True \
    --query_size=14 \
    --cuda_indx=3
# --resume=True \
# --resume_file="/graph-matching-analysis/results/VF-GPU/json/enron_graphs_induced_True_node_induced_0_W_100000000_undirected_True_query_size_14.json"

taskset -c 6 python3 run_test.py \
    --database_foder=/dataset/EGSM_datasets_and_querysets/enron/label_16 \
    --dataset_name=enron \
    --node_induced=0 \
    --graphs_induced=True \
    --W=100000000 \
    --undirected=True \
    --query_size=16 \
    --cuda_indx=3
# --resume=True \
# --resume_file="/graph-matching-analysis/results/VF-GPU/json/enron_graphs_induced_True_node_induced_0_W_100000000_undirected_True_query_size_16.json"
