#! /bin/bash

DOCKER_NAME="graph_matching"

# remove previous image
docker image rm $DOCKER_NAME

# build image
docker build -t $DOCKER_NAME .
