import json, random, sys
import pygame as pg
from pencarian import astar, dfs
from fuzzy import urgensi

cfg = json.load(open("config.json"))
N, T, SKALA = cfg["ukuran"], 16, 2
dapur = tuple(cfg["dapur"])
acak = random.Random(7)

def muat():
    peta = [[1]*N for _ in range(N)]
    for nama, biaya in (("karpet",3), ("tumpahan",5), ("perabot",0)):
        for r1, c1, r2, c2 in cfg[nama]:
            for r in range(r1, r2+1):
                for c in range(c1, c2+1):
                    peta[r][c] = biaya
    return peta, [dict(k, pos=tuple(k["meja"])) for k in cfg["pesanan"]]

def rencana(peta, pesanan, algo):
    ada = [k for k in pesanan if dfs(peta, dapur, k["pos"])["jalur"]]   # DFS: cek terkurung
    urutan = sorted(ada, key=lambda k: -urgensi(k["tunggu"], k["suhu"]))  # fuzzy: urgen dulu
    jalur, pos = [dapur], dapur
    for tujuan in [k["pos"] for k in urutan] + [dapur]:
        jalur += algo(peta, pos, tujuan)["jalur"][1:]
        pos = tujuan
    return jalur, urutan, sum(peta[r][c] for r, c in jalur[1:])

# ---------- gambar pixel art ----------
def petak(jenis):
    warna = {1:(214,170,120), 3:(170,70,80), 5:(214,170,120), 0:(214,170,120)}
    s = pg.Surface((T, T))
    s.fill(warna[jenis])
    if jenis == 3:
        for x in range(2, T, 4):
            for y in range(2, T, 4):
                s.fill((225,160,120), (x, y, 1, 1))
    else:
        for y in (0, 8):
            s.fill((180,135,90), (0, y, T, 1))
            s.fill((180,135,90), (acak.randrange(T), y, 1, 8))
    if jenis == 5:
        pg.draw.ellipse(s, (110,185,230), (1,3,14,10))
        s.fill((230,250,255), (4,5,4,2))
    if jenis == 0:                                        # meja bundar
        pg.draw.circle(s, (95,55,35), (8,9), 7)
        pg.draw.circle(s, (140,90,55), (8,7), 7)
    return s

