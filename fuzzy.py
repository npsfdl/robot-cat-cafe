def segitiga(x, a, b, c):
    if x == b: return 1.0
    if x <= a or x >= c: return 0.0
    return (x-a)/(b-a) if x < b else (c-x)/(c-b)

def urgensi(tunggu, suhu):
    """tunggu 0-30 menit, suhu 20-80 C. Sugeno, 9 aturan. Hasil 0-100."""
    W = [segitiga(tunggu,0,0,15), segitiga(tunggu,5,15,25), segitiga(tunggu,15,30,30)]
    S = [segitiga(suhu,20,20,50), segitiga(suhu,35,50,65), segitiga(suhu,50,80,80)]
    aturan = [[50,30,10],    # baru   : dingin, hangat, panas
              [80,60,40],    # sedang
              [100,90,70]]   # lama
    w = [(min(W[i],S[j]), aturan[i][j]) for i in range(3) for j in range(3)]
    return sum(a*z for a, z in w) / sum(a for a, _ in w)
