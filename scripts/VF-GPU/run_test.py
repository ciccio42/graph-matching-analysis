
import argparse
import glob
import os
from collections import OrderedDict
import subprocess
import time
import json
import psutil

# Benchmark results are written to <graph-matching-analysis>/results/VF-GPU/{json,logs}
# (set the environment variable GMA_RESULTS_DIR to use another folder)
RESULTS_DIR = os.environ.get(
    "GMA_RESULTS_DIR",
    os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "results", "VF-GPU"))
JSON_DIR = os.path.join(RESULTS_DIR, "json")
LOGS_DIR = os.path.join(RESULTS_DIR, "logs")
import os
import random

QUERY_SIZE = [64]
DATABASE_LIST = ['DBLP', 'web_Google', 'live_journal']
LABEL_SIZE = ['original_labels', 'label_64', 'label_32', 'label_16', 'label_8', 'label_4', 'label_2']
# 
TIMEOUT_MAX = 3600 # 1 hrs


def run_vf3gpu(exe_path: str, res_dir: str, log_file: str, error_file: str, query_path: str, target_path: str, results_dict: dict, args: list, query_size: str, query_indx: str, labels: str):
    print("Running VF3-GPU")
    command = [exe_path, query_path, target_path] + args
    # query_size = query_path.split('/')[3]    
    # query_indx = query_path.split('/')[-1].split('.')[0].split('_')[-2] if 'original_labels' not in query_path else query_path.split('/')[-1].split('.')[0].split('_')[-1]
    # labels = query_path.split('/')[-1].split('.')[0].split('_')[-1] if 'original_labels' not in query_path else 'original_labels'
    
    if query_size not in results_dict:
        results_dict[query_size] = OrderedDict()
    
    if query_indx not in results_dict[query_size]:
        results_dict[query_size][query_indx] = OrderedDict()
        
    if labels not in results_dict[query_size][query_indx]:
        results_dict[query_size][query_indx][labels] = OrderedDict()    
    
    # print(command)
    process = subprocess.Popen(command, stdout = open(log_file, "w"), stderr = open(error_file, 'w'))

    try:
        print(f"Running with timeout {TIMEOUT_MAX}") 
        _, _ = process.communicate(timeout=TIMEOUT_MAX)
        print("Completed")
        # print(stderr)
        if process.returncode == 0:
            print("Completed check the results")
            with open(log_file, 'r') as f:
                rows = f.readlines()
                
            for indx, row in enumerate(rows):
                print(row)
                if 'Total Matching Time' in row:
                    running_time = float(row.split('Total Matching Time: ')[-1].split(' ')[0])/1000 
                    print(f"Running Time: {running_time}")
                if 'Total Number of Solution' in row:
                    num_sol = int(row.split("Total Number of Solution: ")[-1].split('\n')[0])
                    print(f"Number of Solutions: {num_sol}")
                if 'Total Split Count Exceeded' in row:
                    split_exceeded = int(row.split("Total Split Count Exceeded: ")[-1].split('\n')[0])
                    print(f"Split Count Exceeded: {split_exceeded}")
                
            results_dict[query_size][query_indx][labels]['success'] = 1    
            results_dict[query_size][query_indx][labels]['num_sol'] = num_sol
            results_dict[query_size][query_indx][labels]['running_time'] = running_time
            results_dict[query_size][query_indx][labels]['split_exceeded'] = split_exceeded
            print('Updating results')
            
        else:
            
            with open(error_file, 'r') as f:
                rows = f.readlines()
            print(f"Error in execution {rows}")
            error_str = ''
            for row in rows:
                error_str += row
                
            print(f"Error info {error_str}")   
            
            results_dict[query_size][query_indx][labels]['success'] = 0
            results_dict[query_size][query_indx][labels]['error_info'] = error_str     
            
    except subprocess.TimeoutExpired as e:
        print(f"Error: {e}")
        results_dict[query_size][query_indx][labels]['success'] = 0
        results_dict[query_size][query_indx][labels]['error_info'] = 'Timeout'
        print('Terminating process')
        process = psutil.Process(process.pid)
        for proc in process.children(recursive=True):
            proc.kill()
        process.kill()
        
    # update RESULTS
    algo_prop = log_file.split('/')[-1].split('.')[0].split('log_')[-1]
    print(f"Algo prop: {algo_prop}")
    with open(os.path.join(res_dir, f"{algo_prop}.json"), 'w') as f:
        json.dump(results_dict, f)
    
    return results_dict
   
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--database_folder', type=str,
                        default='/dataset/DBLP')
    parser.add_argument('--dataset_name', type=str,
                        default='DBLP')
    parser.add_argument('--bin_path', type=str, default='/graph-matching-analysis/vfgpu/vfgpu')
    parser.add_argument('--resume', type=bool, default=False)
    parser.add_argument('--resume_file', type=str, default='')
    parser.add_argument('--node_induced', type=int, default=1)
    parser.add_argument('--graphs_induced', type=int, default=1)
    parser.add_argument('--W', type=int, default=100000000)
    parser.add_argument('--undirected', type=int, default=1)
    parser.add_argument('--query_size', type=int, default=64)
    parser.add_argument('--cuda_indx', type=int, default=1)
    parser.add_argument('--sample_queries', type=int, default=0)
    parser.add_argument('--run_on_sampled_queries_set', type=int, default=0)
    parser.add_argument('--enumerate_only', type=int, default=0)
    
    args = parser.parse_args()
    
    # get the paths to query graphs
    print(f"Dataset name {args.dataset_name} - Unidirected {args.undirected} - Node Induced {args.node_induced} - Graphs Induced {args.graphs_induced} - Enumerate only {args.enumerate_only}")
    
    os.environ['CUDA_VISIBLE_DEVICES'] = f"{args.cuda_indx}"
    
    results_dict = OrderedDict()
    if args.resume:
        with open(args.resume_file, 'r') as f:
            results_dict = json.load(f, object_pairs_hook=OrderedDict)
        
        
    os.makedirs(args.dataset_name, exist_ok=True)
    
    print(f"Testing Query Size: {args.query_size}")
    if args.dataset_name in DATABASE_LIST:
        query_folder = f"{args.database_folder}/{args.query_size}"
        if args.graphs_induced:
            query_folder = f"{query_folder}/node_induced"
        else:
            query_folder = f"{query_folder}/edge_induced"
        # query_folder = f"{query_folder}/node_induced"
        LABEL_SIZE = ['original_labels', 'label_64', 'label_32', 'label_16', 'label_8', 'label_4', 'label_2']
    elif args.dataset_name == 'enron' or args.dataset_name == 'dblp':
        query_folder = os.path.join(args.database_folder, "query_graph", f"{args.query_size}")
        LABEL_SIZE = ['-1']
    
    
    # # create log file 
    log_file = os.path.join(LOGS_DIR, f"log_{args.dataset_name}_graphs_induced_{args.graphs_induced}_node_induced_{args.node_induced}_W_{args.W}_undirected_{args.undirected}_query_size_{args.query_size}_enumerate_only_{args.enumerate_only}.txt")
    
    error_file = os.path.join(LOGS_DIR, f"log_{args.dataset_name}_graphs_induced_{args.graphs_induced}_node_induced_{args.node_induced}_W_{args.W}_undirected_{args.undirected}_query_size_{args.query_size}_enumerate_only_{args.enumerate_only}_graphs_error.txt")
    
    res_dir = os.path.join(JSON_DIR, args.dataset_name)
    os.makedirs(res_dir, exist_ok=True)
    os.makedirs(LOGS_DIR, exist_ok=True)
    
    for label_indx, label_size in enumerate(LABEL_SIZE):
        print(f"\tTesting Label Size: {label_size}")
        final_query_folder = f"{query_folder}/{label_size}" if label_size != '-1' else query_folder
        
        if 'dblp' not in args.dataset_name:
            query_files = glob.glob(f"{final_query_folder}/*.sub.grf")
            # order query_files based on the query indx
            query_files.sort(key=lambda x: int(x.split('/')[-1].split('.')[0].split('_')[-2]) if 'original_labels' not in x else int(x.split('/')[-1].split('.')[0].split('_')[-1]))
        else:
            query_files = glob.glob(f"{final_query_folder}/*")
            query_files.sort(key=lambda x: int(x.split('/')[-1].split('.')[0].split('_')[-1]))
        
        print(query_files)
        
        # data file path
        if args.dataset_name in DATABASE_LIST:
            if 'original_labels' in label_size:
                data_path = f"{args.database_folder}/data.grf"
            else:
                label_num = int(label_size.split('_')[-1])
                data_path = f"{args.database_folder}/data_{label_num}.grf"
        else:
            data_path = f"{args.database_folder}/data.graph"
            
        # select 10 queries randomly
        if args.sample_queries and label_size == 'original_labels':
            # check if the selected_queries.txt file exists
            if os.path.exists(f'selected_queries_{args.dataset_name}_{args.query_size}.txt') and args.run_on_sampled_queries_set:
                with open(f'selected_queries_{args.dataset_name}_{args.query_size}.txt', 'r') as f:
                    lines = f.readlines()
                    query_files = [line.strip() for line in lines]
                # print(f"Running on the selected queries {query_files}")
            else:
                print("Selecting 10 random queries")
                random.seed(42)
                selected_indices = random.sample(range(len(query_files)), 10)
                selected_indices.sort()
                print(f"Selected indices {selected_indices}")
                query_files = [query_files[i] for i in selected_indices]
                with open(f'selected_queries_{args.dataset_name}_{args.query_size}.txt', 'a') as f:
                    # f.write(f"\nLabel size: {label_size}\n")
                    for qf in query_files:
                        f.write(f"{qf}\n")

        if args.run_on_sampled_queries_set:
            print("Running only on the sampled queries set")
            query_files = []
            with open(f'selected_queries_{args.dataset_name}_{args.query_size}.txt', 'r') as f:
                lines = f.readlines()
                for line in lines:
                    if label_size != 'original_labels':
                        query_file = line.replace('original_labels', label_size)
                        query_file = query_file.replace('.sub.grf', f'_{int(label_size.split("_")[-1])}.sub.grf').strip()
                    else:
                        query_file = line.strip()
                    query_files.append(query_file)
        
                          
        for idx, query_file in enumerate(query_files):
            
            qs = query_file.split('/')[-4] if args.dataset_name in DATABASE_LIST else query_file.split('/')[-2]
            if args.dataset_name in DATABASE_LIST:
                qi = query_file.split('/')[-1].split('.')[0].split('_')[-2] if 'original_labels' not in query_file else query_file.split('/')[-1].split('.')[0].split('_')[-1] 
                
                lab_size = query_file.split('/')[-1].split('.')[0].split('_')[-1] if 'original_labels' not in query_file else 'original_labels'
            elif args.dataset_name == 'enron' or args.dataset_name == 'dblp':
                qi = query_file.split('/')[-1].split('.')[0].split('_')[-1]
                lab_size = query_file.split('/')[-4].split('_')[-1]
              
            print(f"\t\tQuery: {qs} - {qi} - {lab_size}")
            
            if qs in results_dict.keys() and qi in results_dict[qs].keys() and lab_size in results_dict[qs][qi].keys():
                print(f"\t\tQuery: {query_file} already tested")
            else:
                # check for the previous label size
                if args.dataset_name in DATABASE_LIST:
                    previous_label = LABEL_SIZE[label_indx - 1] if label_indx > 0 else None
                    if previous_label is not None:
                        previsous_label_size = previous_label.split('_')[-1]
                    
                    if qs in results_dict.keys() and qi in results_dict[qs].keys() and previsous_label_size in results_dict[qs][qi].keys():
                        
                        if results_dict[qs][qi][previsous_label_size]['success'] == 0 and "Timeout" in results_dict[qs][qi][previsous_label_size]['error_info']:
                            print(f"\t\t\tQuery: {query_file} failed with previous label size for timeout")
                
                            # update the results
                            print(f"\t\t\tQuery: {query_file} failed with previous label size for timeout")
                            results_dict[qs][qi][lab_size] = OrderedDict()
                            results_dict[qs][qi][lab_size]['success'] = 0
                            results_dict[qs][qi][lab_size]['error_info'] = 'Timeout'
                           
                            algo_prop = log_file.split('/')[-1].split('.')[0].split('log_')[-1]
                            with open(os.path.join(res_dir, f"{algo_prop}.json"), 'w') as f:
                                json.dump(results_dict, f)                          
                            continue
                    
                
                print(f"\t\tTesting Query: {query_file}")
                print(f"\t\tData File: {data_path}")
                args_vf = []
                args_vf.append(f"{args.W}")
                args_vf.append(f'{int(args.undirected)}')
                args_vf.append(f'{int(args.node_induced)}')
                args_vf.append(f'{int(args.enumerate_only)}')
                
                

                # print(log_file)
                print(f"args_vf {args_vf}")
                results_dict = run_vf3gpu(exe_path=args.bin_path,
                            res_dir = res_dir,
                            log_file=log_file, 
                            error_file = error_file,
                            query_path=query_file, 
                            target_path=data_path, 
                            args=args_vf,
                            results_dict=results_dict,
                            query_size=qs, 
                            query_indx=qi,
                            labels=lab_size
                         )
                
                
                
     
   
                
                
            
                        
