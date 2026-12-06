#!/usr/bin/env python3

import argparse
import json
import os
import re
import subprocess
from collections import OrderedDict
from pathlib import Path
import glob

import psutil


TIMEOUT_MAX = 3600  # 1 hr
DEFAULT_DATABASE_ROOT = Path("/mnt/extra24g/frosa/dataset/EGSM_GRAPHS")
DEFAULT_BIN_PATH = Path(__file__).resolve().parents[2] / "baseline_algorithms" / "EGSM" / "build" / "EGSM"
# Benchmark results are written to <graph-matching-analysis>/results/EGSM/{json,logs}
# (set the environment variable GMA_RESULTS_DIR to use another folder)
RESULTS_DIR = Path(os.environ.get("GMA_RESULTS_DIR",
                                  Path(__file__).resolve().parents[2] / "results" / "EGSM"))


def natural_key(path: Path):
    parts = re.split(r"(\d+)", path.name)
    return [int(part) if part.isdigit() else part for part in parts]


def query_index(query_path: Path) -> str:
    match = re.search(r"(\d+)$", query_path.stem)
    return match.group(1) if match else query_path.stem


def load_results(resume: int, resume_file: str) -> OrderedDict:
    if resume and resume_file:
        with open(resume_file, "r", encoding="utf-8") as f:
            return json.load(f, object_pairs_hook=OrderedDict)
    return OrderedDict()


def write_results(res_dir: Path, algo_prop: str, results_dict: OrderedDict) -> None:
    with (res_dir / f"{algo_prop}.json").open("w", encoding="utf-8") as f:
        json.dump(results_dict, f, indent=2)


def parse_egsm_log(log_file: Path):
    running_time = None
    num_sol = None

    with log_file.open("r", encoding="utf-8", errors="replace") as f:
        for row in f:
            if "Matching time: , time (ms):" in row:
                running_time = float(
                    row.split("Matching time: , time (ms): ")[-1].split("(host)")[0]
                ) / 1000
                print(f"Running time: {running_time}")

            if "# Matches:" in row:
                num_sol = int(row.split("# Matches:")[-1].strip())
                print(f"Number of solutions: {num_sol}")

    return running_time, num_sol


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


def run_egsm(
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
) -> OrderedDict:
    print("Running EGSM")
    command = [exe_path, f"-q{query_path}", f"-d{target_path}"]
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
                running_time, num_sol = parse_egsm_log(log_file)

                result_slot["success"] = 1
                result_slot["num_sol"] = num_sol
                result_slot["running_time"] = running_time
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


def discover_query_sizes(graph_folder: Path, query_size: str):
    query_root = graph_folder / "query_graph"
    if query_size:
        query_folder = query_root / str(query_size)
        return [query_folder] if query_folder.is_dir() else []

    return sorted([path for path in query_root.iterdir() if path.is_dir()], key=natural_key)


def dataset_and_label(database_root: Path, graph_folder: Path):
    relative_parts = graph_folder.relative_to(database_root).parts
    dataset = relative_parts[0]
    label = graph_folder.name
    return dataset, label

def label_folder_name(label: str) -> str:
    if label.startswith("label_"):
        return label
    return f"label_{label}"

def query_sort_key(query_path: str) -> int:
    return int(query_path.split("/")[-1].split("_")[-1])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--database_root", type=Path, default=DEFAULT_DATABASE_ROOT)
    parser.add_argument("--bin_path", type=str, default=str(DEFAULT_BIN_PATH))
    parser.add_argument("--dataset_name", type=str, required=True)
    parser.add_argument("--label", type=str, required=True)
    parser.add_argument("--resume", type=int, default=1)
    parser.add_argument("--query_size", type=str, required=True)
    parser.add_argument("--cuda_indx", type=int, default=0)
    args = parser.parse_args()

    os.environ["CUDA_VISIBLE_DEVICES"] = f"{args.cuda_indx}"

    res_dir = RESULTS_DIR / "json" / args.dataset_name
    logs_dir = RESULTS_DIR / "logs"
    res_dir.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)
    query_size = str(args.query_size)
    label_folder = label_folder_name(str(args.label))
    label_key = label_folder.split("label_", 1)[-1]

    database_root = Path(args.database_root) / args.dataset_name / label_folder
    data_graph_path = database_root / "data.graph"
    print(f"Data graph path: {data_graph_path}")

    if not data_graph_path.is_file():
        raise SystemExit(f"Data graph not found: {data_graph_path}")

    query_files = glob.glob(str(database_root / "query_graph" / query_size / "Q_*"))
    query_files.sort(key=query_sort_key)
    print(f"Found {len(query_files)} query files for query size {query_size}")

    if not query_files:
        raise SystemExit(
            f"No query files found in {database_root / 'query_graph' / query_size}"
        )

    algo_prop = f"{args.dataset_name}_{label_folder}_query_size_{query_size}"
    log_file = logs_dir / f"log_{algo_prop}.txt"
    error_file = logs_dir / f"log_{algo_prop}_error.txt"
    result_file = res_dir / f"{algo_prop}.json"
    results_dict = load_results(args.resume, str(result_file) if result_file.exists() else "")

    print(f"Running EGSM on dataset={args.dataset_name}, label={label_folder}, query_size={query_size}")
    print(f"Results file: {result_file}")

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
        results_dict = run_egsm(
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
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
