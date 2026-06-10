import sys
import math
import numpy as np
import osmnx as ox
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from main import analyser, cout_flotte, NOMS, VITESSE

FACTEUR = 400
FPS = 30


def metres(p1, p2):
    R = 6371000.0
    lon1, lat1 = p1
    lon2, lat2 = p2
    x = math.radians(lon2 - lon1) * math.cos(math.radians((lat1 + lat2) / 2)) * R
    y = math.radians(lat2 - lat1) * R
    return math.hypot(x, y)


def points_arete(G, u, v):
    data = None
    best = None
    if G.has_edge(u, v):
        for k, d in G[u][v].items():
            l = d.get('length', 1e18)
            if best is None or l < best:
                best = l
                data = d
    if data is not None and 'geometry' in data:
        return list(data['geometry'].coords)
    xu, yu = G.nodes[u]['x'], G.nodes[u]['y']
    xv, yv = G.nodes[v]['x'], G.nodes[v]['y']
    return [(xu, yu), (xv, yv)]


def polyligne(G, route):
    pts = []
    for u, v in zip(route, route[1:]):
        seg = points_arete(G, u, v)
        if pts and seg and pts[-1] == seg[0]:
            seg = seg[1:]
        pts.extend(seg)
    return pts


def main():
    secteur = sys.argv[1] if len(sys.argv) > 1 else "Outremont"
    sc = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    k = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    chemin = f"data/{secteur}/graphe.graphml"

    print(f"Calcul {secteur} scenario {sc} ({NOMS[sc]})...")
    r = analyser(chemin, sc)
    total_km = r["total"]
    c, h = cout_flotte(total_km, k)
    print(f"  couverture {r['couverture']:.0f}% | total {total_km:.1f}km | "
          f"{k} vehicule(s) | {h:.1f}h | {c:.0f}$")

    G = ox.load_graphml(chemin)
    route = [int(x) for x in r["route"]]
    requis = set((int(a), int(b)) for a, b in r["requis"])

    pts = polyligne(G, route)
    xy = np.array(pts)
    seg = np.array([metres(pts[i], pts[i + 1]) for i in range(len(pts) - 1)])
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    Ltot = cum[-1]
    arc = Ltot / k
    bornes = [j * arc for j in range(k + 1)]

    vit_ms = VITESSE * 1000 / 3600
    pas = vit_ms * FACTEUR / FPS
    nb_frames = int(arc / pas) + 1

    fig, ax = ox.plot_graph(
        G, show=False, close=False, node_size=0,
        edge_color="#e8e8e8", edge_linewidth=0.6, bgcolor="white"
    )

    for u, v in requis:
        if G.has_edge(u, v) or G.has_edge(v, u):
            uu, vv = (u, v) if G.has_edge(u, v) else (v, u)
            p = points_arete(G, uu, vv)
            xs = [a for a, _ in p]
            ys = [b for _, b in p]
            ax.plot(xs, ys, color="#f2b950", linewidth=1.2, zorder=2)

    def position(s):
        i = np.searchsorted(cum, s) - 1
        i = max(0, min(i, len(seg) - 1))
        if seg[i] == 0:
            return xy[i]
        f = (s - cum[i]) / seg[i]
        return xy[i] + f * (xy[i + 1] - xy[i])

    def points_entre(a, b):
        p0 = position(a)
        mask = (cum > a) & (cum < b)
        mid = xy[mask]
        p1 = position(b)
        xs = [p0[0]] + list(mid[:, 0]) + [p1[0]]
        ys = [p0[1]] + list(mid[:, 1]) + [p1[1]]
        return xs, ys

    couleurs = plt.cm.tab10(np.linspace(0, 1, 10))
    traces = []
    tetes = []
    for j in range(k):
        col = couleurs[j % 10]
        (t,) = ax.plot([], [], color=col, linewidth=2.0, zorder=3)
        (m,) = ax.plot([], [], "o", color=col, markersize=7, zorder=4)
        traces.append(t)
        tetes.append(m)
    titre = ax.set_title("", fontsize=10)

    def init():
        for t, m in zip(traces, tetes):
            t.set_data([], [])
            m.set_data([], [])
        return traces + tetes + [titre]

    def update(frame):
        f = min(frame / nb_frames, 1.0)
        for j in range(k):
            s = bornes[j] + f * arc
            xs, ys = points_entre(bornes[j], s)
            traces[j].set_data(xs, ys)
            p = position(s)
            tetes[j].set_data([p[0]], [p[1]])
        tmin = (f * arc / 1000 / VITESSE) * 60
        titre.set_text(f"{secteur} | S{sc} {NOMS[sc]} | couv {r['couverture']:.0f}% | "
                       f"{k} vehicule(s) | fin {tmin:.0f} min")
        return traces + tetes + [titre]

    ani = FuncAnimation(fig, update, frames=nb_frames + 1, init_func=init,
                        interval=1000 / FPS, blit=True, repeat=False)
    plt.show()


if __name__ == "__main__":
    main()