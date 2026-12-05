"""
TroyAI: beyni tarayıcı için dışa aktarır.
beyin.pt  ->  beyin.bin (ağırlıklar, float32) + beyin_b64.txt (aynısı, web için) + beyin.json (harfler, ayarlar, sıra)

Çalıştırma: .venv/bin/python3 disa_aktar.py
"""
import base64
import json
import os

import numpy as np
import torch

kayit = torch.load("beyin.pt", map_location="cpu")
model = kayit["model"]

sira = []
parcalar = []
konum = 0
for ad, t in model.items():
    a = t.detach().cpu().numpy().astype("<f4")
    sira.append({"ad": ad, "sekil": list(a.shape), "baslangic": konum})
    parcalar.append(a.ravel())
    konum += a.size

np.concatenate(parcalar).tofile("beyin.bin")
open("beyin_b64.txt", "w").write(base64.b64encode(open("beyin.bin", "rb").read()).decode())
meta = {"harfler": "".join(kayit["harfler"]), "ayarlar": kayit["ayarlar"], "adim": kayit["adim"], "tensorler": sira}
json.dump(meta, open("beyin.json", "w", encoding="utf-8"), ensure_ascii=False)
print(f"✅ beyin.bin ({os.path.getsize('beyin.bin')/1e6:.1f} MB) ve beyin.json yazıldı. Adım: {kayit['adim']}")
