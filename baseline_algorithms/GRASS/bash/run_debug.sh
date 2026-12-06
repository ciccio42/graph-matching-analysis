#!/bin/bash
export CUDA_VISIBLE_DEVICES=3
cd ../
result1=result.log/
file1=result
rm -rf result.log/*.*
TARGET_TEST=triangle_pattern.geu #triangle_pattern.geu #data_prova.geu #data.geu #data/target_test_simplified.txt
QUERY_TEST=triangle_query.geu    #traingle_query.geu    #query_prova.geu #query.geu #data/query_test_simplified.txt

if [ $1 -eq 1 ]; then
    gdbserver localhost:1235 GRASS.exe -gffd -c ${TARGET_TEST} ${QUERY_TEST}
else
    ./GRASS.exe -gffd -c ${TARGET_TEST} ${QUERY_TEST}
fi
cd bash
