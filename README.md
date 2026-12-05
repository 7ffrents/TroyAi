# TroyAI 🤖

Frdji Troy'un sıfırdan, seviye seviye geliştirilen yapay zekâsı.

## Seviyeler

| Seviye | Ad | Durum |
|---|---|---|
| 1 | 👶 Bebek Troy: harf harf yazmayı öğrenen minik beyin | ✅ Hazır |
| 2 | 📚 Okul Çağı Troy: kelime parçalarıyla öğrenme | ⏳ Sırada |
| 3 | 🧠 Büyük Troy: daha büyük beyin, daha çok Türkçe metin | ⏳ |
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
