"""Haber metni + Muhammed'in kelimelerini (+ varsa sözlük kelime listesini) birleştirip egitim_metni.txt yapar.
Kullanım: python3 veri_hazirla.py <haber_egitim.txt> [kelime_listesi.txt]"""
import random, sys
random.seed(5)
haber = open(sys.argv[1], encoding="utf-8").read()
satir = open("muhammed_kelimeler.txt", encoding="utf-8").read().strip()
kelimeler = satir.split()
parcalar = []
for _ in range(400):
    k = kelimeler[:]
    random.shuffle(k)
    for i in range(0, len(k), random.randint(4, 9)):
        grup = k[i:i + 9]
        parcalar.append(" ".join(grup).capitalize() + random.choice([".", "!", "", "?"]))
    parcalar.append(satir)
random.shuffle(parcalar)
# kelime satırlarını haberin içine serpiştir
haberler = haber.split("\n\n")
cikti = []
oran = max(1, len(parcalar) // len(haberler) + 1)
p = 0
for h in haberler:
    cikti.append(h)
    for _ in range(oran):
        if p < len(parcalar):
            cikti.append(parcalar[p]); p += 1
while p < len(parcalar):
    cikti.append(parcalar[p]); p += 1
# sözlük kelime listesi (isteğe bağlı): her kelime bir kere, 8-14 kelimelik satırlar halinde
if len(sys.argv) > 2:
    sozluk = []
    for l in open(sys.argv[2], encoding="utf-8").read().splitlines():
        l = l.strip()
        if l and not any(c in l for c in "/()0123456789") and len(l) <= 30:
            sozluk.append(l)
    sozluk = list(dict.fromkeys(sozluk))
    random.shuffle(sozluk)
    i = 0
    while i < len(sozluk):
        n = random.randint(8, 14)
        cikti.insert(random.randint(0, len(cikti)), ", ".join(sozluk[i:i + n]) + ".")
        i += n
    print("sözlük kelimesi:", len(sozluk))
open("egitim_metni.txt", "w", encoding="utf-8").write("\n\n".join(cikti))
print("kelime:", len(kelimeler), "| eklenen satır:", len(parcalar), "| toplam harf:", sum(len(c) for c in cikti))
