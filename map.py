import osmnx as ox
import networkx as nx
import os

secteurs = ["Outremont", "Verdun", "Anjou", "Rivière-des-Prairies–Pointe-aux-Trembles"]
for secteur in secteurs:
    os.makedirs(f"data/{secteur}", exist_ok=True)


def preparer_graphe_secteur(nom_secteur):
    print(f"Téléchargement et préparation de {nom_secteur}...")
    query = f"{nom_secteur}, Montréal, Québec, Canada"
    try:
        G = ox.graph_from_place(query, network_type='drive')

        plus_grande_composante = max(nx.strongly_connected_components(G), key=len)
        G = G.subgraph(plus_grande_composante).copy()

        for u, v, key, data in G.edges(keys=True, data=True):
            distance_km = data.get('length', 0) / 1000.0
            data['distance_km'] = distance_km

            data['temps_trajet_h'] = distance_km / 10.0


            highway_type = str(data.get('highway', ''))

            if 'primary' in highway_type or 'secondary' in highway_type:
                data['priorite'] = 1
            elif 'residential' in highway_type:
                data['priorite'] = 3
            else:
                data['priorite'] = 2

        chemin_sauvegarde = f"data/{nom_secteur}/graphe.graphml"
        ox.save_graphml(G, filepath=chemin_sauvegarde)
        print(f"Graphe sauvegardé avec succès dans {chemin_sauvegarde}\n")
        ox.plot_graph(G)
        return G

    except Exception as e:
        print(f"Erreur lors de la récupération de {nom_secteur} : {e}")

for secteur in secteurs:
    preparer_graphe_secteur(secteur)