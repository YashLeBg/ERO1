# Projet ERO1

Optimisation des trajets de déneigeuses sur le réseau routier de Montréal.

## Auteurs

- [Anli-Yach Mohamed](https://github.com/YashLeBg)
- [Louis-Maximilien Chappuit](https://github.com/louischap31)
- [Jessim Ziani](https://github.com/jessim-ziani)
- [Colin Gomez](https://github.com/Aznred)

## Installation

Python 3.10+ requis.

```bash
pip install osmnx networkx matplotlib
```

## Structure

```
.
├── AUTHORS
├── README.md
├── map.py
├── main.py
├── visu.py
├── demo.py
└── rapport/
    └── rapport.pdf
```

## Exécution

```bash
py map.py
```

Télécharge et prépare les graphes routiers des quatre secteurs depuis OpenStreetMap.
À lancer une seule fois avant toute simulation.

```bash
py main.py
```

Lance les 3 scénarios sur les 4 secteurs (Outremont, Verdun, Anjou,
Rivière-des-Prairies–Pointe-aux-Trembles) et affiche pour chacun :
- la couverture du réseau (%)
- la distance utile et la distance à vide (km)
- la distance a vide (km)
- la distance total (km)
- le coût avec 1 véhicule
- le nombre optimal de véhicules pour terminer en moins de 8h et le coût associé

```bash
py visu.py <secteur> <scenario> <nb_vehicules>
```

Lance une animation du trajet des déneigeuses sur le secteur choisi.
Exemple : `python3 visu.py Outremont 2 1`

## Scénarios

| N° | Nom | Filtre appliqué |
|----|-----|-----------------|
| 1 | Économique | Priorité 1 uniquement (`primary`, `secondary`) |
| 2 | Sécurité | Priorité 1 et 2 (hors `residential`) |
| 3 | Total | Aucun filtre, réseau complet |

## Algorithme

Le problème est modélisé comme un **problème du postier chinois orienté (DCPP)** :

1. Chargement du réseau routier via OpenStreetMap (`map.py`)
2. Filtrage des arêtes selon le scénario (tag `highway` OSM)
3. Calcul du bilan de chaque nœud (loi des nœuds)
4. Identification des nœuds déséquilibrés (sources/puits)
5. Calcul des plus courts chemins entre nœuds déséquilibrés (Dijkstra)
6. Résolution du problème de transport par l'approximation de Vogel
7. Ajout des trajets à vide et construction du circuit eulérien (Hierholzer)

## Modèle de coût (par véhicule)

- Coût fixe : 500 $/jour
- Coût kilométrique : 1,1 $/km
- Coût horaire (≤ 8h) : 1,1 $/h
- Coût horaire (> 8h) : 1,3 $/h
- Vitesse moyenne : 10 km/h