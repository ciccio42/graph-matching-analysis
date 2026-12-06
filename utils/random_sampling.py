# coding=utf-8
from tqdm import tqdm
import networkx as nx
import numpy as np
import random
import os
import string
import re


def create_graph(graph_path):
    """
    This function creates a directed graph from the input file.

    The graph should be represented in the following format:
    num_nodes num_edges
    label_node0
    label_node1
    node1   node2

    :param graph_path: The path to the graph file.
    :return: A tuple containing the graph and the labels of the nodes.
    """

    nodes = set()
    edges = []
    labels = {}
    count = 0
    with open(graph_path, 'r') as file:
        num_nodes, num_edges = map(int, file.readline().strip().split("\t"))
        for i in range(num_nodes):
            node_id, label = map(int, file.readline().strip().split("\t"))
            labels[count] = label
            count += 1
        for j in range(num_edges):
            # Split the line into two numbers, considering tab as a separator
            node1, node2 = map(int, file.readline().strip().split("\t"))

            # Add nodes to the list of nodes if they are not already present
            nodes.add(node1)
            nodes.add(node2)

            # Add the edge to the list of edges
            edges.append((node1, node2))

    G = nx.DiGraph()
    # Add nodes to graph G
    G.add_nodes_from(nodes)
    G.add_edges_from(edges)

    return G, labels


def get_labels_of_the_graph(graph_path):
    """
    Get the labels of the nodes in the graph from the input file.

    The graph should be represented in the following format:
    num_nodes num_edges
    label_node0
    label_node1
    node1   node2

    :param graph_path: The path to the graph file.
    :return: A dictionary containing the labels of the nodes.
    """

    labels = {}
    count = 0
    with open(graph_path, 'r') as file:
        num_nodes, num_edges = map(int, file.readline().strip().split("\t"))
        for i in range(num_nodes):
            label = int(file.readline().strip())
            labels[count] = label
            count += 1

    return labels


def random_walk_sampling(graph, starting_node, walk_length):
    """
    Perform a random walk sampling on a graph.

    This function generates a random walk of a specified length on a given graph, starting from a given node.

    :param graph: The input graph for random walk sampling.
    :param starting_node: The node to start the random walk from.
    :param walk_length: The desired length of the random walk.
    :return: A tuple containing the random walk sequence and the corresponding edges traversed.
    """

    random_walk = []
    random_walk.append(starting_node)
    current_node = starting_node
    traversed_edges = []

    while len(random_walk) < walk_length:

        neighbors = list(graph.neighbors(current_node))
        neighbors = [n for n in neighbors if n not in random_walk]

        if len(neighbors) == 0:
            current_node = random.choice(random_walk)
            continue
        else:
            # Calculate the degree of each neighbor node
            neighbor_degrees = [(n, graph.degree(n)) for n in neighbors]
            neighbor_degrees = sorted(
                neighbor_degrees, key=lambda x: x[1], reverse=True)

            # Find the neighbor node with the highest degree
            top_neighbors = [n for n, _ in neighbor_degrees]
            top_node, top_degree = max(neighbor_degrees, key=lambda x: x[1])
            neighbors_to_add = top_neighbors[:int(walk_length / 3)]

            for next_node in neighbors_to_add:
                if current_node != next_node and next_node not in random_walk:
                    if [current_node, next_node] not in traversed_edges and len(random_walk) < walk_length:
                        random_walk.append(next_node)
                        traversed_edges.append((current_node, next_node))

        current_node = top_node

    return random_walk, traversed_edges


