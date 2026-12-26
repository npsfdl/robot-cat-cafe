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
    sisa = list(ada)
    urutan, jalur, pos = [], [dapur], dapur

    while sisa:
        # 1. Prioritaskan urgensi tertinggi (-urgensi)
        # 2. Jika urgensi sama (misal semua 90), pilih meja dengan jarak Manhattan terdekat
        pilih_k = min(
            sisa,
            key=lambda k: (
                -urgensi(k["tunggu"], k["suhu"]),
                abs(k["pos"][0] - pos[0]) + abs(k["pos"][1] - pos[1])
            )
        )
        urutan.append(pilih_k)
        sisa.remove(pilih_k)
        jalur += algo(peta, pos, pilih_k["pos"])["jalur"][1:]
        pos = pilih_k["pos"]

    jalur += algo(peta, pos, dapur)["jalur"][1:]   # kembali ke dapur
    return jalur, urutan, sum(peta[r][c] for r, c in jalur[1:])

# ---------- gambar pixel art ----------
def petak(jenis, genap):
    lantai = (255,232,214) if genap else (250,218,205)
    s = pg.Surface((T, T))
    s.fill(lantai)
    if jenis == 3:                                        # karpet bintik
        s.fill((190,170,230))
        pg.draw.circle(s, (225,212,250), (4,4), 2)
        pg.draw.circle(s, (225,212,250), (12,12), 2)
    if jenis == 5:                                        # tumpahan susu
        pg.draw.ellipse(s, (130,200,235), (1,4,14,10))
        pg.draw.circle(s, (130,200,235), (12,4), 2)
        s.fill((255,255,255), (4,6,4,2))
    if jenis == 0:                                        # meja dan kue
        pg.draw.circle(s, (150,95,70), (8,9), 7)
        pg.draw.circle(s, (200,140,100), (8,7), 7)
        s.fill((255,250,240), (5,6,6,4))
        s.fill((255,130,160), (5,4,6,3))
        s.fill((220,40,70), (7,2,2,2))
    return s

