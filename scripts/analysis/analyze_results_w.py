import glob
import json
import numpy as np
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import rcParams
rcParams.update({'figure.autolayout': False})

FONT_SIZE = 14
AXIS_FONT = {'size': FONT_SIZE}
LABEL_FONT = {'size': FONT_SIZE}

graph_induced = 1
node_induced = 1
undirected = 1
query_size_list = [64, 32, 16]
w_list = [3840, 61440,  20971520] #[20971520, 61440, 3840]
import os
# graph-matching-analysis root and folders of the VF-GPU results
BASE_PATH = os.path.abspath(os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", ".."))
JSON_DIR = os.path.join(BASE_PATH, "results", "VF-GPU", "json")
PLOTS_DIR = os.path.join(BASE_PATH, "results", "VF-GPU", "plots")
os.makedirs(os.path.join(PLOTS_DIR, "combined_plots"), exist_ok=True)
path_to_json_folder = os.path.join(JSON_DIR, "DBLP_no_enumerate_flag", "w_estimation")

# read results
result_dict = dict()
json_files = glob.glob(f"{path_to_json_folder}/*.json")
for jf in json_files:
    print(f"File: {jf}")
    qs  = int(jf.split("query_size_")[-1].split(".")[0])
    print(f"\tQuery: {qs}")
    if qs in query_size_list:
        if qs not in result_dict:
            result_dict[qs] = dict()

        w = int(jf.split("W_")[-1].split("_undirected")[0])
        print(f"\t\tW: {w}")
       
        if w in w_list:
            if w not in result_dict[qs]:
                result_dict[qs][w] = dict()
            
            # read json file
            with open(jf, "r") as f:
                result = json.load(f)
                
                for query_indx in result[f"{qs}"]:
                    if query_indx not in result_dict[qs][w]:
                        result_dict[qs][w][query_indx] = dict()

                    for label_size in result[f"{qs}"][f"{query_indx}"]:
                        if label_size not in result_dict[qs][w][query_indx]:
                            result_dict[qs][w][query_indx][label_size] = dict()
                            
                            
                        # get results
                        success = result[f"{qs}"][f"{query_indx}"][f"{label_size}"]["success"]
                        if success:
                            result_dict[qs][w][query_indx][label_size]["success"] = 1
                            result_dict[qs][w][query_indx][label_size]["num_sol"] = result[f"{qs}"][f"{query_indx}"][f"{label_size}"]["num_sol"]
                            result_dict[qs][w][query_indx][label_size]["running_time"] = result[f"{qs}"][f"{query_indx}"][f"{label_size}"]["running_time"]
                            result_dict[qs][w][query_indx][label_size]["split_exceeded"] = result[f"{qs}"][f"{query_indx}"][f"{label_size}"]["split_exceeded"]
                        else:
                            result_dict[qs][w][query_indx][label_size]["success"] = 0
                            result_dict[qs][w][query_indx][label_size]["error_info"] = result[f"{qs}"][f"{query_indx}"][f"{label_size}"]["error_info"]


# Find the queries solved for all w and label sizes
solved_qs_qi_ls = dict() 
timeout_cnt = dict()
coverage_cnt = dict()

for qs in result_dict.keys():
    # print(f"Query size: {qs}")
    
    solved_qs_qi_ls[qs] = dict()
    
    qi_indx_list = list(result_dict[qs][w_list[0]].keys())
    label_list = list(result_dict[qs][w_list[0]][qi_indx_list[0]].keys())
    # print(f"\tFor qs={qs}, found {qi_indx_list} query indices")
    # print(f"\tFor qs={qs}, found {label_list} label sizes")
    
    for qi_indx in qi_indx_list:
        solved_qs_qi_ls[qs][qi_indx] = dict()
        
        for label_size in label_list:
            if label_size == "2":
                print(f"Qs: {qs}, Query index: {qi_indx}, Label size: {label_size}")
            # check if solved for all w
            solved = True
            for w in w_list:
                if result_dict[qs][w][qi_indx][label_size]["success"] == 0:
                    if label_size == "2":
                        print(f"\tNot solved for w={w}, error: {result_dict[qs][w][qi_indx][label_size]['error_info']}")
                    solved = False
                    if result_dict[qs][w][qi_indx][label_size]["error_info"] == "Timeout":
                        if qs not in timeout_cnt.keys():
                            timeout_cnt[qs] = dict()
                        if label_size not in timeout_cnt[qs].keys():
                            timeout_cnt[qs][label_size] = dict()
                        if w not in timeout_cnt[qs][label_size].keys():
                            timeout_cnt[qs][label_size][w] = 0
                        timeout_cnt[qs][label_size][w] += 1
                if result_dict[qs][w][qi_indx][label_size]["success"] == 1:
                    if qs not in coverage_cnt.keys():
                        coverage_cnt[qs] = dict()
                    if label_size not in coverage_cnt[qs].keys():
                        coverage_cnt[qs][label_size] = dict()
                    if w not in coverage_cnt[qs][label_size].keys():
                        coverage_cnt[qs][label_size][w] = 0
                    coverage_cnt[qs][label_size][w] += 1
                    
            
            if solved:
                if label_size == "2":
                    print(f"\tQs: {qs} - Qi: {qi_indx} - Label size: {label_size} - Solved for all w ")
                # if qi_indx, label_size solved for all w, add to dict
                if qi_indx not in solved_qs_qi_ls[qs]:
                    solved_qs_qi_ls[qs][qi_indx] = dict()
                if label_size not in solved_qs_qi_ls[qs][qi_indx]:
                    solved_qs_qi_ls[qs][qi_indx][label_size] = dict()
                
                for w in w_list:
                    solved_qs_qi_ls[qs][qi_indx][label_size][w] = result_dict[qs][w][qi_indx][label_size]
                # print(f"\tQuery index {qi_indx} with label size {label_size} solved for all w")
                    

print("Solved queries for all w and label sizes: {}".format(solved_qs_qi_ls))

# 1. Average time by w and label size
avg_time_std_dev_per_qs_label = dict()
number_splits_per_qs_label = dict()

for qs in solved_qs_qi_ls.keys():
    print(f"Query size: {qs}")             
    
    for qi in solved_qs_qi_ls[qs].keys():
        print(f"\tQuery index: {qi}")
        
        for label_size in solved_qs_qi_ls[qs][qi].keys():
            print(f"\t\tLabel size: {label_size}")
            
            if qs not in avg_time_std_dev_per_qs_label.keys():
                avg_time_std_dev_per_qs_label[qs] = dict()
                number_splits_per_qs_label[qs] = dict()
            if label_size not in avg_time_std_dev_per_qs_label[qs].keys():
                avg_time_std_dev_per_qs_label[qs][label_size] = dict()
                number_splits_per_qs_label[qs][label_size] = dict() 
            
            for w in solved_qs_qi_ls[qs][qi][label_size].keys():
                print(f"\t\t\tW: {w}")
                
                if w not in avg_time_std_dev_per_qs_label[qs][label_size].keys():
                    avg_time_std_dev_per_qs_label[qs][label_size][w] = list()
                    number_splits_per_qs_label[qs][label_size][w] = list()
                
                running_time = solved_qs_qi_ls[qs][qi][label_size][w]["running_time"]
                print(f"\t\t\t\tRunning time: {running_time}")
                
                
                avg_time_std_dev_per_qs_label[qs][label_size][w].append(running_time)
                number_splits_per_qs_label[qs][label_size][w].append(solved_qs_qi_ls[qs][qi][label_size][w]["split_exceeded"])

# Compute Average and Standard Deviation
for qs in avg_time_std_dev_per_qs_label.keys():
    for label_size in avg_time_std_dev_per_qs_label[qs].keys():
        if label_size == "2":
            print(f"Qs: {qs}, Label size: {label_size}")
        for w in avg_time_std_dev_per_qs_label[qs][label_size].keys():
            times = avg_time_std_dev_per_qs_label[qs][label_size][w]
            splits = number_splits_per_qs_label[qs][label_size][w]
            
            avg_time = np.mean(times)
            std_dev_time = np.std(times)
            
            avg_splits = np.mean(splits)
            std_dev_splits = np.std(splits)
            
            avg_time_std_dev_per_qs_label[qs][label_size][w] = (avg_time, std_dev_time)
            number_splits_per_qs_label[qs][label_size][w] = (avg_splits, std_dev_splits)
            
# print(avg_time_std_dev_per_qs_label)


# Define label order
label_order = ["original_labels","64", "32", "16", "8", "4", "2"]

# remove keys not in label_order
for qs in avg_time_std_dev_per_qs_label.keys():
    keys_to_remove = [k for k in avg_time_std_dev_per_qs_label[qs].keys() if k not in label_order]
    for k in keys_to_remove:
        del avg_time_std_dev_per_qs_label[qs][k]


# 1. Average time by w and label size
for query_size, label_data in avg_time_std_dev_per_qs_label.items():
    
    plt.figure(figsize=(10, 5))
    
    x = np.arange(len(label_order))  # positions for labels
    width = 0.25                     # width of each bar
    offset = -(len(w_list) - 1) / 2  # center bars

    # Plot one bar set per workload
    for i, w in enumerate(w_list):
        means = []
        stds = []

        for label in label_order:
            if label in label_data and w in label_data[label]:
                avg, std = label_data[label][w]
                means.append(float(avg))
                stds.append(float(std))
            else:
                means.append(0.0)
                stds.append(0.0)

        # Calculate bar positions
        bar_positions = x + (i + offset) * width

        # Plot bars with error bars
        plt.bar(
            bar_positions,
            means,
            yerr=stds,
            width=width,
            label=f"W = {w}",
            capsize=4,
            alpha=0.8
        )

    plt.title(f"Query size = {query_size}")
    plt.ylabel("Average Time (s)")
    plt.xticks(x, label_order)
    if query_size == 16:
        plt.xlabel("Label Set Cardinality")
    else:
        plt.xticks(color='w')
    plt.legend(loc='upper left')
    label_order[0] = "original-labels"
    plt.ylim((0.01, 10**4))
    plt.yscale("log")
    plt.grid(True, axis='y', linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig(f"{PLOTS_DIR}/avg_time_qs_{query_size}.png", dpi=300)
    plt.show()
    plt.close()
    label_order[0] = "original_labels"


# Create a single figure with three vertical subplots
fig, axes = plt.subplots(3, 1, figsize=(10, 10), sharex=True)

# Ensure mapping between subplot index and query size
query_sizes = list(avg_time_std_dev_per_qs_label.keys())

for ax, query_size in zip(axes, query_sizes):

    label_data = avg_time_std_dev_per_qs_label[query_size]

    x = np.arange(len(label_order))  # positions for labels
    width = 0.25
    offset = -(len(w_list) - 1) / 2  # center bars

    # Plot each workload as a grouped bar
    for i, w in enumerate(w_list):
        means = []
        stds = []

        for label in label_order:
            if label in label_data and w in label_data[label]:
                avg, std = label_data[label][w]
                means.append(float(avg))
                stds.append(float(std))
            else:
                means.append(0.0)
                stds.append(0.0)

        bar_positions = x + (i + offset) * width

        ax.bar(
            bar_positions, means,
            yerr=stds,
            width=width,
            label=f"W = {w}",
            capsize=4,
            alpha=0.8
        )

    ax.set_title(f"Query size = {query_size}")
    ax.set_ylabel("Average Time (s)")
    ax.set_yscale("log")
    ax.set_ylim((0.001, (10**3)+3000))
    ax.grid(True, axis='y', linestyle='--', alpha=0.6)

    # Special handling for x-axis labels
    if query_size == 16:
        ax.set_xticks(x)
        ax.set_xticklabels(label_order)
        ax.set_xlabel("Label Set Cardinality")
    else:
        ax.set_xticks(x)
        ax.set_xticklabels([""] * len(label_order))  # hide

    if query_size == 64:
        ax.legend(loc='upper left')

# Restore original label name after plotting
label_order[0] = "original_labels"

# # Place a shared legend for all subplots
# handles, labels = axes[0].get_legend_handles_labels()
# fig.legend(handles, labels, loc='upper right')

plt.tight_layout()  # leave room for legend
plt.savefig(f"{PLOTS_DIR}/avg_time_all_query_sizes.png", dpi=300)
plt.show()
plt.close()
    
# 2. Number of splits by w and label size
for query_size, label_data in number_splits_per_qs_label.items():
    
    plt.figure(figsize=(10, 5))
    
    x = np.arange(len(label_order))  # positions for labels
    width = 0.25                     # width of each bar
    offset = -(len(w_list) - 1) / 2  # center bars

    # Plot one bar set per workload
    for i, w in enumerate(w_list):
        means = []
        stds = []

        for label in label_order:
            if label in label_data and w in label_data[label]:
                avg, std = label_data[label][w]
                means.append(float(avg))
                stds.append(float(std))
            else:
                means.append(np.nan)
                stds.append(np.nan)

        # Calculate bar positions
        bar_positions = x + (i + offset) * width

        # Plot bars with error bars
        plt.bar(
            bar_positions,
            means,
            yerr=stds,
            width=width,
            label=f"W = {w}",
            capsize=4,
            alpha=0.8
        )

    plt.title(f"Query size = {query_size}")
    plt.xlabel("Label Set Cardinality")
    plt.ylabel("Average Number of Splits")
    plt.xticks(x, label_order)
    plt.yscale("log")
    plt.legend()
    plt.grid(True, axis='y', linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig(f"{PLOTS_DIR}/combined_plots/num_splits_qs_{query_size}.png", dpi=300)
    # plt.show()
    plt.close()


# 3. Number of timeout by w and label size
# for query_size, label_data in timeout_cnt.items():
#     print(f"Query size: {query_size}")
#     print(f"Timeout counts: {label_data}")

# 4. Coverage count by w and label size
# one plot for all query sizes, x-axis label size, y-axis coverage count, 
# make a single figure
for qs in coverage_cnt.keys():
    print(f"Query size: {qs}")
    for label_size in coverage_cnt[qs].keys():
        print(f"\tLabel size: {label_size}")
        for w in coverage_cnt[qs][label_size].keys():
            coverage_cnt[qs][label_size][w] = coverage_cnt[qs][label_size][w] / len(result_dict[qs][w].keys())

# Veritically stacked bar plot for coverage count by w and label size, one subplot for each query size
# n_cols = 1 #
# n_rows = len(coverage_cnt.keys()) #
# fig, axes = plt.subplots(n_rows, n_cols, figsize=(10*n_cols, 3*n_rows), sharey=True)
# axes = axes.flatten()
# legend_handles = None
# colors = ['#1f77b4', '#ff7f0e', '#d62728']

# for ax, (qs, label_data) in zip(axes, coverage_cnt.items()):
#     x = np.arange(len(label_order))  # positions for labels
#     width = 0.25                     # width of each bar
#     offset = -(len(w_list) - 1) / 2  # center bars

#     for i, w in enumerate(w_list):
#         counts = []
#         for label in label_order:
#             if label in label_data and w in label_data[label]:
#                 count = label_data[label][w]
#                 counts.append(count)
#             else:
#                 counts.append(0)

#         bar_positions = x + (i + offset) * width

#         bars = ax.bar(
#             bar_positions, counts,
#             width=width,
#             label=f"W = {w}",
#             color=colors[i],
#             alpha=0.8
#         )

#         if legend_handles is None:
#             legend_handles = bars

#     ax.set_title(f"Query size = {qs}", fontdict=AXIS_FONT)
#     if qs == 16:
#         ax.set_xlabel("Label Set Cardinality", fontdict=LABEL_FONT)
#     #if qs == 64:
#     ax.set_ylabel("Coverage Rate", fontdict=LABEL_FONT)
#     ax.set_yticks([0, 0.4, 0.8, 1.0])
#     ax.set_xticks(x)
#     ax.tick_params(axis='both', which='major', labelsize=FONT_SIZE)
#     label_label = label_order.copy()
#     label_label[0] = 'O-L'
#     ax.set_xticklabels(label_label)
#     ax.grid(True, 
#             axis='y', 
#             linestyle='--', 
#             alpha=0.6)


# fig.legend( 
#         [f"W = {w}" for w in w_list],  
#         loc='lower center',
#         ncol=3,
#         bbox_to_anchor=(0.5, -0.04),
#         frameon=False,
#         fontsize=FONT_SIZE,
#     )
# fig.tight_layout()
# fig.savefig(f"{PLOTS_DIR}/combined_plots/coverage_count_all_query_sizes_w_analysis.eps", 
#             dpi=300,
#             format='eps',
#             bbox_inches='tight' )
# fig.savefig(f"{PLOTS_DIR}/combined_plots/coverage_count_all_query_sizes_w_analysis.png", 
#             dpi=300,
#             format='png',
#             bbox_inches='tight' )


# Horizontally stacked
n_rows = 1
n_cols = len(coverage_cnt.keys())

fig, axes = plt.subplots(
    n_rows, n_cols,
    figsize=(5*n_cols, 4*n_rows),  # adjust width/height balance
    sharey=True
)

# Ensure axes is iterable
if n_cols == 1:
    axes = [axes]
else:
    axes = axes.flatten()

legend_handles = None
colors = ['#1f77b4', '#ff7f0e', '#d62728']

for ax, (qs, label_data) in zip(axes, coverage_cnt.items()):
    x = np.arange(len(label_order))
    width = 0.25
    offset = -(len(w_list) - 1) / 2

    for i, w in enumerate(w_list):
        counts = []
        for label in label_order:
            if label in label_data and w in label_data[label]:
                counts.append(label_data[label][w])
            else:
                counts.append(0)

        bar_positions = x + (i + offset) * width

        bars = ax.bar(
            bar_positions, counts,
            width=width,
            label=f"W = {w}",
            color=colors[i],
            alpha=0.8
        )

        if legend_handles is None:
            legend_handles = bars

    ax.set_title(f"Query size = {qs}", fontdict=AXIS_FONT)
    ax.set_xlabel("Label Set Cardinality", fontdict=LABEL_FONT)

    # Only leftmost subplot keeps y-label (cleaner layout)
    if ax == axes[0]:
        ax.set_ylabel("Coverage Rate", fontdict=LABEL_FONT)

    ax.set_yticks([0, 0.4, 0.8, 1.0])
    ax.set_xticks(x)
    ax.tick_params(axis='both', which='major', labelsize=FONT_SIZE)

    label_label = label_order.copy()
    label_label[0] = 'O-L'
    ax.set_xticklabels(label_label)

    ax.grid(True, axis='y', linestyle='--', alpha=0.6)

fig.legend(
    [f"W = {w}" for w in w_list],
    loc='lower center',
    ncol=3,
    bbox_to_anchor=(0.5, -0.15),  # slightly lower for horizontal layout
    frameon=False,
    fontsize=FONT_SIZE,
)

fig.tight_layout()

fig.savefig(f"{PLOTS_DIR}/combined_plots/coverage_count_all_query_sizes_w_analysis.eps",
            dpi=300, format='eps', bbox_inches='tight')

fig.savefig(f"{PLOTS_DIR}/combined_plots/coverage_count_all_query_sizes_w_analysis.png",
            dpi=300, format='png', bbox_inches='tight')