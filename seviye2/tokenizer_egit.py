"""
TroyAI Seviye 2: kelime parçası listesi (BPE tokenizer) eğitir.
Troy kelime parçalarını metinden kendisi öğrenir, hazır liste kullanılmaz.

Kullanım: python3 tokenizer_egit.py
Çıktı:    tokenizer.json
"""
from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers

VOCAB = 6000

tok = Tokenizer(models.BPE())
tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False, use_regex=True)
tok.decoder = decoders.ByteLevel()
egitici = trainers.BpeTrainer(
    vocab_size=VOCAB,
    special_tokens=["<son>"],
    initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),
    show_progress=False,
)
tok.train(["egitim_metni.txt"], egitici)
tok.save("tokenizer.json")
print("✅ tokenizer.json yazıldı, parça sayısı:", tok.get_vocab_size())

# Muhammed'in kelimeleri kaç parçaya bölünüyor?
kel = open("muhammed_kelimeler.txt", encoding="utf-8").read().split()
tek, bolunen = [], []
for k in dict.fromkeys(kel):
    n = len(tok.encode(" " + k.lower()).ids)
    (tek if n == 1 else bolunen).append((k, n))
print(f"tek parça olan: {len(tek)}/{len(tek) + len(bolunen)}")
print("bölünenler:", ", ".join(f"{k}={n}" for k, n in bolunen))