def kucing(layar, x, y, bulu, t):
    g = (t//350) % 2
    gelap = (70,45,55)
    pg.draw.ellipse(layar, bulu, (x+3, y+9, 10, 7))
    pg.draw.line(layar, bulu, (x+12,y+13), (x+15,y+9+g*2), 2)
    pg.draw.polygon(layar, bulu, [(x+2,y+5),(x+2,y-1+g),(x+7,y+2+g)])
    pg.draw.polygon(layar, bulu, [(x+14,y+5),(x+14,y-1+g),(x+9,y+2+g)])
    pg.draw.ellipse(layar, bulu, (x+2, y+1+g, 12, 10))
    layar.fill(gelap, (x+5,y+5+g,1,2))
    layar.fill(gelap, (x+10,y+5+g,1,2))
    layar.fill((255,120,150), (x+7,y+7+g,2,1))
    layar.fill((255,170,185), (x+3,y+7+g,2,1))
    layar.fill((255,170,185), (x+11,y+7+g,2,1))

def gelembung(layar, huruf, x, y, lebar):
    teks = huruf.render("meow!", False, (220,30,90))
    w, h = teks.get_width()+6, teks.get_height()+2
    bx = min(x+8, lebar-w)
    by = max(y-h-2, 0)
    pg.draw.polygon(layar, (255,255,255), [(x+9,by+h-2),(x+15,by+h-2),(x+10,by+h+4)])
    pg.draw.rect(layar, (255,255,255), (bx,by,w,h), border_radius=5)
    pg.draw.rect(layar, (255,110,150), (bx,by,w,h), 1, border_radius=5)
    layar.blit(teks, (bx+3, by+1))

def robot(layar, x, y):
    t = pg.time.get_ticks()
    y -= (t//200) % 2
    bulu, gelap, mata = (255,255,255), (70,55,90), (120,250,230)
    pg.draw.ellipse(layar, (200,160,160), (x+1,y+14,14,4))
    pg.draw.polygon(layar, bulu, [(x,y+5),(x+1,y-4),(x+7,y+1)])
    pg.draw.polygon(layar, bulu, [(x+15,y+5),(x+14,y-4),(x+8,y+1)])
    layar.fill((255,150,180), (x+2,y-1,2,3))
    layar.fill((255,150,180), (x+12,y-1,2,3))
    pg.draw.rect(layar, bulu, (x-1,y,18,13), border_radius=6)
    pg.draw.rect(layar, gelap, (x+1,y+2,14,8), border_radius=3)
    for dx in (3,10):
        pg.draw.lines(layar, mata, False, [(x+dx,y+6),(x+dx+1,y+4),(x+dx+2,y+6)])
    layar.fill((255,150,180), (x+7,y+7,2,1))
    pg.draw.rect(layar, (255,120,150), (x+2,y+13,12,3), border_radius=1)
    pg.draw.circle(layar, (255,215,70), (x+8,y+15), 2)

def main():
    pg.init()
    jendela = pg.display.set_mode((470*SKALA, N*T*SKALA))
    pg.display.set_caption("Robot Kucing Cafe")
    layar = pg.Surface((470, N*T))
    huruf = pg.font.SysFont("consolas", 11, bold=True)
    ubin = {v: [petak(v, 0), petak(v, 1)] for v in (1,3,5,0)}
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
                if len(naik) < len(urutan) and p == urutan[len(naik)]["pos"]:
                 naik.add(p)

        t = pg.time.get_ticks()
        layar.fill((110,70,120))
        for r in range(N):
            for c in range(N):
                v = peta[r][c]
                layar.blit(ubin[v][(r+c) % 2], (c*T, r*T))
        i = int(langkah)
        for r, c in jalur[:i+1]:
            layar.fill((255,110,150), (c*T+7, r*T+7, 2, 2))
        pg.draw.rect(layar, (90,90,105), (dapur[1]*T+1, dapur[0]*T+1, 14, 14))
        layar.fill((230,230,235), (dapur[1]*T+4, dapur[0]*T+8, 8, 5))
        pg.draw.circle(layar, (250,250,250), (dapur[1]*T+8, dapur[0]*T+6), 4)
        for n, k in enumerate(pesanan):
            r, c = k["pos"]
            if k["pos"] not in naik:
                p = urgensi(k["tunggu"], k["suhu"])
                warna = (255,150,90) if p >= 70 else (250,215,120) if p >= 40 else (190,190,205)
                kucing(layar, c*T, r*T, warna, t + n*130)
                if p >= 70:
                    gelembung(layar, huruf, c*T, r*T, N*T)
                if k in urutan:
                    layar.blit(huruf.render(str(urutan.index(k)+1), False, (120,40,90)), (c*T-2, r*T-3))
            if n == pilih:
                pg.draw.rect(layar, (255,60,130), (c*T-1, r*T-2, T+2, T+3), 2, border_radius=4)
        a, b = jalur[i], jalur[min(i+1, len(jalur)-1)]
        sisa = langkah - i
        robot(layar, round((a[1]+(b[1]-a[1])*sisa)*T), round((a[0]+(b[0]-a[0])*sisa)*T))
        k = pesanan[pilih]
        teks = ["~ KAFE KUCING ~", "",
                f"Algoritma : {'A*' if nama_algo == 'astar' else 'DFS'}",
                f"Biaya rute: {total}",
                f"Terantar  : {sum(x['pos'] in naik for x in pesanan)}/{len(pesanan)}",
                f"Terkurung : {len(pesanan)-len(urutan)}", "",
                "PESANAN DIPILIH",
                f"Tunggu : {k['tunggu']} menit",
                f"Suhu   : {k['suhu']} C",
                f"Urgensi: {urgensi(k['tunggu'], k['suhu']):.0f}", "",
                "Klik lantai: meja", "Klik kucing: pilih", "Atas/bawah : tunggu",
                "Kiri/kanan : suhu", "A: A*/DFS", "SPASI: jalan",
                "F (tahan): cepat", "R: reset"]
        for y, s in enumerate(teks):
            layar.blit(huruf.render(s, False, (255,240,245)), (327, 6 + y*15))
        pg.transform.scale(layar, jendela.get_size(), jendela)
        pg.display.flip()

if __name__ == "__main__":
    main()
