# coding=utf-8
import os
import networkx as nx
from tqdm import tqdm

# for root, dirs, files in os.walk(path):


def rimuovi_newline_dall_ultima_riga(file_path):
    # Apri il file in modalità lettura/scrittura
    with open(file_path, 'r+') as file:
        file.seek(0, 2)  # Posizionati alla fine del file

        # Trova l'ultimo carattere non di nuova riga
        pos = file.tell()
        while pos > 0:
            pos -= 1
            file.seek(pos)
            carattere = file.read(1)
            if carattere != '\n':
                break

        # Spostati avanti di un carattere
        if pos > 0:
            file.seek(pos + 1)
            # Tronca il file alla nuova posizione
            file.truncate()


def delete_elements(file_path, keep_items):

    to_check = os.listdir(file_path)
    to_keep = os.listdir(keep_items)
    c = []
    for file in to_check:
        if (file not in to_keep):
            os.remove(os.path.join(file_path, file))


def to_directed(graph_path):
    """
    Suppongo che il formato del file sia:
    num_nodi num_archi
    label_nodi
    .
    .
    .
    nodo1   nodo2
    """
    for graph in os.listdir(graph_path):
        nodi = set()
        archi = []
        labels = {}
        count = 0
        with open(graph_path+graph, 'r') as file:
            len_nodi, len_archi = map(int, file.readline().strip().split("\t"))
            for l in range(len_nodi):
                label_n = int(file.readline().strip())
                labels[count] = label_n
                count += 1
            for k in range(len_archi):
                # Divide la riga in due numeri, considerando lo spazio come separatore
                nodo1, nodo2 = map(int, file.readline().strip().split("\t"))

                # Aggiungi i nodi all'elenco dei nodi, se non sono già presenti
                nodi.add(nodo1)
                nodi.add(nodo2)

                # Aggiungi l'arco alla lista degli archi
                archi.append((nodo1, nodo2))
        G = nx.Graph()
        # add nodes to graph g

        G.add_nodes_from(nodi)
        G.add_edges_from(archi)

        D = G.to_directed()
        archi = D.edges()
        try:
            with open("/home/mario/Documents/Tesi_V2/Tesi/DATASET/SUBGROUP/prova/target/" + str(len_nodi) + ".txt", 'w') as file:
                file.write(str(len_nodi) + "\t" + str(len(archi)) + "\n")
                for k in range(len_nodi):
                    file.write(str(labels[k]) + "\n")
                for n1, n2 in archi:
                    file.write(str(n1) + "\t" + str(n2) + "\n")
            print("Il file è stato creato e il testo è stato scritto con successo.")
        except Exception as e:
            print("Si è verificato un errore:", str(e))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--query_path', type=str)
    args = parser.parse_args()
    path = args.query_path
    count = 0
    # Esempio di utilizzo
    for root, dir, files in os.walk(path):
        for file in tqdm(files):
            count += 1
            rimuovi_newline_dall_ultima_riga(os.path.join(root, file))
    print(count)
