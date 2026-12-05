"""
TroyAI - Seviye 1: Bebek Troy
Harf harf yazmayı öğrenen minik bir beyin (küçük bir GPT).
Ekran kartı gerekmez, işlemcide çalışır.

Çalıştırma:  python3 egit.py
Durdurma:    Ctrl+C  (beyin kaydedilir, sonra kaldığı yerden devam eder)
"""
import math
import os
import time

import torch
import torch.nn as nn
from torch.nn import functional as F

# ---------------- Ayarlar ----------------
VERI_DOSYASI = "veri.txt"
BEYIN_DOSYASI = "beyin.pt"

BLOK = 128          # Troy aynı anda kaç harfe bakabilir
KATMAN = 4          # beynin kat sayısı
KAFA = 4            # dikkat kafası sayısı
GENISLIK = 128      # her harfin beyindeki "boyutu"
TOPLU = 32          # bir adımda kaç örnek okur
ADIM = 3000         # toplam eğitim adımı
OGRENME = 1e-3      # öğrenme hızı
RAPOR = 100         # kaç adımda bir durum yazsın
ORNEK = 500         # kaç adımda bir örnek cümle kursun
# -----------------------------------------

torch.manual_seed(1337)
torch.set_num_threads(max(1, os.cpu_count() or 1))


