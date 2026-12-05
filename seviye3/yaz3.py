"""
TroyAI Seviye 3: Kodcu Troy ile yazma.
Çalıştırma: .venv/bin/python3 yaz3.py
Tür seç (python, html, css, javascript, turkce), bir başlangıç yaz, Troy devam ettirsin.
"""
import torch
from tokenizers import Tokenizer

import egit3

tok = Tokenizer.from_file("tokenizer.json")
k = torch.load("agirlik3.pt", map_location="cpu")
model = egit3.KodcuTroy(tok.get_vocab_size())
model.load_state_dict(k["model"])
model.eval()
son = tok.token_to_id("<son>")
print(f"💻 Kodcu Troy uyandı! ({k['adim']}. adım). Çıkmak için boş bırak ve Enter'a bas.\n")

while True:
    tur = input("Tür (python/html/css/javascript/turkce) [python]: ").strip().lower() or "python"
    if tur == "q":
        break
    bas = input("Başlangıç (örn: def topla): ").replace("\\n", "\n")
    ids = torch.tensor([tok.encode(f"### {tur}\n{bas}").ids])
    cikti = model.yaz(ids, 150, sicaklik=0.7)[0].tolist()
    print("\n" + tok.decode(cikti).split("\n", 1)[1] + "\n" + "-" * 40)
