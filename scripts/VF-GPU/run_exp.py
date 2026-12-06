import json
import os
import argparse
import subprocess
import re
from collections import OrderedDict
# Path to the JSON file
json_file_path = 'test_graphs.json'


def parse_vf3_output(output: str):
    solution_pattern = re.compile(r"(\d+,\d+(:\d+,\d+)*):")

    solutions = solution_pattern.findall(output)
    solutions = [solution[0].split(':') for solution in solutions]
    # print(solutions)
    solutions_count = len(solutions)

    return solutions_count, solutions


def parse_vf3gpu_output(output: str):
    # print(output)
    # Split the input string by lines
    lines = output.strip().split('\n')

    # Initialize variables
    solutions = []
    current_solution = OrderedDict()

    for line in lines:

        if "# Output Solutions" in line:
            if len(current_solution.keys()) != 0:
                # order and store previous set of solutions
                for sol_indx in current_solution.keys():
                    current_solution[sol_indx].sort(
                        key=lambda x: int(x.split(',')[0]))
                    solutions.append(current_solution[sol_indx])
            # new set of solutions
            current_solution = OrderedDict()

        if "Total Number of Solution:" in line:
            num_solution = int(line.split(' ')[-1])
            # last line order last solutions
            if len(current_solution.keys()) != 0:
                # order and store previous set of solutions
                for sol_indx in current_solution.keys():
                    current_solution[sol_indx].sort(
                        key=lambda x: int(x.split(',')[0]))
                    solutions.append(current_solution[sol_indx])

        # Match lines that contain solutions

        match = re.match(r'\[(\d+)\]\((\d+), (\d+)\)', line.strip())

        if match:
            sol_indx = int(match.group(1))
            if current_solution.get(sol_indx, None) is None:
                current_solution[sol_indx] = []

            first_num = int(match.group(2))
            second_num = int(match.group(3))
            current_solution[sol_indx].append(f'{first_num},{second_num}')

    solutions_count = len(solutions)
    assert solutions_count == num_solution, f"Computed solutions {solutions_count} differnt from output solution {num_solution}"
    return solutions_count, solutions


def run_vf3(exe_path: str, query_path: str, target_path: str, args: list):
    print("Running VF3-CPU")
    command = [exe_path, query_path, target_path] + args
    # print(command)
    result = subprocess.run(command, capture_output=True, text=True)
    assert not result.stderr, f"VF3 failed: {result.stderr}"
    return parse_vf3_output(result.stdout)


def check_solutions(sol_list1: list, sol_list2: list):
    set1 = {tuple(match) for match in sol_list1}
    # print(set1)
    all_found = True

    for match in sol_list2:
        if tuple(match) not in set1:
            all_found = False
            print(f"Sublist not found: {match}")

    return all_found


def run_vf3gpu(exe_path: str, query_path: str, target_path: str, args: list):
    print("Running VF3-GPU")
    command = [exe_path, query_path, target_path] + args
    result = subprocess.run(command, capture_output=True, text=True)
    # print(result.stdout)
    assert not result.stderr, f"VF3 failed: {result.stderr}"
    return parse_vf3gpu_output(result.stdout)


if __name__ == '__main__':

    parser = argparse.ArgumentParser()
    parser.add_argument('--exe_path', type=str,
                        default='/graph-matching-analysis/baseline_algorithms/vf3lib/bin/vf3')
    parser.add_argument('--json_path', type=str,
                        default='/graph-matching-analysis/vfgpu/test/final_test')
    args = parser.parse_args()

    