class Dikkat(nn.Module):
    def __init__(self):
        super().__init__()
        self.qkv = nn.Linear(GENISLIK, 3 * GENISLIK)
        self.cikis = nn.Linear(GENISLIK, GENISLIK)

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = self.qkv(x).split(GENISLIK, dim=2)
        q = q.view(B, T, KAFA, C // KAFA).transpose(1, 2)
        k = k.view(B, T, KAFA, C // KAFA).transpose(1, 2)
        v = v.view(B, T, KAFA, C // KAFA).transpose(1, 2)
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        y = y.transpose(1, 2).contiguous().view(B, T, C)
        return self.cikis(y)


class Blok(nn.Module):
    def __init__(self):
        super().__init__()
        self.n1 = nn.LayerNorm(GENISLIK)
        self.dikkat = Dikkat()
        self.n2 = nn.LayerNorm(GENISLIK)
        self.ag = nn.Sequential(
            nn.Linear(GENISLIK, 4 * GENISLIK),
            nn.GELU(),
            nn.Linear(4 * GENISLIK, GENISLIK),
        )

    def forward(self, x):
        x = x + self.dikkat(self.n1(x))
        x = x + self.ag(self.n2(x))
        return x


class BebekTroy(nn.Module):
    def __init__(self, harf_sayisi):
        super().__init__()
        self.harf_gomme = nn.Embedding(harf_sayisi, GENISLIK)
        self.yer_gomme = nn.Embedding(BLOK, GENISLIK)
        self.bloklar = nn.Sequential(*[Blok() for _ in range(KATMAN)])
        self.son_norm = nn.LayerNorm(GENISLIK)
        self.kafa = nn.Linear(GENISLIK, harf_sayisi)

    def forward(self, idx, hedef=None):
        B, T = idx.shape
        yer = torch.arange(T, device=idx.device)
        x = self.harf_gomme(idx) + self.yer_gomme(yer)
        x = self.bloklar(x)
        logits = self.kafa(self.son_norm(x))
        kayip = None
        if hedef is not None:
            kayip = F.cross_entropy(logits.view(-1, logits.size(-1)), hedef.view(-1))
        return logits, kayip

    @torch.no_grad()
    def yaz(self, idx, uzunluk, sicaklik=0.8):
        for _ in range(uzunluk):
            idx_k = idx[:, -BLOK:]
            logits, _ = self(idx_k)
            olasilik = F.softmax(logits[:, -1, :] / sicaklik, dim=-1)
            yeni = torch.multinomial(olasilik, num_samples=1)
            idx = torch.cat((idx, yeni), dim=1)
        return idx


def main():
    if not os.path.exists(VERI_DOSYASI):
        print(f"'{VERI_DOSYASI}' bulunamadı. egit.py ile aynı klasörde olmalı.")
        return

    metin = open(VERI_DOSYASI, encoding="utf-8").read()
    harfler = sorted(set(metin))
    h2i = {h: i for i, h in enumerate(harfler)}
    i2h = {i: h for i, h in enumerate(harfler)}
    kodla = lambda s: [h2i[h] for h in s if h in h2i]
    coz = lambda l: "".join(i2h[i] for i in l)

    veri = torch.tensor(kodla(metin), dtype=torch.long)
    n = int(0.9 * len(veri))
    egitim, sinav = veri[:n], veri[n:]

    def parti(hangi):
        d = egitim if hangi == "egitim" else sinav
        ix = torch.randint(len(d) - BLOK - 1, (TOPLU,))
        x = torch.stack([d[i:i + BLOK] for i in ix])
        y = torch.stack([d[i + 1:i + BLOK + 1] for i in ix])
        return x, y

    model = BebekTroy(len(harfler))
    opt = torch.optim.AdamW(model.parameters(), lr=OGRENME, weight_decay=0.01)
    baslangic_adim = 0

    if os.path.exists(BEYIN_DOSYASI):
        kayit = torch.load(BEYIN_DOSYASI, map_location="cpu")
        if kayit.get("harfler") == harfler:
            model.load_state_dict(kayit["model"])
            opt.load_state_dict(kayit["opt"])
            baslangic_adim = kayit["adim"]
            print(f"🧠 Kayıtlı beyin bulundu, {baslangic_adim}. adımdan devam ediliyor.")
        else:
            print("⚠️ Kayıtlı beyin farklı bir metinle eğitilmiş, sıfırdan başlanıyor.")

    parametre = sum(p.numel() for p in model.parameters())
    print(f"👶 Bebek Troy: {parametre/1e6:.2f} milyon parametre, {len(harfler)} farklı harf, "
          f"{len(metin):,} harflik metin")
    print(f"🏋️ Eğitim başlıyor: {baslangic_adim} → {ADIM} adım (durdurmak için Ctrl+C)\n")

    def kaydet(adim):
        torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "adim": adim,
                    "harfler": harfler,
                    "ayarlar": {"BLOK": BLOK, "KATMAN": KATMAN, "KAFA": KAFA, "GENISLIK": GENISLIK}},
                   BEYIN_DOSYASI)

    @torch.no_grad()
    def sinav_kaybi():
        model.eval()
        toplam = 0.0
        for _ in range(10):
            x, y = parti("sinav")
            toplam += model(x, y)[1].item()
        model.train()
        return toplam / 10

    adim = baslangic_adim
    t0 = time.time()
    try:
        while adim < ADIM:
            # öğrenme hızı: önce ısınma, sonra yavaşça azalma
            if adim < 100:
                lr = OGRENME * (adim + 1) / 100
            else:
                oran = (adim - 100) / max(1, ADIM - 100)
                lr = OGRENME * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * oran)))
            for g in opt.param_groups:
                g["lr"] = lr

            x, y = parti("egitim")
            _, kayip = model(x, y)
            opt.zero_grad(set_to_none=True)
            kayip.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            adim += 1

            if adim % RAPOR == 0 or adim == ADIM:
                gecen = time.time() - t0
                kalan = gecen / (adim - baslangic_adim) * (ADIM - adim)
                print(f"Adım {adim:5d}/{ADIM} | kayıp {kayip.item():.3f} | sınav {sinav_kaybi():.3f} | "
                      f"kalan ~{kalan/60:.1f} dk")
            if adim % ORNEK == 0 or adim == ADIM:
                kaydet(adim)
                model.eval()
                bas = torch.tensor([kodla("Troy")], dtype=torch.long)
                print("💬 Troy deniyor: " + coz(model.yaz(bas, 150)[0].tolist()).replace("\n", " ⏎ "))
                print()
                model.train()
    except KeyboardInterrupt:
        print("\n⏸️ Durduruldu.")

    kaydet(adim)
    print(f"💾 Beyin kaydedildi: {BEYIN_DOSYASI} ({adim}. adım)")
    if adim >= ADIM:
        print("🎉 Eğitim bitti! Troy ile konuşmak için: python3 konus.py")


if __name__ == "__main__":
    main()