def pelanggan(layar, x, y, warna, t):
    naik = (t//400) % 2
    layar.fill((70,45,35), (x+4, y+11, 8, 4))
    layar.fill(warna, (x+5, y+7, 6, 6))
    layar.fill((240,195,150), (x+5, y+2+naik, 6, 5))
    layar.fill((50,30,20), (x+5, y+1+naik, 6, 2))

def robot(layar, x, y):
    bulu, gelap = (240,240,245), (40,40,55)
    pg.draw.polygon(layar, bulu, [(x+2,y+6),(x+3,y),(x+7,y+4)])
    pg.draw.polygon(layar, bulu, [(x+13,y+6),(x+12,y),(x+8,y+4)])
    pg.draw.rect(layar, bulu, (x+2,y+3,12,9), border_radius=3)
    pg.draw.rect(layar, gelap, (x+3,y+5,10,5))
    layar.fill((90,230,210), (x+5,y+6,2,2))
    layar.fill((90,230,210), (x+9,y+6,2,2))
    layar.fill((150,155,170), (x+1,y+12,14,2))
    layar.fill((250,150,60), (x+5,y+14,6,2))

def main():
    pg.init()
    jendela = pg.display.set_mode((470*SKALA, N*T*SKALA))
    pg.display.set_caption("Robot Kucing Cafe")
    layar = pg.Surface((470, N*T))
    huruf = pg.font.SysFont("consolas", 11, bold=True)
    ubin = {v: [petak(v) for _ in range(4)] for v in (1,3,5,0)}
    peta, pesanan = muat()
    nama_algo, pilih = "astar", 0
    jam = pg.time.Clock()

    def ulang():
        j, u, b = rencana(peta, pesanan, {"astar": astar, "dfs": dfs}[nama_algo])
        return j, u, b, 0.0, False, set()

    jalur, urutan, total, langkah, jalan, naik = ulang()
    while True:
        dt = jam.tick(30) / 1000
        berubah = False
        for e in pg.event.get():
            if e.type == pg.QUIT:
                pg.quit(); sys.exit()
            if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                c, r = e.pos[0]//SKALA//T, e.pos[1]//SKALA//T
                if c < N and r < N:
                    kena = [i for i, k in enumerate(pesanan) if k["pos"] == (r, c)]
                    if kena:
                        pilih = kena[0]
                    elif (r, c) != dapur:
                        peta[r][c] = 1 if peta[r][c] == 0 else 0
                        berubah = True
            if e.type == pg.KEYDOWN:
                k = pesanan[pilih]
                if e.key in (pg.K_UP, pg.K_DOWN):
                    k["tunggu"] = max(0, min(30, k["tunggu"] + (1 if e.key == pg.K_UP else -1)))
                    berubah = True
                if e.key in (pg.K_LEFT, pg.K_RIGHT):
                    k["suhu"] = max(20, min(80, k["suhu"] + (5 if e.key == pg.K_RIGHT else -5)))
                    berubah = True
                if e.key == pg.K_a:
                    nama_algo = "dfs" if nama_algo == "astar" else "astar"
                    berubah = True
                if e.key == pg.K_SPACE:
                    jalan = not jalan
                if e.key == pg.K_r:
                    peta, pesanan = muat()
                    berubah = True
        if berubah:
            jalur, urutan, total, langkah, jalan, naik = ulang()

        if jalan:
            cepat = 30 if pg.key.get_pressed()[pg.K_f] else 8
            sebelum = int(langkah)
            langkah = min(langkah + cepat*dt, len(jalur)-1)
            for p in jalur[sebelum:int(langkah)+1]:
                naik.add(p)

        t = pg.time.get_ticks()
        layar.fill((25,22,30))
        for r in range(N):
            for c in range(N):
                v = peta[r][c]
                layar.blit(ubin[v][(r*7+c*13) % len(ubin[v])], (c*T, r*T))
        i = int(langkah)
        for r, c in jalur[:i+1]:
            layar.fill((255,210,90), (c*T+7, r*T+7, 2, 2))
        pg.draw.rect(layar, (90,90,105), (dapur[1]*T+1, dapur[0]*T+1, 14, 14))
        layar.fill((230,230,235), (dapur[1]*T+4, dapur[0]*T+8, 8, 5))
        pg.draw.circle(layar, (250,250,250), (dapur[1]*T+8, dapur[0]*T+6), 4)
        for n, k in enumerate(pesanan):
            r, c = k["pos"]
            if k["pos"] not in naik:
                p = urgensi(k["tunggu"], k["suhu"])
                warna = (220,50,50) if p >= 70 else (240,190,40) if p >= 40 else (70,190,90)
                pelanggan(layar, c*T, r*T, warna, t + n*130)
                if k in urutan:
                    layar.blit(huruf.render(str(urutan.index(k)+1), False, (255,255,255)), (c*T-1, r*T-2))
            if n == pilih:
                pg.draw.rect(layar, (255,255,255), (c*T, r*T, T, T), 1)
        a, b = jalur[i], jalur[min(i+1, len(jalur)-1)]
        sisa = langkah - i
        robot(layar, round((a[1]+(b[1]-a[1])*sisa)*T), round((a[0]+(b[0]-a[0])*sisa)*T))
        k = pesanan[pilih]
        teks = ["KAFE KUCING", "",
                f"Algoritma : {'A*' if nama_algo == 'astar' else 'DFS'}",
                f"Biaya rute: {total}",
                f"Terantar  : {sum(x['pos'] in naik for x in pesanan)}/{len(pesanan)}",
                f"Terkurung : {len(pesanan)-len(urutan)}", "",
                "PESANAN DIPILIH",
                f"Tunggu : {k['tunggu']} menit",
                f"Suhu   : {k['suhu']} C",
                f"Urgensi: {urgensi(k['tunggu'], k['suhu']):.0f}", "",
                "Klik lantai: meja", "Klik orang : pilih", "Atas/bawah : tunggu",
                "Kiri/kanan : suhu", "A: A*/DFS", "SPASI: jalan",
                "F (tahan): cepat", "R: reset"]
        for y, s in enumerate(teks):
            layar.blit(huruf.render(s, False, (235,235,235)), (327, 6 + y*15))
        pg.transform.scale(layar, jendela.get_size(), jendela)
        pg.display.flip()

if __name__ == "__main__":
    main()
