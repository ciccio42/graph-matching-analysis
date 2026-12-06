#!/usr/bin/env python3

import argparse
import glob
import json
import os
import re
import subprocess
from collections import OrderedDict
from pathlib import Path

import psutil


TIMEOUT_MAX = 3600  # 1 hr
DEFAULT_DATABASE_ROOT = Path("/dataset/EGSM_GRAPHS")
DEFAULT_BIN_PATH = Path(__file__).resolve().parents[2] / "vfgpu" / "vfgpu"
# Benchmark results are written to <graph-matching-analysis>/results/VF-GPU/{json,logs}/egsm_graphs_test
# (set the environment variable GMA_RESULTS_DIR to use another folder)
RESULTS_DIR = Path(os.environ.get("GMA_RESULTS_DIR",
                                  Path(__file__).resolve().parents[2] / "results" / "VF-GPU"))


def query_index(query_path: Path) -> str:
    # match = re.search(r"(\d+)$", query_path.stem)
    # return match.group(1) if match else query_path.stem
    return int(query_path.stem.split("_")[-1].split(".")[0])

def query_sort_key(query_path: str) -> int:
    return int(Path(query_path).stem.split("_")[-1].split(".")[0])


def label_folder_name(label: str) -> str:
    if label.startswith("label_"):
        return label
    return f"label_{label}"


def load_results(resume: int, resume_file: Path) -> OrderedDict:
    if resume and resume_file.is_file():
        with resume_file.open("r", encoding="utf-8") as f:
            return json.load(f, object_pairs_hook=OrderedDict)
    return OrderedDict()


def write_results(res_dir: Path, algo_prop: str, results_dict: OrderedDict) -> None:
    with (res_dir / f"{algo_prop}.json").open("w", encoding="utf-8") as f:
        json.dump(results_dict, f, indent=2)


def ensure_result_slot(
    results_dict: OrderedDict,
    query_size: str,
    query_indx: str,
    labels: str,
) -> OrderedDict:
    if query_size not in results_dict:
        results_dict[query_size] = OrderedDict()

    if query_indx not in results_dict[query_size]:
        results_dict[query_size][query_indx] = OrderedDict()

    if labels not in results_dict[query_size][query_indx]:
        results_dict[query_size][query_indx][labels] = OrderedDict()

    return results_dict[query_size][query_indx][labels]


def kill_process_tree(process: subprocess.Popen) -> None:
    try:
        parent = psutil.Process(process.pid)
        for child in parent.children(recursive=True):
            child.kill()
        parent.kill()
    except psutil.NoSuchProcess:
        pass


def parse_vfgpu_log(log_file: Path):
    running_time = None
    num_sol = None
    split_exceeded = None

    with log_file.open("r", encoding="utf-8", errors="replace") as f:
        for row in f:
            print(row, end="")
            if "Total Matching Time" in row:
                running_time = float(row.split("Total Matching Time: ")[-1].split(" ")[0]) / 1000
                print(f"Running Time: {running_time}")
            if "Total Number of Solution" in row:
                num_sol = int(row.split("Total Number of Solution: ")[-1].strip())
                print(f"Number of Solutions: {num_sol}")
            if "Total Split Count Exceeded" in row:
                split_exceeded = int(row.split("Total Split Count Exceeded: ")[-1].strip())
                print(f"Split Count Exceeded: {split_exceeded}")

    return running_time, num_sol, split_exceeded


def run_vfgpu(
    exe_path: str,
    res_dir: Path,
    log_file: Path,
    error_file: Path,
    query_path: Path,
    target_path: Path,
    results_dict: OrderedDict,
    query_size: str,
    query_indx: str,
    labels: str,
    algo_prop: str,
    algorithm_args: list[str],
) -> OrderedDict:
    print("Running VF3-GPU")
    command = [exe_path, str(query_path), str(target_path)] + algorithm_args
    print(f"Command: {' '.join(command)}")
    result_slot = ensure_result_slot(results_dict, query_size, query_indx, labels)

    with log_file.open("w", encoding="utf-8") as stdout_f, error_file.open(
        "w", encoding="utf-8"
    ) as stderr_f:
        process = subprocess.Popen(command, stdout=stdout_f, stderr=stderr_f)

        try:
            print(f"Running with timeout {TIMEOUT_MAX}")
            process.communicate(timeout=TIMEOUT_MAX)
            print("Completed")

            if process.returncode == 0:
                print("Completed check the results")
                running_time, num_sol, split_exceeded = parse_vfgpu_log(log_file)

                result_slot["success"] = 1
                result_slot["num_sol"] = num_sol
                result_slot["running_time"] = running_time
                result_slot["split_exceeded"] = split_exceeded
                print("Updating results")
            else:
                error_str = error_file.read_text(encoding="utf-8", errors="replace")
                print(f"Error info {error_str}")
                result_slot["success"] = 0
                result_slot["error_info"] = error_str

        except subprocess.TimeoutExpired:
            print("Timeout")
            result_slot["success"] = 0
            result_slot["error_info"] = "Timeout"
            print("Terminating process")
            kill_process_tree(process)

    print(f"Algo prop: {algo_prop}")
    write_results(res_dir, algo_prop, results_dict)
    return results_dict


