# TroyAI 🤖

Frdji Troy'un sıfırdan, seviye seviye geliştirilen yapay zekâsı.

## Seviyeler

| Seviye | Ad | Durum |
|---|---|---|
| 1 | 👶 Bebek Troy: harf harf yazmayı öğrenen minik beyin | ✅ Hazır |
| 2 | 📚 Okul Çağı Troy: kelime parçalarıyla öğrenme, gerçek Türkçe haber metni | ✅ Hazır (`seviye2/`) |
| 3 | 💻 Kodcu Troy: Türkçe + Python/JavaScript/HTML/CSS kodu | ✅ İlk sürüm (`seviye3/`), saçmalıyor ama kod şeklinde yazıyor |
| 4 | 💬 Sohbetçi Troy: Kodcu Troy'un beyni + soru-cevap eğitimi | ✅ İlk sürüm (`seviye4/`), selamlaşır, basit bilgi ve hazır kod verir; hesap yapamaz |
| 5 | 🧠 Hafızalı Troy: önceki 2 soru-cevabı hatırlar, daha çok bilgi (plaka, İngilizce, sayılar) | ✅ İlk sürüm (`seviye5/`) |
| 4 | 💬 Sohbetçi Troy: soru-cevap öğrenme | ⏳ |
| 5 | 🌐 Webli Troy: tarayıcıdan sohbet | ⏳ |

## Seviye 1: Bebek Troy

Küçük bir GPT modeli (yaklaşık 0,8 milyon parametre). Ekran kartı gerekmez, işlemcide birkaç dakikada eğitilir.

| Dosya | Ne işe yarar |
|---|---|
| `veri.txt` | Troy'un okuyup öğrendiği Türkçe metin |
| `egit.py` | Troy'u eğitir, beyni `beyin.pt` dosyasına kaydeder |
| `konus.py` | Eğitilmiş Troy ile konuşma |
| `kur.sh` | PyTorch'u (CPU) kurar |
| `disa_aktar.py` | Beyni web için dışa aktarır (`beyin.json`, `beyin.bin`, `beyin_b64.txt`) |
| `troy.js` | Troy'un beyninin JavaScript sürümü (PyTorch ile aynı sonucu verir) |
| `index.html` | Tarayıcıda Troy ile sohbet sayfası, sunucu gerekmez |

### Çalıştırma (Kubuntu / Ubuntu)

```bash
sudo apt install -y git python3-venv
git clone https://github.com/7ffrents/TroyAi.git
cd TroyAi
bash kur.sh
.venv/bin/python3 egit.py
.venv/bin/python3 konus.py
```

Eğitimi `Ctrl+C` ile durdurursan beyin kaydedilir, tekrar `egit.py` çalıştırınca kaldığı yerden devam eder.

`konus.py` içinde:
- Normal bir şey yazarsan Troy cevap verir (örn: `Sen kimsin?`)
- `/yaz Bir gün` yazarsan Troy cümleyi devam ettirir
- `/cik` ile çıkılır

## Tarayıcıda Troy

`index.html`, `troy.js`, `beyin.json` ve `beyin_b64.txt` aynı klasörde durunca Troy tarayıcının içinde çalışır. Yeniden eğitince:

```bash
.venv/bin/python3 disa_aktar.py
```

GitHub Pages açıksa (Settings → Pages → main) sayfa `https://7ffrents.github.io/TroyAi/` adresinde yayınlanır.

## Seviye 2 ve 3

- `seviye2/`: Okul Çağı Troy. 3 milyon parametre, 6000 kelime parçası, haber metniyle eğitildi (2000 adım).
- `seviye3/`: Kodcu Troy. 3,4 milyon parametre, 8000 kelime parçası, Türkçe + kod karışımıyla eğitildi (1500 adım).
- Eğitim verisi (haber metni, kod) repoda **yok**: haber metni telifli, kod kendi bilgisayardaki Python kurulumundan toplanır (`seviye3/veri_hazirla3.py`).
- Hazır ağırlıklar repoda: `seviye2/agirlik2.pt`, `seviye3/agirlik3.pt`.

Kodcu Troy ile yazmak için:

```bash
cd seviye3
../.venv/bin/python3 yaz3.py
```

## Seviye 4: Sohbetçi Troy

- `seviye4/veri_hazirla4.py`: elle yazılmış kalıplardan soru-cevap verisi üretir (`sohbet_veri.txt`, `sohbet_test.txt`).
- `TroyAI.py` artık `sohbet_veri.txt`'i bulursa eğitim partilerinin %35'ini soru-cevap verisinden alır; Konuşma penceresinde `sohbet` türü soruya cevap verir.
- `seviye4/agirlik4.pt`: Kodcu Troy'un 28.709 adımlık beyni + 2.500 adım soru-cevap eğitimi (toplam 31.209 adım).
- Sınır: Troy her soruyu tek başına görür (önceki sohbeti hatırlamaz), hesap yapamaz (eğitimde görmediği işlemlerin çoğunu yanlış bilir), bilmediği konuda uydurabilir.

## Seviye 5: Hafızalı Troy

- `seviye5/veri_hazirla5.py`: Seviye 4 verisine plakalar, sayıların yazıyla yazılışı, İngilizce kelimeler, Türkiye/dünya/bilgisayar bilgisi ve çok turlu sohbet belgeleri ekler (~10.000 belge).
- Çok turlu belgeler: isim hatırlama, "Peki Japonya'nın başkenti?" gibi devam soruları, "bir daha söyle", rastgele geçmişli sorular.
- `TroyAI.py`: Konuşma penceresi son 2 soru-cevabı Troy'a geçmiş olarak verir (`YENİ SOHBET` düğmesi geçmişi siler). Karışım oranı `TROY_SOHBET` ortam değişkeniyle ayarlanır (varsayılan 0.35).
- `seviye5/agirlik5.pt`: 28.709 adımlık Kodcu Troy + soru-cevap turları (toplam 37.909 adım).
- Ölçümler (eğitimde olmayan sorularla): plaka il→kod 20/20, İngilizce kelime 20/20, sayıyı yazıyla yazma 5/15, yeni isimleri hatırlama 4/6, kod görevleri yeni soru kalıbıyla 68/106. Hesap yapamaz (eğitimde görmediği işlemlerin çoğunda yanılır).

## Tarayıcıda Troy (`web/`)
Seviye 5 beyninin (37.909 adım) tarayıcıda çalışan hali: sunucu yok, kütüphane yok.
- `web/troy2.js`: ByteLevel BPE belirteci + 4 katmanlı GPT ileri geçişi (KV önbellekli), saf JavaScript
- `web/agirlik.txt`: ağırlıklar (fp16, base64), `web/meta.json`: tensör listesi + belirteç
- `web/index.html`: ROG kırmızı-siyah terminal sohbeti (tür, sıcaklık, son 2 turu hatırlama, YENİ SOHBET)
- PyTorch ile doğrulandı: belirteç çıktıları birebir aynı, logit farkı ~0,02 (fp16 yuvarlaması)
- Yerelde denemek için: `cd web && python3 -m http.server` ve tarayıcıda `localhost:8000`
