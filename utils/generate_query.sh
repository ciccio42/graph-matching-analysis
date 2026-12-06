#!/bin/bash
TARGET_PATH=
QUERY_PATH=

python random_sampling.py --data_in ${TARGET_PATH} --query_path ${QUERY_PATH}
python delete_last_line.py  --query_path ${QUERY_PATH}