def get_isomorphic_graph(G, node_labels, edge_list):
    """
    Create an isomorphic graph based on node labels and edge list.

    This function constructs an isomorphic directed graph using the provided node labels and edge list.

    :param G: The target graph from which we have to take the other edges
    :param node_labels: A list of node labels of teh query subgraph.
    :param edge_list: A list of directed edges in the format (node1, node2) of the query subgraph.
    :return: A tuple containing the isomorphic nodes and edges.
    """
    # Create a mapping to assign unique numbers to nodes that start from 0
    node_mapping = {}
    iso_nodes = []
    iso_edges = []
    node_number = 0

    isomorphic_graph = nx.DiGraph()
    isomorphic_graph.add_nodes_from(node_labels)
    isomorphic_graph.add_edges_from(edge_list)

    for node in isomorphic_graph.nodes():
        adjacent_nodes = G.out_edges(node)
        for src_node, dest_node in adjacent_nodes:
            if dest_node in r_walk and (node, dest_node) not in edge_list:
                edge_list.append((node, dest_node))

    for edge1, edge2 in edge_list:
        if edge1 not in node_mapping:
            node_mapping[edge1] = node_number
            node_number += 1
            iso_nodes.append(edge1)
        if edge2 not in node_mapping:
            node_mapping[edge2] = node_number
            node_number += 1
            iso_nodes.append(edge2)

        iso_edges.append((node_mapping[edge1], node_mapping[edge2]))

    return iso_nodes, iso_edges


def write_query(query_directory, base_name, nodes, edges, node_labels):
    """
    Create a query file and write nodes, edges, and labels to it.

    This function creates a query file in the specified directory and writes node information, edge information, and labels
    into the file.

    :param query_directory: The directory where the query file should be created.
    :param base_name: The base name of the query file (without the ".txt" extension).
    :param nodes: A list of nodes to be written to the file.
    :param edges: A list of edges to be written to the file.
    :param node_labels: A list of labels corresponding to the nodes.
    """
    count_letters = list(string.ascii_lowercase)
    count_index = 0
    if not os.path.exists(query_directory):
        os.makedirs(query_directory)

    query_file_name = base_name + ".txt"

    # Handle the query file name if a file with the same name already exists
    while os.path.exists(os.path.join(query_directory, query_file_name)):
        query_file_name = base_name + "_" + \
            str(count_letters[count_index]) + ".txt"
        count_index += 1

    try:
        with open(os.path.join(query_directory, query_file_name), 'w') as file:
            num_nodes = len(nodes)
            num_edges = len(edges)
            file.write(str(num_nodes) + "\t" + str(num_edges) + "\n")

            for i, node in enumerate(nodes):
                label = node_labels[node]
                file.write(str(node) + "\t" + str(label) + "\n")

            for edge in edges:
                file.write(str(edge[0]) + "\t" + str(edge[1]) + "\n")

        print("The file has been created, and the data has been written successfully.")
    except Exception as e:
        print("An error occurred:", str(e))


if __name__ == "__main__":

    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--data_in', type=str)
    parser.add_argument('--query_path', type=str)
    args = parser.parse_args()

    # Define the path of the target graphs
    data_in = args.data_in
    for graph in tqdm(os.listdir(os.path.join(data_in))):

        walk_lengths = [4, 8, 16]

        # Create the directed graph and retrieve node labels
        G, labels = create_graph(os.path.join(data_in, graph))
        for walk_length in walk_lengths:
            # Select nodes with out-degree at least walk_length + 2
            selection_space = [
                node for node, out_degree in G.out_degree() if out_degree >= walk_length + 2]
            for j in range(0, 10):
                # Choose a random starting node from eligible nodes
                random_element = random.choice(selection_space)

                # Perform random walk sampling
                r_walk, edges = random_walk_sampling(
                    G, random_element, walk_length)

                # Generate an isomorphic graph based on the random walk
                iso_nodes, iso_edges = get_isomorphic_graph(G, r_walk, edges)

                # Define the path to save query files
                query_path = args.query_path

                # Change the basename as you wish but there must not be .txt in it
                base_name = graph.replace(".txt", "")
                if not os.path.exists(os.path.join(query_path, base_name)):
                    os.makedirs(os.path.join(query_path, base_name))

                # Define base names for query files
                base_nums = str(graph.replace(".txt", "")) + \
                    "_" + str(len(r_walk))

                # Write query files for the isomorphic graph
                write_query(os.path.join(query_path, base_name),
                            base_nums, iso_nodes, iso_edges, labels)
