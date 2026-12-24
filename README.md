# Robot Kucing Pengantar Pesanan di Kafe

Tugas Besar Praktikum Kecerdasan Buatan. Modul: A*, DFS, Logika Fuzzy.

## Cara menjalankan
Butuh Python 3 dan pygame-ce.

    python -m pip install -r requirements.txt
    python game.py

## Kontrol
- Spasi: jalan atau jeda; tahan F: cepat
- Klik lantai: tambah/hapus meja; klik pelanggan: pilih
- Panah atas/bawah: waktu tunggu; kiri/kanan: suhu makanan
- A: ganti A* / DFS; R: reset

## Isi
- game.py: program utama dan visualisasi
- pencarian.py: A* dan DFS
- fuzzy.py: urgensi pengantaran (9 aturan, Sugeno)
- config.json: peta dan pesanan
- grafik_fuzzy.py: grafik fungsi keanggotaan (butuh matplotlib)

## Bantuan AI dan referensi
Kode dibuat dengan bantuan Claude (Anthropic).

## Video demo
(tautan menyusul, opsional)