def resolve_graph_folder(args: argparse.Namespace) -> Path:
    if args.database_folder:
        return Path(args.database_folder)

    return (
        Path(args.database_root)
        / args.dataset_name
        / args.format_folder
        / label_folder_name(str(args.label))
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--database_root", type=Path, default=DEFAULT_DATABASE_ROOT)
    parser.add_argument("--database_folder", type=Path, default=None)
    parser.add_argument("--dataset_name", type=str, default="dblp")
    parser.add_argument("--format_folder", type=str, default="VF_format")
    parser.add_argument("--label", type=str, required=True)
    parser.add_argument("--bin_path", type=str, default=str(DEFAULT_BIN_PATH))
    parser.add_argument("--resume", type=int, default=1)
    parser.add_argument("--node_induced", type=int, default=0)
    parser.add_argument("--graphs_induced", type=int, default=1)
    parser.add_argument("--W", type=int, default=20971520)
    parser.add_argument("--undirected", type=int, default=0)
    parser.add_argument("--query_size", type=str, required=True)
    parser.add_argument("--cuda_indx", type=int, default=0)
    args = parser.parse_args()

    os.environ["CUDA_VISIBLE_DEVICES"] = f"{args.cuda_indx}"

    res_dir = RESULTS_DIR / "json" / "egsm_graphs_test" / args.dataset_name
    logs_dir = RESULTS_DIR / "logs" / "egsm_graphs_test"
    res_dir.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)
    query_size = str(args.query_size)
    label_folder = label_folder_name(str(args.label))
    label_key = label_folder.split("label_", 1)[-1]
    graph_folder = resolve_graph_folder(args)

    data_graph_path = graph_folder / "data.graph"
    print(f"Data graph path: {data_graph_path}")

    if not data_graph_path.is_file():
        raise SystemExit(f"Data graph not found: {data_graph_path}")

    query_folder = graph_folder / "query_graph" / query_size
    query_files = glob.glob(str(query_folder / "Q_*"))
    query_files.sort(key=query_sort_key)
    print(f"Found {len(query_files)} query files for query size {query_size}")

    if not query_files:
        raise SystemExit(f"No query files found in {query_folder}")

    algo_prop = (
        f"{args.dataset_name}_{label_folder}_graphs_induced_{args.graphs_induced}"
        f"_node_induced_{args.node_induced}_W_{args.W}_undirected_{args.undirected}"
        f"_query_size_{query_size}"
    )
    log_file = logs_dir / f"log_{algo_prop}.txt"
    error_file = logs_dir / f"log_{algo_prop}_error.txt"
    result_file = res_dir / f"{algo_prop}.json"
    results_dict = load_results(args.resume, result_file)
    algorithm_args = [str(args.W), str(int(args.undirected)), str(int(args.node_induced))]

    print(
        f"Running VF3-GPU on dataset={args.dataset_name}, label={label_folder}, "
        f"query_size={query_size}"
    )
    print(f"Results file: {result_file}")
    print(f"Algorithm args: {algorithm_args}")

    for query_file in query_files:
        query_path = Path(query_file)
        qi = query_index(query_path)
        print(f"\tQuery: Size {query_size} - Index {qi} - {label_key}")

        if (
            query_size in results_dict
            and qi in results_dict[query_size]
            and label_key in results_dict[query_size][qi]
        ):
            print(f"\tQuery: {query_path} already tested")
            continue

        print(f"\tTesting Query: {query_path}")
        print(f"\tData File: {data_graph_path}")
        results_dict = run_vfgpu(
            exe_path=args.bin_path,
            res_dir=res_dir,
            log_file=log_file,
            error_file=error_file,
            query_path=query_path,
            target_path=data_graph_path,
            results_dict=results_dict,
            query_size=query_size,
            query_indx=qi,
            labels=label_key,
            algo_prop=algo_prop,
            algorithm_args=algorithm_args,
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
