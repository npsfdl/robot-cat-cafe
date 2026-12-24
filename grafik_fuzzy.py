import matplotlib.pyplot as plt
from fuzzy import segitiga, urgensi, KELUARAN

def gambar(ax, judul, awal, akhir, himpunan):
    x = [awal + i*(akhir-awal)/600 for i in range(601)]
    for nama, abc in himpunan:
        ax.plot(x, [segitiga(v, *abc) for v in x], label=nama)
    ax.set_title(judul); ax.set_ylabel("derajat keanggotaan"); ax.legend()

fig, ax = plt.subplots(3, 1, figsize=(7, 9))
gambar(ax[0], "Masukan: waktu tunggu (menit)", 0, 30,
       [("baru",(0,0,15)), ("sedang",(5,15,25)), ("lama",(15,30,30))])
gambar(ax[1], "Masukan: suhu makanan (°C)", 20, 80,
       [("dingin",(20,20,50)), ("hangat",(35,50,65)), ("panas",(50,80,80))])
for (nama, z), warna in zip(KELUARAN.items(), ("C0","C1","C2")):
    ax[2].vlines(z, 0, 1, colors=warna, lw=3, label=f"{nama} ({z})")
ax[2].set_xlim(0, 100); ax[2].set_ylim(0, 1.1); ax[2].legend()
ax[2].set_title("Keluaran: urgensi (singleton Sugeno)"); ax[2].set_ylabel("derajat keanggotaan")
plt.tight_layout()
plt.savefig("grafik_fuzzy.png", dpi=200)

print("tunggu  suhu  urgensi")
for t, s in ((0,80), (5,70), (15,50), (22,40), (30,20)):
    print(f"{t:>6} {s:>5} {urgensi(t,s):>8.1f}")
