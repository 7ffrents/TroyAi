"""
TroyAI Seviye 3: kelime parçası listesi (BPE) — Türkçe + kod karışımı üzerinde öğrenir.
Kullanım: python3 tokenizer_egit.py      Çıktı: tokenizer.json
"""
from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers

VOCAB = 8000
tok = Tokenizer(models.BPE())
tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False, use_regex=True)
tok.decoder = decoders.ByteLevel()
egitici = trainers.BpeTrainer(vocab_size=VOCAB, special_tokens=["<son>"],
                              initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), show_progress=False)
tok.train(["egitim_metni.txt"], egitici)
tok.save("tokenizer.json")
print("✅ tokenizer.json yazıldı, parça sayısı:", tok.get_vocab_size())

kel = open("muhammed_kelimeler.txt", encoding="utf-8").read().split()
bol = [(k, len(tok.encode(" " + k.lower()).ids)) for k in dict.fromkeys(kel)]
bol = [(k, n) for k, n in bol if n > 1]
print(f"Muhammed'in kelimelerinden tek parça olan: {len(set(kel)) - len(bol)}/{len(set(kel))}", "| bölünenler:", bol)
for ornek in ["def merhaba(ad):\n    print(ad)", "<div class=\"kutu\">Merhaba</div>", "Bugün hava çok güzel."]:
    print(len(tok.encode(ornek).ids), "parça ←", repr(ornek))
