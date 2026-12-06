#python3
import argparse
import glob
import os
from collections import OrderedDict
import json

def compute_stats(file_path, stats_dict):
    # open file
    with open(file_path) as f:
        print(f"Processing file: {file_path.split('/')[-1]}")
        graph_name = file_path.split('/')[-1]
        stats_dict[graph_name] = {}
        stats_dict[graph_name]['num_nodes'] = 0
        stats_dict[graph_name]['num_edges'] = 0
        stats_dict[graph_name]['density'] = 0
        
        # read lines
        lines = f.readlines()
        
        for i, line in enumerate(lines):
            if  i==0:
                stats_dict[graph_name]['num_nodes'] = int(line)
            if i<stats_dict[graph_name]['num_nodes']:
                pass
            if i>stats_dict[graph_name]['num_nodes'] and len(line.split(' ')) == 1:
                stats_dict[graph_name]['num_edges'] += int(line.split('\n')[0])
                
        # compute density
        stats_dict[graph_name]['density'] = stats_dict[graph_name]['num_edges']/(stats_dict[graph_name]['num_nodes']*(stats_dict[graph_name]['num_nodes']-1))
        
        print(f"\tNumber of nodes: {stats_dict[graph_name]['num_nodes']}")
        print(f"\tNumber of edges: {stats_dict[graph_name]['num_edges']}")
        print(f"\tDensity: {stats_dict[graph_name]['density']}")
        print("\n")
               
if __name__  == '__main__':
    
    parser = argparse.ArgumentParser()
    parser.add_argument('--path_to_graphs', type=str,
                        default=os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', 'vfgpu', 'test', 'final_test'))
    args = parser.parse_args()
    
    
    # load  graphs
    graphs = glob.glob(os.path.join(args.path_to_graphs, '*.grf') )
    
    patter_graphs_list = []
    query_graphs_list = []
    for graph in graphs:
        if '.sub.' in graph:
            query_graphs_list.append(graph)
        else:  
            patter_graphs_list.append(graph)
            
    print(f"Number of query graphs: {len(query_graphs_list)}")
    print(f"Number of pattern graphs: {len(patter_graphs_list)}")
    
    
    
    query_graphs_stats = OrderedDict()
    patter_graphs_stats = OrderedDict()
    
    # compute stats for query graphs
    for query_graph in query_graphs_list:
        compute_stats(file_path=query_graph, stats_dict=query_graphs_stats)
    
    # compute stats for pattern graphs 
    for patter_graph in patter_graphs_list:
        compute_stats(file_path=patter_graph, stats_dict=patter_graphs_stats)
        
    print("Saving stats to file...")
    with open('query_stats.json', 'w') as f:
        json.dump(query_graphs_stats, f)
        
    with open('patter_stats.json', 'w') as f:
        json.dump(patter_graphs_stats, f)