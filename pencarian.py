import heapq, time

def tetangga(peta, p):
    n = len(peta)
    for dr, dc in ((1,0),(0,1),(-1,0),(0,-1)):
        r, c = p[0]+dr, p[1]+dc
        if 0 <= r < n and 0 <= c < n and peta[r][c] > 0:   # 0 = meja
            yield (r, c)

def hasil(peta, induk, tujuan, diperiksa, mulai):
    jalur, p = [], tujuan
    while p is not None and tujuan in induk:
        jalur.append(p)
        p = induk[p]
    jalur.reverse()
    return {"jalur": jalur, "langkah": len(jalur)-1,
            "biaya": sum(peta[r][c] for r, c in jalur[1:]) if jalur else float("inf"),
            "diperiksa": diperiksa, "waktu_ms": (time.perf_counter()-mulai)*1000}

def astar(peta, awal, tujuan):
    mulai = time.perf_counter()
    # Manhattan x 1 (biaya terkecil) tidak pernah melebihi biaya asli: admissible
    h = lambda p: abs(p[0]-tujuan[0]) + abs(p[1]-tujuan[1])
    antrean, g, induk, tutup = [(h(awal), awal)], {awal: 0}, {awal: None}, set()
    while antrean:
        _, p = heapq.heappop(antrean)
        if p in tutup:
            continue
        tutup.add(p)
        if p == tujuan:
            break
        for q in tetangga(peta, p):
            baru = g[p] + peta[q[0]][q[1]]
            if baru < g.get(q, float("inf")):
                g[q], induk[q] = baru, p
                heapq.heappush(antrean, (baru + h(q), q))
    return hasil(peta, induk, tujuan, len(tutup), mulai)

def dfs(peta, awal, tujuan):
    mulai = time.perf_counter()
    tumpukan, induk, tutup = [(awal, None)], {}, set()
    while tumpukan:
        p, asal = tumpukan.pop()
        if p in tutup:
            continue
        tutup.add(p)
        induk[p] = asal
        if p == tujuan:
            break
        for q in tetangga(peta, p):
            if q not in tutup:
                tumpukan.append((q, p))
    return hasil(peta, induk, tujuan, len(tutup), mulai)
