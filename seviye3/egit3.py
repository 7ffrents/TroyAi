"""
TroyAI - Seviye 3: Kodcu Troy
Harf yerine kelime parçalarıyla (BPE) öğrenen küçük GPT. Gerçek Türkçe haber metniyle eğitilir.

Önce:       python3 tokenizer_egit.py
Çalıştırma: python3 egit3.py
Durdurma:   Ctrl+C (beyin kaydedilir, tekrar çalıştırınca kaldığı yerden devam eder)
"""
import math
import os
import sys
import time

import numpy as np
import torch
import torch.nn as nn
from tokenizers import Tokenizer
from torch.nn import functional as F

METIN = "egitim_metni.txt"
TOKEN_ONBELLEK = "tokenler3.npy"
BEYIN = "beyin3.pt"

BLOK = 256        # Troy aynı anda kaç parçaya bakar (kod için uzun)
KATMAN = 4
KAFA = 6
GENISLIK = 192
TOPLU = 16
ADIM = int(os.environ.get("ADIM", 2000))
OGRENME = 1.5e-3
RAPOR = 50
KAYIT = 100
ORNEK = 250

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
        q, k, v = [t.view(B, T, KAFA, C // KAFA).transpose(1, 2) for t in (q, k, v)]
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        return self.cikis(y.transpose(1, 2).contiguous().view(B, T, C))


class Blok(nn.Module):
    def __init__(self):
        super().__init__()
        self.n1 = nn.LayerNorm(GENISLIK)
        self.dikkat = Dikkat()
        self.n2 = nn.LayerNorm(GENISLIK)
        self.ag = nn.Sequential(nn.Linear(GENISLIK, 4 * GENISLIK), nn.GELU(), nn.Linear(4 * GENISLIK, GENISLIK))

    def forward(self, x):
        x = x + self.dikkat(self.n1(x))
        return x + self.ag(self.n2(x))


class KodcuTroy(nn.Module):
    def __init__(self, parca_sayisi):
        super().__init__()
        self.parca_gomme = nn.Embedding(parca_sayisi, GENISLIK)
        self.yer_gomme = nn.Embedding(BLOK, GENISLIK)
        self.bloklar = nn.Sequential(*[Blok() for _ in range(KATMAN)])
        self.son_norm = nn.LayerNorm(GENISLIK)
        self.kafa = nn.Linear(GENISLIK, parca_sayisi, bias=False)
        nn.init.normal_(self.parca_gomme.weight, std=0.02)
        nn.init.normal_(self.yer_gomme.weight, std=0.02)
        self.kafa.weight = self.parca_gomme.weight  # giriş ve çıkış aynı kelime parçası tablosunu paylaşır

    def forward(self, idx, hedef=None):
        T = idx.shape[1]
        x = self.parca_gomme(idx) + self.yer_gomme(torch.arange(T, device=idx.device))
        logits = self.kafa(self.son_norm(self.bloklar(x)))
        kayip = None if hedef is None else F.cross_entropy(logits.view(-1, logits.size(-1)), hedef.view(-1))
        return logits, kayip

    @torch.no_grad()
    def yaz(self, idx, uzunluk, sicaklik=0.8, ilk_k=40):
        for _ in range(uzunluk):
            logits, _ = self(idx[:, -BLOK:])
            l = logits[:, -1, :] / sicaklik
            if ilk_k:
                v, _ = torch.topk(l, ilk_k)
                l[l < v[:, [-1]]] = -float("inf")
            idx = torch.cat((idx, torch.multinomial(F.softmax(l, dim=-1), 1)), dim=1)
        return idx


def tokenleri_hazirla(tok):
    if os.path.exists(TOKEN_ONBELLEK):
        return np.load(TOKEN_ONBELLEK)
    print("📖 Metin kelime parçalarına çevriliyor (bir kere yapılır)...")
    metin = open(METIN, encoding="utf-8").read()
    bloklar = [metin[i:i + 200_000] for i in range(0, len(metin), 200_000)]
    ids = []
    for e in tok.encode_batch(bloklar):
        ids.extend(e.ids)
    a = np.array(ids, dtype=np.uint16)
    np.save(TOKEN_ONBELLEK, a)
    return a


def main():
    tok = Tokenizer.from_file("tokenizer.json")
    veri = torch.from_numpy(tokenleri_hazirla(tok).astype(np.int64))
    n = int(0.98 * len(veri))
    egitim, sinav = veri[:n], veri[n:]
    print(f"📚 {len(veri):,} kelime parçası ({len(egitim):,} eğitim, {len(sinav):,} sınav)")

    def parti(d):
        ix = torch.randint(len(d) - BLOK - 1, (TOPLU,))
        return torch.stack([d[i:i + BLOK] for i in ix]), torch.stack([d[i + 1:i + BLOK + 1] for i in ix])

    model = KodcuTroy(tok.get_vocab_size())
    opt = torch.optim.AdamW(model.parameters(), lr=OGRENME, weight_decay=0.01, betas=(0.9, 0.95))
    adim = 0
    if os.path.exists(BEYIN):
        k = torch.load(BEYIN, map_location="cpu")
        model.load_state_dict(k["model"]); opt.load_state_dict(k["opt"]); adim = k["adim"]
        print(f"🧠 Kayıtlı beyin bulundu, {adim}. adımdan devam ediliyor.")
    print(f"🎒 Kodcu Troy: {sum(p.numel() for p in model.parameters())/1e6:.2f} milyon parametre")
    print(f"🏋️ Eğitim: {adim} → {ADIM} adım (durdurmak için Ctrl+C)\n")

    def kaydet():
        torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "adim": adim,
                    "ayarlar": {"BLOK": BLOK, "KATMAN": KATMAN, "KAFA": KAFA, "GENISLIK": GENISLIK}}, BEYIN)

    @torch.no_grad()
    def sinav_kaybi():
        model.eval()
        t = sum(model(*parti(sinav))[1].item() for _ in range(10)) / 10
        model.train()
        return t

    def dene(bas):
        model.eval()
        ids = torch.tensor([tok.encode(bas).ids])
        s = tok.decode(model.yaz(ids, 100)[0].tolist())
        model.train()
        return s.replace("\n", " ⏎ ")

    ilk, t0 = adim, time.time()
    try:
        while adim < ADIM:
            lr = OGRENME * (adim + 1) / 100 if adim < 100 else \
                OGRENME * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * (adim - 100) / max(1, ADIM - 100))))
            for g in opt.param_groups:
                g["lr"] = lr
            x, y = parti(egitim)
            _, kayip = model(x, y)
            opt.zero_grad(set_to_none=True)
            kayip.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            adim += 1
            if adim % RAPOR == 0 or adim == ADIM:
                gecen = time.time() - t0
                kalan = gecen / (adim - ilk) * (ADIM - adim)
                print(f"Adım {adim:5d}/{ADIM} | kayıp {kayip.item():.3f} | sınav {sinav_kaybi():.3f} | kalan ~{kalan/60:.1f} dk", flush=True)
            if adim % KAYIT == 0 or adim == ADIM:
                kaydet()
            if adim % ORNEK == 0 or adim == ADIM:
                print("🐍 Troy:", dene("### python\ndef "))
                print("🌐 Troy:", dene("### html\n<!DOCTYPE html>\n<html"))
                print("💬 Troy:", dene("### turkce\nBugün hava"))
                print(flush=True)
    except KeyboardInterrupt:
        print("\n⏸️ Durduruldu.")
    kaydet()
    print(f"💾 Beyin kaydedildi: {BEYIN} ({adim}. adım)")


if __name__ == "__main__":
    main()
