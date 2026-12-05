"""
TroyAI Seviye 3 (Kodcu Troy): Türkçe haber + Python/JavaScript/HTML/CSS kodu karışımı eğitim metni.
Kodu KENDİ bilgisayarındaki Python kurulumundan ve (varsa) Node paketlerinden toplar.

Kullanım: python3 veri_hazirla3.py <haber_egitim.txt> [kelime_listesi.txt] [kendi_kod_klasoru ...]
Çıktı:    egitim_metni.txt
Her belge "### tür" başlığıyla başlar (turkce, python, javascript, html, css) ve <son> ile biter.
"""
import hashlib, os, random, sys, sysconfig

random.seed(3)
HEDEF = {"python": 20_000_000, "javascript": 4_000_000, "html": 2_500_000, "css": 1_500_000, "turkce": 12_000_000}
UZANTI = {".py": "python", ".js": "javascript", ".mjs": "javascript", ".html": "html", ".htm": "html", ".css": "css"}
ATLA_KLASOR = {"test", "tests", "__pycache__", "testing", ".git", "lib2to3", "idlelib", "turtledemo", "ensurepip", "_vendor"}
ATLA_AD = ("_pb2", "generated", ".min.", "_test", "test_", "conftest")


def temiz_mi(s, tur):
    if len(s) > (40_000 if tur == "python" else 90_000) or len(s) < 150:
        return False
    satirlar = s.split("\n")
    if max(len(l) for l in satirlar) > (300 if tur == "python" else 600):       # sıkıştırılmış/üretilmiş kod
        return False
    harf = sum(c.isprintable() or c in "\n\t" for c in s) / len(s)
    return harf > 0.99


def kod_topla(kokler, ekstra_node):
    aday = {k: [] for k in ("python", "javascript", "html", "css")}
    for kok in kokler:
        for d, ds, fs in os.walk(kok):
            ds[:] = [x for x in ds if x not in ATLA_KLASOR]
            for f in fs:
                tur = UZANTI.get(os.path.splitext(f)[1].lower())
                if tur and not any(a in f.lower() for a in ATLA_AD):
                    aday[tur].append(os.path.join(d, f))
    return aday


def oku(yol):
    try:
        return open(yol, encoding="utf-8").read().replace("\r\n", "\n")
    except (UnicodeDecodeError, OSError):
        return None


def main():
    haber_yolu = sys.argv[1]
    sozluk_yolu = sys.argv[2] if len(sys.argv) > 2 and os.path.isfile(sys.argv[2]) else None
    kendi = [a for a in sys.argv[2:] if os.path.isdir(a)]
    kokler = [sysconfig.get_paths()["stdlib"], sysconfig.get_paths()["purelib"]]
    for n in ("/opt/node22/lib/node_modules", "/usr/lib/node_modules", "/usr/local/lib/node_modules"):
        if os.path.isdir(n):
            kokler.append(n)
    belgeler = []
    gorulen = set()
    aday = kod_topla(kokler, None)
    for tur, yollar in aday.items():
        random.shuffle(yollar)
        toplam = 0
        for y in yollar:
            if toplam >= HEDEF[tur]:
                break
            s = oku(y)
            if not s or not temiz_mi(s, tur):
                continue
            h = hashlib.md5(s.encode()).hexdigest()
            if h in gorulen:
                continue
            gorulen.add(h)
            belgeler.append(f"### {tur}\n{s.strip()}\n<son>")
            toplam += len(s)
        print(f"{tur:11s}: {toplam/1e6:5.1f} MB (aday dosya: {len(yollar)})")

    # kullanıcının kendi kodu: 10 kere tekrar (Türkçe yorumlu, öğretici)
    kendi_say = 0
    for kok in kendi:
        for d, ds, fs in os.walk(kok):
            for f in fs:
                tur = UZANTI.get(os.path.splitext(f)[1].lower())
                s = oku(os.path.join(d, f)) if tur else None
                if s and len(s) < 30_000 and "get-pip" not in f and temiz_mi(s, tur):
                    kendi_say += 1
                    belgeler.extend([f"### {tur}\n{s.strip()}\n<son>"] * 10)
    print("kendi kod dosyası:", kendi_say, "(her biri 10 kere)")

    # Türkçe haber + kelimeler
    haber = open(haber_yolu, encoding="utf-8").read().split("\n\n")
    toplam = 0
    for h in haber:
        if toplam >= HEDEF["turkce"]:
            break
        belgeler.append(f"### turkce\n{h.strip()}\n<son>")
        toplam += len(h)
    print(f"turkce     : {toplam/1e6:5.1f} MB")
    kel = open("muhammed_kelimeler.txt", encoding="utf-8").read().strip()
    kl = kel.split()
    for _ in range(300):
        random.shuffle(kl)
        belgeler.append("### turkce\n" + " ".join(kl).capitalize() + ".\n<son>")
        belgeler.append("### turkce\n" + kel + "\n<son>")
    if sozluk_yolu:
        sozluk = []
        for l in open(sozluk_yolu, encoding="utf-8").read().splitlines():
            l = l.strip()
            if l and not any(c in l for c in "/()0123456789") and len(l) <= 30:
                sozluk.append(l)
        sozluk = list(dict.fromkeys(sozluk)); random.shuffle(sozluk)
        for i in range(0, len(sozluk), 12):
            belgeler.append("### turkce\n" + ", ".join(sozluk[i:i + 12]) + ".\n<son>")
        print("sözlük kelimesi:", len(sozluk))
    random.shuffle(belgeler)
    metin = "\n".join(belgeler)
    open("egitim_metni.txt", "w", encoding="utf-8").write(metin)
    print(f"✅ egitim_metni.txt: {len(belgeler)} belge, {len(metin)/1e6:.1f} MB")


if __name__ == "__main__":
    main()
