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
