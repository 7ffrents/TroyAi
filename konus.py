"""
TroyAI - Seviye 1: Bebek Troy ile konuşma
Çalıştırma: python3 konus.py
"""
import os

import torch

import egit

if not os.path.exists(egit.BEYIN_DOSYASI):
    print("Henüz beyin yok! Önce eğit: python3 egit.py")
    raise SystemExit

kayit = torch.load(egit.BEYIN_DOSYASI, map_location="cpu")
harfler = kayit["harfler"]
h2i = {h: i for i, h in enumerate(harfler)}
i2h = {i: h for i, h in enumerate(harfler)}

model = egit.BebekTroy(len(harfler))
model.load_state_dict(kayit["model"])
model.eval()


@torch.no_grad()
def devam_et(baslangic, en_fazla=200, sicaklik=0.7, satir_sonunda_dur=True):
    idx = torch.tensor([[h2i[h] for h in baslangic if h in h2i]], dtype=torch.long)
    cikti = ""
    for _ in range(en_fazla):
        logits, _ = model(idx[:, -egit.BLOK:])
        olasilik = torch.softmax(logits[:, -1, :] / sicaklik, dim=-1)
        yeni = torch.multinomial(olasilik, 1)
        harf = i2h[yeni.item()]
        if satir_sonunda_dur and harf == "\n":
            break
        cikti += harf
        idx = torch.cat((idx, yeni), dim=1)
    return cikti


print(f"👶 Bebek Troy uyandı! ({kayit['adim']}. adımda eğitilmiş beyin)")
print("Bir şey yaz ve Enter'a bas.")
print("  /yaz <başlangıç>  → Troy cümleyi devam ettirir (örn: /yaz Bir gün)")
print("  /cik              → çıkış\n")

while True:
    try:
        giris = input("Sen: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nTroy: Görüşürüz! 👋")
        break
    if not giris:
        continue
    if giris == "/cik":
        print("Troy: Görüşürüz! 👋")
        break
    if giris.startswith("/yaz"):
        bas = giris[4:].strip() or "Troy"
        print("Troy: " + bas + devam_et(bas, en_fazla=300, satir_sonunda_dur=False) + "\n")
        continue
    cevap = devam_et(f"Soru: {giris}\nTroy:").strip()
    print(f"Troy: {cevap}\n")
