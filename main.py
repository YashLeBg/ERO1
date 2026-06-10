import networkx as nx
import heapq
import math
from algo import Liste_adjacence, loi_noeud, find_source_puit, vogel

VITESSE = 10.0
COUT_FIXE = 500.0
COUT_KM = 1.1
COUT_H1 = 1.1
COUT_H2 = 1.3

SECTEURS = ["Outremont", "Verdun", "Anjou", "Rivière-des-Prairies–Pointe-aux-Trembles"]
NOMS = {1: "Economie", 2: "Securite", 3: "Education/total"}


def charger(chemin):
    G = nx.read_graphml(chemin)
    n = len(G.nodes)
    noeuds = list(G.nodes())
    o2i = {o: i for i, o in enumerate(noeuds)}
    i2o = {i: o for i, o in enumerate(noeuds)}
    edges = []
    prios = []
    for u, v, data in G.edges(data=True):
        edges.append((o2i[u], o2i[v], float(data.get('distance_km', 1.0))))
        prios.append(int(data.get('priorite', 2)))
    return n, edges, prios, i2o


def requis_scenario(edges, prios, sc):
    if sc == 1:
        ok = {1}
    elif sc == 2:
        ok = {1, 2}
    else:
        ok = {1, 2, 3}
    return [e for e, p in zip(edges, prios) if p in ok]


def dijkstra(n, L, s):
    dist = [float('inf')] * n
    par = [None] * n
    dist[s] = 0
    pq = [(0, s)]
    while pq:
        d, x = heapq.heappop(pq)
        if d > dist[x]:
            continue
        for y, w in L[x]:
            nd = d + w
            if nd < dist[y]:
                dist[y] = nd
                par[y] = x
                heapq.heappush(pq, (nd, y))
    return dist, par


def chemin(par, src, dst):
    c = []
    x = dst
    while x is not None:
        c.append(x)
        if x == src:
            break
        x = par[x]
    c.reverse()
    return c


def matrice(n, Lfull, sources, puits):
    dist = {}
    par = {}
    for np_, _ in puits:
        d, p = dijkstra(n, Lfull, np_)
        dist[np_] = d
        par[np_] = p
    D = {}
    for ns, _ in sources:
        D[ns] = {np_: dist[np_][ns] for np_, _ in puits}
    return dist, par, D


def composantes(adj, n):
    und = {}
    actifs = set()
    for u in range(n):
        for v in adj[u]:
            und.setdefault(u, set()).add(v)
            und.setdefault(v, set()).add(u)
            actifs.add(u)
            actifs.add(v)
    comps = []
    vu = set()
    for s in actifs:
        if s in vu:
            continue
        pile = [s]
        c = set()
        while pile:
            x = pile.pop()
            if x in vu:
                continue
            vu.add(x)
            c.add(x)
            for y in und.get(x, ()):
                if y not in vu:
                    pile.append(y)
        comps.append(c)
    return comps


def connecter(adj, n, Lfull):
    comps = composantes(adj, n)
    while len(comps) > 1:
        na = next(iter(comps[0]))
        nb = next(iter(comps[1]))
        _, pa = dijkstra(n, Lfull, na)
        _, pb = dijkstra(n, Lfull, nb)
        c1 = chemin(pa, na, nb)
        c2 = chemin(pb, nb, na)
        for a, b in zip(c1, c1[1:]):
            adj[a].append(b)
        for a, b in zip(c2, c2[1:]):
            adj[a].append(b)
        comps = composantes(adj, n)


def eulerien(adj, depart):
    local = {u: list(vs) for u, vs in adj.items()}
    pile = [depart]
    circ = []
    while pile:
        v = pile[-1]
        if local[v]:
            pile.append(local[v].pop())
        else:
            circ.append(pile.pop())
    circ.reverse()
    return circ


def tournee(n, edges, requis, Lfull):
    adj = {i: [] for i in range(n)}
    for u, v, _ in requis:
        adj[u].append(v)
    if not requis:
        return [0]
    bilan = loi_noeud(n, requis)
    sources, puits = find_source_puit(bilan)
    dist, par, D = matrice(n, Lfull, sources, puits)
    assign = vogel(sources, puits, D)
    for ns, np_, flot in assign:
        ch = chemin(par[np_], np_, ns)
        for _ in range(flot):
            for a, b in zip(ch, ch[1:]):
                adj[a].append(b)
    connecter(adj, n, Lfull)
    depart = requis[0][0]
    return eulerien(adj, depart)


def horaire(h):
    if h <= 8:
        return COUT_H1 * h
    return COUT_H1 * 8 + COUT_H2 * (h - 8)


def cout_flotte(total_km, k):
    h_par = (total_km / k) / VITESSE
    return k * COUT_FIXE + COUT_KM * total_km + k * horaire(h_par), h_par


def k_pour_8h(total_km):
    return max(1, math.ceil((total_km / VITESSE) / 8))


def analyser(chemin_fichier, sc):
    n, edges, prios, i2o = charger(chemin_fichier)
    Lfull = Liste_adjacence(n, edges)
    requis = requis_scenario(edges, prios, sc)
    w = {}
    for u, v, p in edges:
        if (u, v) not in w or p < w[(u, v)]:
            w[(u, v)] = p
    circ = tournee(n, edges, requis, Lfull)
    productif = sum(p for _, _, p in requis)
    arcs = [(circ[i], circ[i + 1]) for i in range(len(circ) - 1)]
    total = sum(w.get((u, v), 0.0) for u, v in arcs)
    avide = total - productif
    reseau = sum(p for _, _, p in edges)
    couv = 100 * productif / reseau if reseau else 0
    route = [i2o[i] for i in circ]
    req_osm = set((i2o[u], i2o[v]) for u, v, _ in requis)
    return {
        "scenario": sc, "productif": productif, "avide": avide, "total": total,
        "reseau": reseau, "couverture": couv, "route": route, "requis": req_osm,
    }


if __name__ == "__main__":
    for sect in SECTEURS:
        ch = f"data/{sect}/graphe.graphml"
        print("=" * 70)
        print(sect)
        print("=" * 70)
        try:
            for sc in (1, 2, 3):
                r = analyser(ch, sc)
                c1, h1 = cout_flotte(r["total"], 1)
                k = k_pour_8h(r["total"])
                ck, hk = cout_flotte(r["total"], k)
                print(f"S{sc} {NOMS[sc]:16s} | couv {r['couverture']:5.1f}% | "
                      f"utile {r['productif']:6.1f}km | vide {r['avide']:6.1f}km | "
                      f"total {r['total']:6.1f}km")
                print(f"   1 vehicule : {h1:5.1f}h -> {c1:8.0f}$   |   "
                      f"{k} vehicules (<8h) : {hk:4.1f}h -> {ck:8.0f}$")
        except FileNotFoundError:
            print("  graphe.graphml manquant (lancer map.py d'abord)")
        print()