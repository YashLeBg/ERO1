def loi_noeud(n, edges):
    res = [0] * n
    for u,v,_ in edges:
        res[u] -= 1
        res[v] += 1
    return res

def find_source_puit(bilan):
    s = []
    p = []
    for i in range(len(bilan)):
        if bilan[i] < 0:
            s.append((i, -bilan[i]))
        elif bilan[i] > 0:
            p.append((i, bilan[i]))
    return s, p

def Liste_adjacence(n, edges):
    L = {}
    for i in range(n):
        L[i] = []
    for u, v, w in edges:
        L[u].append((v, w))
    return L


def dijkstra(n, L, s):
    dist = [float('inf')] * n
    parent = [None] * n
    dist[s] = 0
    to_visit = [s]
    visit = [False] * n
    while len(to_visit) > 0:
        x = to_visit[0]
        for v in to_visit:
            if dist[v] < dist[x]:
                x = v
        to_visit.remove(x)
        visit[x] = True
        for y, w in L[x]:
            if visit[y]:
                continue

            if dist[y] > dist[x] + w:
                dist[y] = dist[x] + w
                parent[y] = x
                if y not in to_visit:
                    to_visit.append(y)
    return dist, parent

def vogel(sources, puits, dist):
    s = [[node, cap] for node, cap in sources]
    p = [[node, cap] for node, cap in puits]
    assignations = []

    while s and p:
        # penalites pour les sources
        pen_s = []
        for i, (ns, _) in enumerate(s):
            couts = sorted([dist[ns][np] for np, _ in p])
            if len(couts) >= 2:
                pen = couts[1] - couts[0]
            else:
                pen = couts[0]
            pen_s.append((pen, i, 'source'))

        # penalites pour les puits
        pen_p = []
        for j, (np, _) in enumerate(p):
            couts = sorted([dist[ns][np] for ns, _ in s])
            if len(couts) >= 2:
                pen = couts[1] - couts[0]
            else:
                pen = couts[0]
            pen_p.append((pen, j, 'puit'))

        # on prend la plus grande penalite
        all_pen = pen_s + pen_p
        all_pen.sort(reverse=True)
        _, idx, ntype = all_pen[0]

        if ntype == 'source':
            ns = s[idx][0]
            cap_s = s[idx][1]

            # on prend le puit le moins cher
            j_min = 0
            for j in range(len(p)):
                np_actuel = p[j][0]
                if dist[ns][np_actuel] < dist[ns][p[j_min][0]]:
                    j_min = j

            np = p[j_min][0]
            cap_p = p[j_min][1]

            # calcuer le flot et save
            flot = min(cap_s, cap_p)
            assignations.append((ns, np, flot))

            # reduire les capacités
            s[idx][1] -= flot
            p[j_min][1] -= flot

            # Supprimer si épuisé
            if s[idx][1] == 0:
                s.pop(idx)
            if p[j_min][1] == 0:
                p.pop(j_min)

        else:
            np = p[idx][0]
            cap_p = p[idx][1]

            i_min = 0
            for i in range(len(s)):
                ns_actuel = s[i][0]
                if dist[ns_actuel][np] < dist[s[i_min][0]][np]:
                    i_min = i

            ns = s[i_min][0]
            cap_s = s[i_min][1]

            flot = min(cap_s, cap_p)
            assignations.append((ns, np, flot))

            s[i_min][1] -= flot
            p[idx][1] -= flot

            if s[i_min][1] == 0:
                s.pop(i_min)
            if p[idx][1] == 0:
                p.pop(idx)

    return assignations