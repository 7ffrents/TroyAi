"""
TroyAI Seviye 5 (Hafızalı Troy): Seviye 4 verisine şunları ekler:
  - plaka kodları (81 il), sayıların yazıyla yazılışı, küçük İngilizce sözlük, daha çok Türkiye/dünya/bilgisayar bilgisi
  - çok turlu sohbet: isim hatırlama, "peki ya ...?" devam soruları, "tekrar söyle", rastgele geçmişli sorular
  - 0-30 arası toplama/çıkarma, 0-12 çarpma tabloları, daha çok Python/HTML/CSS/JavaScript görevi

Çıktı: sohbet_veri.txt, sohbet_test5.txt     Kullanım: python3 veri_hazirla5.py
Belge biçimi (çok turlu olabilir):
  ### sohbet \n Soru: ... \n Cevap: ... \n [Soru: ... \n Cevap: ... \n] <son>
"""
import os
import random
import sys

AYNI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AYNI, "..", "seviye4"))
import veri_hazirla4 as v4  # noqa: E402

random.seed(5)

# ------------------------------------------------------------------ sayılar yazıyla
BIRLER = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
ONLAR = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]


def sayi_kelime(n):
    if n == 0:
        return "sıfır"
    p = []
    y, k = divmod(n, 100)
    if y:
        p.append(("" if y == 1 else BIRLER[y] + " ") + "yüz")
    o, b = divmod(k, 10)
    if o:
        p.append(ONLAR[o])
    if b:
        p.append(BIRLER[b])
    return " ".join(p)


def sayilar_uret():
    cikti = []
    for n in list(range(0, 121)) + random.sample(range(121, 1000), 60):
        k = sayi_kelime(n)
        for kalip in (f"{n} sayısı yazıyla nasıl yazılır", f"{n} yazıyla ne olur", f"{n} sayısını yazıyla yaz",
                      f"{n} yazıyla nasıl yazılır"):
            cikti.append((v4.gurultu(kalip), f"{n} = {k}"))
        cikti.append((f"{k} kaçtır", f"{k} = {n}"))
        cikti.append((f"{k} sayısı kaç eder", f"{k} = {n}"))
    return cikti


# ------------------------------------------------------------------ plakalar
IL = ["Adana", "Adıyaman", "Afyonkarahisar", "Ağrı", "Amasya", "Ankara", "Antalya", "Artvin", "Aydın", "Balıkesir",
      "Bilecik", "Bingöl", "Bitlis", "Bolu", "Burdur", "Bursa", "Çanakkale", "Çankırı", "Çorum", "Denizli",
      "Diyarbakır", "Edirne", "Elazığ", "Erzincan", "Erzurum", "Eskişehir", "Gaziantep", "Giresun", "Gümüşhane", "Hakkari",
      "Hatay", "Isparta", "Mersin", "İstanbul", "İzmir", "Kars", "Kastamonu", "Kayseri", "Kırklareli", "Kırşehir",
      "Kocaeli", "Konya", "Kütahya", "Malatya", "Manisa", "Kahramanmaraş", "Mardin", "Muğla", "Muş", "Nevşehir",
      "Niğde", "Ordu", "Rize", "Sakarya", "Samsun", "Siirt", "Sinop", "Sivas", "Tekirdağ", "Tokat",
      "Trabzon", "Tunceli", "Şanlıurfa", "Uşak", "Van", "Yozgat", "Zonguldak", "Aksaray", "Bayburt", "Karaman",
      "Kırıkkale", "Batman", "Şırnak", "Bartın", "Ardahan", "Iğdır", "Yalova", "Karabük", "Kilis", "Osmaniye", "Düzce"]


def plaka_uret():
    cikti = []
    assert len(IL) == 81
    for i, il in enumerate(IL, 1):
        kod = f"{i:02d}"
        for kalip in (f"{il} ilinin plaka kodu kaç", f"{il} plakası kaç", f"{il} plakası nedir", f"{il} plaka kodu",
                      f"{il}'in plakası kaç" if False else f"{il} ili kaç plakalı"):
            cikti.append((v4.gurultu(kalip), f"{il} ilinin plaka kodu {kod}."))
        for kalip in (f"{kod} plakası hangi ile ait", f"{kod} hangi ilin plakası", f"{kod} plakalı araç hangi ilden",
                      f"{kod} nerenin plakası", f"{kod} plaka kodu hangi ile ait", f"Plaka kodu {kod} olan il neresi",
                      f"{i} plakası hangi ile ait", f"{i} hangi ilin plakası"):
            cikti.append((v4.gurultu(kalip), f"{kod} plakası {il} iline aittir."))
    return cikti


# ------------------------------------------------------------------ İngilizce
SOZLUK = [("elma", "apple"), ("kitap", "book"), ("araba", "car"), ("ev", "house"), ("su", "water"), ("ekmek", "bread"),
          ("kedi", "cat"), ("köpek", "dog"), ("okul", "school"), ("bilgisayar", "computer"), ("merhaba", "hello"),
          ("teşekkürler", "thank you"), ("güle güle", "goodbye"), ("günaydın", "good morning"), ("arkadaş", "friend"),
          ("kırmızı", "red"), ("mavi", "blue"), ("sarı", "yellow"), ("yeşil", "green"), ("siyah", "black"), ("beyaz", "white"),
          ("bir", "one"), ("iki", "two"), ("üç", "three"), ("dört", "four"), ("beş", "five"), ("güneş", "sun"), ("ay", "moon"),
          ("yıldız", "star"), ("deniz", "sea"), ("ağaç", "tree"), ("çiçek", "flower"), ("kuş", "bird"), ("balık", "fish"),
          ("süt", "milk"), ("çay", "tea"), ("kahve", "coffee"), ("masa", "table"), ("sandalye", "chair"), ("kapı", "door"),
          ("pencere", "window"), ("telefon", "phone"), ("anne", "mother"), ("baba", "father"), ("kardeş", "sibling"),
          ("öğretmen", "teacher"), ("öğrenci", "student"), ("yol", "road"), ("şehir", "city"), ("hava", "weather"),
          ("yağmur", "rain"), ("kar", "snow"), ("ateş", "fire"), ("büyük", "big"), ("küçük", "small"), ("hızlı", "fast"),
          ("yavaş", "slow"), ("güzel", "beautiful"), ("oyun", "game"), ("müzik", "music"), ("film", "movie"), ("para", "money")]


def sozluk_uret():
    cikti = []
    for tr, en in SOZLUK:
        for kalip in (f"{tr} İngilizce ne demek", f"{tr} İngilizcesi nedir", f"İngilizcede {tr} nasıl denir",
                      f"{tr} İngilizce nasıl söylenir", f"{tr} kelimesi İngilizcede ne olur", f"{tr} İngilizce nedir"):
            cikti.append((v4.gurultu(kalip), f"{tr} İngilizcede {en} demektir."))
        for kalip in (f"{en} Türkçe ne demek", f"{en} Türkçesi nedir", f"{en} ne demek", f"{en} kelimesi Türkçede ne olur"):
            cikti.append((v4.gurultu(kalip), f"{en} Türkçede {tr} demektir."))
    return cikti


# ------------------------------------------------------------------ ek bilgi
BILGI5 = [
    (["Türkiye'nin en yüksek dağı hangisi", "En yüksek dağımız hangisi"], ["Türkiye'nin en yüksek dağı Ağrı Dağı'dır."]),
    (["Türkiye'nin en büyük gölü hangisi", "En büyük gölümüz hangisi"], ["Türkiye'nin en büyük gölü Van Gölü'dür."]),
    (["Türkiye'nin en uzun nehri hangisi", "En uzun nehrimiz hangisi"], ["Türkiye'nin en uzun nehri Kızılırmak'tır."]),
    (["Türkiye'de kaç il var", "Kaç ilimiz var", "İl sayısı kaç"], ["Türkiye'de 81 il var."]),
    (["Türkiye'nin para birimi nedir", "Türkiye'de hangi para kullanılır"], ["Türkiye'nin para birimi Türk lirasıdır."]),
    (["Türkiye'nin telefon kodu nedir", "Türkiye'nin telefon kodu kaç"], ["Türkiye'nin telefon kodu +90'dır."]),
    (["Türkiye'de hangi dil konuşulur", "Türkiye'nin resmi dili nedir"], ["Türkiye'nin resmi dili Türkçedir."]),
    (["Türkiye'nin komşuları kimler", "Türkiye'nin komşu ülkeleri hangileri"],
     ["Türkiye'nin komşuları Yunanistan, Bulgaristan, Gürcistan, Ermenistan, Azerbaycan, İran, Irak ve Suriye'dir."]),
    (["Türkiye'yi çevreleyen denizler hangileri", "Türkiye'nin denizleri hangileri"],
     ["Türkiye'yi Karadeniz, Marmara Denizi, Ege Denizi ve Akdeniz çevreler."]),
    (["Türkiye'nin boğazları hangileri", "Boğazlar hangileri"], ["Türkiye'nin boğazları İstanbul Boğazı ve Çanakkale Boğazı'dır."]),
    (["İstanbul hangi kıtalarda", "İstanbul kaç kıtada"], ["İstanbul hem Avrupa'da hem Asya'da yer alır."]),
    (["Mevlana nerede yatıyor", "Mevlana'nın türbesi nerede"], ["Mevlana'nın türbesi Konya'dadır."]),
    (["İstanbul ne zaman fethedildi", "İstanbul'un fethi ne zaman"], ["İstanbul, 1453'te Fatih Sultan Mehmet tarafından fethedildi."]),
    (["Malazgirt Savaşı ne zaman oldu", "Malazgirt ne zaman"], ["Malazgirt Savaşı 1071'de yapıldı."]),
    (["Çanakkale Zaferi ne zaman", "Çanakkale Zaferi hangi gün"], ["Çanakkale Zaferi 18 Mart 1915'tir."]),
    (["Zafer Bayramı ne zaman", "30 Ağustos nedir"], ["Zafer Bayramı her yıl 30 Ağustos'ta kutlanır."]),
    (["19 Mayıs nedir", "19 Mayıs hangi bayram"], ["19 Mayıs, Atatürk'ü Anma, Gençlik ve Spor Bayramı'dır."]),
    (["Atatürk ne zaman doğdu", "Atatürk'ün doğum yılı kaç"], ["Atatürk 1881'de Selanik'te doğdu."]),
    (["Atatürk ne zaman öldü", "Atatürk'ün ölüm tarihi ne"], ["Atatürk 10 Kasım 1938'de hayatını kaybetti."]),
    (["En büyük okyanus hangisi", "Dünyanın en büyük okyanusu hangisi"], ["En büyük okyanus Pasifik Okyanusu'dur."]),
    (["Kaç okyanus var", "Dünyada kaç okyanus var"], ["Dünyada 5 okyanus var."]),
    (["Dünyanın en yüksek dağı hangisi", "En yüksek dağ hangisi"], ["Dünyanın en yüksek dağı Everest'tir."]),
    (["Dünyanın en büyük ülkesi hangisi", "En büyük ülke hangisi"], ["Dünyanın en büyük ülkesi Rusya'dır."]),
    (["Dünyanın en büyük çölü hangisi", "En büyük çöl hangisi"], ["Dünyanın en büyük sıcak çölü Sahra'dır."]),
    (["Su formülü nedir", "Suyun formülü ne"], ["Suyun formülü H2O'dur."]),
    (["Hangi gazı soluruz", "Nefes alırken hangi gazı kullanırız"], ["Nefes alırken oksijen kullanırız."]),
    (["İnsanın kaç kemiği var", "Yetişkin insanda kaç kemik var"], ["Yetişkin bir insanda 206 kemik var."]),
    (["Kalbin kaç odacığı var", "Kalp kaç odacıklıdır"], ["Kalbin 4 odacığı var."]),
    (["Yetişkin insanın kaç dişi var", "Kaç dişimiz var"], ["Yetişkin bir insanın 32 dişi var."]),
    (["Bir yılda kaç hafta var", "Yıl kaç haftadır"], ["Bir yılda 52 hafta var."]),
    (["Bir asır kaç yıl", "Asır kaç yıldır", "Yüzyıl kaç yıl"], ["Bir asır 100 yıldır."]),
    (["Bir düzine kaç tane", "Düzine kaç demek"], ["Bir düzine 12 tanedir."]),
    (["Güneş nedir", "Güneş bir yıldız mı"], ["Güneş, Dünya'ya en yakın yıldızdır."]),
    (["Bir bayt kaç bit", "Bayt kaç bittir"], ["Bir bayt 8 bittir."]),
    (["Bir kilobayt kaç bayt", "KB kaç bayt"], ["Bir kilobayt 1024 bayttır."]),
    (["İnternet nedir", "İnternet ne demek"], ["İnternet, dünyadaki bilgisayarları birbirine bağlayan büyük bir ağdır."]),
    (["Wi-Fi nedir", "Wifi ne demek"], ["Wi-Fi, cihazları kablosuz olarak internete bağlayan teknolojidir."]),
    (["İşletim sistemi nedir", "İşletim sistemi ne işe yarar"], ["İşletim sistemi, bilgisayarın donanımını ve programlarını yöneten ana yazılımdır."]),
    (["Windows nedir", "Windows ne demek"], ["Windows, Microsoft'un yaptığı işletim sistemidir."]),
    (["Android nedir", "Android ne demek"], ["Android, telefonlarda çalışan, Linux tabanlı bir işletim sistemidir."]),
    (["Terminal nedir", "Terminal ne işe yarar"], ["Terminal, bilgisayara yazarak komut verdiğimiz ekrandır."]),
    (["Git nedir", "Git ne işe yarar"], ["Git, kodun geçmişini tutan ve ekip çalışmasını kolaylaştıran bir sürüm kontrol sistemidir."]),
    (["GitHub nedir", "GitHub ne işe yarar"], ["GitHub, kodları internette saklayıp paylaştığımız bir sitedir."]),
    (["Algoritma nedir", "Algoritma ne demek"], ["Algoritma, bir işi çözmek için izlenen adım adım yoldur."]),
    (["Bug nedir", "Programlamada bug ne demek", "Hata ayıklama nedir"],
     ["Bug, programdaki hatadır. Hata ayıklama (debug), bu hataları bulup düzeltmektir."]),
    (["Açık kaynak nedir", "Açık kaynak ne demek"], ["Açık kaynak, kodunun herkesin görebileceği ve geliştirebileceği yazılım demektir."]),
    (["Liste nedir", "Python'da liste nedir"], ["Liste, birden fazla değeri sırayla tutan veri yapısıdır."]),
    (["Sözlük nedir", "Python'da sözlük nedir"], ["Sözlük, anahtar ve değer çiftlerini tutan veri yapısıdır."]),
    (["if ne işe yarar", "if nedir", "Koşul nedir"], ["if, bir şart doğruysa kodun çalışmasını sağlayan koşul yapısıdır."]),
    (["Yapay zeka model nasıl öğrenir", "Model nasıl öğrenir"], ["Model, çok sayıda örneğe bakıp hatalarını küçülterek adım adım öğrenir."]),
    (["Eğitim adımı nedir", "Adım ne demek"], ["Eğitim adımı, modelin bir grup örneğe bakıp kendini biraz düzelttiği tek bir turdur."]),
    (["Kayıp nedir", "Kayıp sayısı ne demek"], ["Kayıp, modelin ne kadar yanıldığını gösteren sayıdır. Küçüldükçe model öğreniyor demektir."]),
    (["py dosyası nedir", ".py ne demek"], [".py uzantılı dosya bir Python programıdır."]),
    ([".html ne demek", "html dosyası nedir"], [".html uzantılı dosya bir web sayfasıdır."]),
    ([".js ne demek", "js dosyası nedir"], [".js uzantılı dosya bir JavaScript dosyasıdır."]),
    ([".css ne demek", "css dosyası nedir"], [".css uzantılı dosya bir stil dosyasıdır."]),
    ([".mp4 ne demek", "mp4 dosyası nedir"], [".mp4 uzantılı dosya bir video dosyasıdır."]),
    ([".jpg ne demek", "jpg dosyası nedir"], [".jpg uzantılı dosya bir resim dosyasıdır."]),
]

# ------------------------------------------------------------------ daha çok kod
EK_PY = [
    ("bir sayının mutlak değerini bulan fonksiyon", "def mutlak(x):\n    return abs(x)"),
    ("iki sayıdan büyük olanı bulan fonksiyon", "def buyuk(a, b):\n    return a if a > b else b"),
    ("bir sayının tek mi çift mi olduğunu yazdıran kod", 'sayi = 7\nif sayi % 2 == 0:\n    print("Çift")\nelse:\n    print("Tek")'),
    ("1'den 100'e kadar sayıların toplamını bulan kod", "toplam = 0\nfor i in range(1, 101):\n    toplam += i\nprint(toplam)"),
    ("listeyi ters çeviren fonksiyon", "def ters_liste(liste):\n    return liste[::-1]"),
    ("bir listeden tekrar edenleri silen fonksiyon", "def tekrarsiz(liste):\n    return list(set(liste))"),
    ("bir cümledeki kelimeleri sayan fonksiyon", "def kelime_say(cumle):\n    return len(cumle.split())"),
    ("bir metni büyük harfe çeviren kod", 'print("merhaba".upper())'),
    ("bir metni küçük harfe çeviren kod", 'print("MERHABA".lower())'),
    ("iki listeyi birleştiren fonksiyon", "def birlestir(a, b):\n    return a + b"),
    ("sözlüğe eleman ekleyen kod", 'kisi = {"ad": "Ali"}\nkisi["yas"] = 12\nprint(kisi)'),
    ("bir sayının üssünü alan fonksiyon", "def us_al(taban, us):\n    return taban ** us"),
    ("dairenin alanını hesaplayan fonksiyon", "import math\n\ndef daire_alani(r):\n    return math.pi * r * r"),
    ("Celsius'u Fahrenheit'a çeviren fonksiyon", "def c_to_f(c):\n    return c * 9 / 5 + 32"),
    ("listedeki çift sayıları bulan kod", "sayilar = [1, 2, 3, 4, 5, 6]\ncift = [x for x in sayilar if x % 2 == 0]\nprint(cift)"),
    ("hata yakalayan try except kodu", 'try:\n    sayi = int(input("Sayı: "))\n    print(10 / sayi)\nexcept ZeroDivisionError:\n    print("Sıfıra bölemezsin")\nexcept ValueError:\n    print("Geçerli bir sayı gir")'),
    ("dosyaya yazan kod", 'with open("not.txt", "w", encoding="utf-8") as f:\n    f.write("Merhaba")'),
    ("bir listeyi döngüyle yazdıran kod", 'meyveler = ["elma", "armut", "muz"]\nfor m in meyveler:\n    print(m)'),
    ("bir lambda fonksiyonu", "kare = lambda x: x * x\nprint(kare(4))"),
    ("listeyi karıştıran kod", "import random\nliste = [1, 2, 3, 4]\nrandom.shuffle(liste)\nprint(liste)"),
    ("bir sayının basamak sayısını bulan fonksiyon", "def basamak(n):\n    return len(str(abs(n)))"),
    ("bir metindeki sesli harfleri sayan fonksiyon", 'def sesli_say(metin):\n    return sum(1 for h in metin.lower() if h in "aeıioöuü")'),
    ("listedeki sayıların karesini alan kod", "sayilar = [1, 2, 3]\nkareler = [x * x for x in sayilar]\nprint(kareler)"),
    ("ilk 10 fibonacci sayısını yazdıran kod", "a, b = 0, 1\nfor _ in range(10):\n    print(a)\n    a, b = b, a + b"),
    ("yazı tura atan kod", 'import random\nprint(random.choice(["Yazı", "Tura"]))'),
    ("zar atan kod", "import random\nprint(random.randint(1, 6))"),
]
EK_HTML = [
    ("bir alt başlık", "<h2>Alt başlık</h2>"),
    ("bir kutu", '<div class="kutu">İçerik</div>'),
    ("bir metin kutusu", '<input type="text">'),
    ("bir açılır liste", "<select>\n  <option>Elma</option>\n  <option>Armut</option>\n</select>"),
    ("bir ses dosyası", '<audio src="ses.mp3" controls></audio>'),
    ("yatay çizgi", "<hr>"),
    ("eğik yazı", "<i>Eğik yazı</i>"),
    ("alt çizgili yazı", "<u>Alt çizgili yazı</u>"),
    ("sayfa başlığı", "<title>Sayfam</title>"),
    ("bir radyo düğmesi", '<input type="radio" name="secim"> Seçenek'),
    ("büyük bir metin alanı", '<textarea rows="4" cols="30"></textarea>'),
]
EK_CSS = [
    ("gri sayfa arka planı", "body {\n  background-color: gray;\n}"),
    ("yazı tipi değiştirme", "p {\n  font-family: Arial, sans-serif;\n}"),
    ("dış boşluk", ".kutu {\n  margin: 20px;\n}"),
    ("iç boşluk", ".kutu {\n  padding: 10px;\n}"),
    ("genişlik ve yükseklik", ".kutu {\n  width: 200px;\n  height: 100px;\n}"),
    ("yuvarlak resim", "img {\n  border-radius: 50%;\n}"),
    ("yumuşak geçiş efekti", "button {\n  transition: 0.3s;\n}"),
    ("bir öğeyi gizleme", ".gizli {\n  display: none;\n}"),
    ("sabit üst menü", ".menu {\n  position: fixed;\n  top: 0;\n}"),
    ("satır aralığı", "p {\n  line-height: 1.5;\n}"),
    ("altı çizgisiz bağlantı", "a {\n  text-decoration: none;\n}"),
]
EK_JS = [
    ("diziye eleman ekleme", 'meyveler.push("kiraz");'),
    ("dizinin uzunluğunu bulma", "console.log(meyveler.length);"),
    ("metni büyük harfe çevirme", 'console.log("merhaba".toUpperCase());'),
    ("2 saniye sonra çalışan kod", 'setTimeout(() => {\n  console.log("2 saniye geçti");\n}, 2000);'),
    ("bir nesne tanımlama", 'const kisi = {\n  ad: "Ali",\n  yas: 12\n};\nconsole.log(kisi.ad);'),
    ("dizideki elemanları döngüyle yazdırma", "for (const m of meyveler) {\n  console.log(m);\n}"),
    ("ok fonksiyonu", "const kare = (x) => x * x;"),
    ("metni sayıya çevirme", 'const sayi = Number("42");'),
    ("tarihi yazdırma", "console.log(new Date());"),
    ("sayacı artırma", "let sayac = 0;\nsayac++;\nconsole.log(sayac);"),
]


# ------------------------------------------------------------------ geniş matematik tabloları
def matematik_genis(test_orani=0.02):
    egitim, test = [], []
    islemler = []
    for a in range(31):
        for b in range(31):
            islemler.append(("+", a, b, a + b))
            if a >= b:
                islemler.append(("-", a, b, a - b))
    for a in range(13):
        for b in range(13):
            islemler.append(("*", a, b, a * b))
    for b in range(1, 13):
        for c in range(13):
            islemler.append(("/", b * c, b, c))
    random.shuffle(islemler)
    ad_ = {"+": "artı", "-": "eksi", "*": "çarpı", "/": "bölü"}
    sem_ = {"+": "+", "-": "-", "*": "x", "/": "/"}
    for op, a, b, c in islemler:
        kelime = random.random() < 0.25 and a <= 20 and b <= 20
        x, y = (v4.SAYI[a], v4.SAYI[b]) if kelime else (str(a), str(b))
        if kelime:
            soru = random.choice([f"{x} {ad_[op]} {y} kaç eder", f"{x} {ad_[op]} {y} kaçtır", f"{x} {ad_[op]} {y} nedir"])
        else:
            soru = random.choice([f"{a} {sem_[op]} {b} kaç eder", f"{a} {ad_[op]} {b} kaç eder", f"{a} {sem_[op]} {b} kaçtır",
                                  f"{a} {sem_[op]} {b} işleminin sonucu nedir", f"{a} {sem_[op]} {b} = ?"])
        cevap = random.choice([f"{a} {sem_[op]} {b} = {c}", f"{a} {sem_[op]} {b} = {c}", f"Cevap {c}. Çünkü {a} {sem_[op]} {b} = {c}."])
        (test if random.random() < test_orani else egitim).append((soru, cevap))
    return egitim, test


# ------------------------------------------------------------------ çok turlu sohbet
ISIM_EGITIM = ["Muhammed", "Ali", "Ayşe", "Fatma", "Mehmet", "Zeynep", "Emre", "Elif", "Can", "Deniz", "Cem", "Selin", "Burak", "Merve",
               "Kerem", "Yusuf", "Ömer", "Hasan", "Hüseyin", "Esra", "Büşra", "Eren", "Arda", "Ece", "Defne", "Ahmet", "Mustafa",
               "İsa", "Taha", "Hamza", "Ebru", "Gizem", "Onur", "Tuna", "Sude", "Yiğit", "Rabia", "Melih", "Aylin", "Barış",
               "Abdullah", "Adem", "Adnan", "Aslı", "Aysel", "Bahar", "Batuhan", "Berkay", "Beyza", "Bilal", "Buse", "Canan",
               "Cansu", "Cihan", "Çağan", "Çınar", "Dilara", "Doğan", "Duygu", "Ege", "Ekin", "Emir", "Enes", "Erdem", "Eylül",
               "Ezgi", "Furkan", "Gamze", "Gökhan", "Hakan", "Halil", "Hande", "Hilal", "İbrahim", "İlayda", "İrem", "Kadir",
               "Kübra", "Leyla", "Mert", "Mina", "Murat", "Nazlı", "Nisa", "Oğuz", "Orhan", "Özge", "Pelin", "Ramazan", "Recep",
               "Rüya", "Samet", "Seda", "Serkan", "Sevgi", "Sinan", "Süleyman", "Şeyma", "Talha", "Tolga", "Umut", "Utku",
               "Volkan", "Yasemin", "Yasin", "Yunus", "Zafer", "Zehra", "Özlem", "Pınar", "Ceren", "Damla", "Irmak", "Kemal",
               "Levent", "Nur", "Ozan", "Selim", "Tarık", "Uğur", "Veli"]
ISIM_TEST = ["Kaan", "Nehir", "Berk", "Duru", "Alp", "Yağmur"]
TANISMA = ["Benim adım {a}", "Adım {a}", "Ben {a}", "İsmim {a}", "Merhaba, ben {a}", "Selam, benim adım {a}", "Ben {a}, tanıştığımıza memnun oldum"]
TANISMA_CEVAP = ["Memnun oldum {a}! Ben Troy.", "Tanıştığımıza sevindim {a}! Ben Troy.", "Merhaba {a}! Ben Troy, nasıl yardımcı olabilirim?"]
ISIM_SOR = ["Adım ne", "Benim adım ne", "Benim adım neydi", "Ben kimim", "Adımı hatırlıyor musun", "Adımı söyle", "Sana adımı söylemiştim, neydi"]
ISIM_SOR_CEVAP = ["Adın {a}.", "Senin adın {a}.", "Tabii hatırlıyorum, adın {a}!"]
TEKRAR = ["Tekrar söyler misin", "Bir daha söyle", "Anlamadım, tekrar eder misin", "Tekrar eder misin", "Bir kez daha söyler misin"]
TEKRAR_CEVAP = ["Tabii: {c}", "Tekrar söyleyeyim: {c}", "Elbette: {c}"]
PEKI = ["Peki {u}'{e} başkenti", "Peki {u}'{e} başkenti neresi", "Ya {u}'{e} başkenti", "Peki ya {u}'{e} başkenti", "{u}'{e} da söyle"]


def belge_cok(turlar):
    return "### sohbet\n" + "".join(f"Soru: {s}\nCevap: {c}\n" for s, c in turlar) + "<son>\n"


def cok_turlu(tekli):
    docs = []
    # 1) isim hatırlama
    for _ in range(450):
        a = random.choice(ISIM_EGITIM)
        t = [(random.choice(TANISMA).format(a=a), random.choice(TANISMA_CEVAP).format(a=a))]
        if random.random() < 0.4:  # araya başka bir soru
            s, c = random.choice(tekli)
            t.append((s, c))
        t.append((random.choice(ISIM_SOR), random.choice(ISIM_SOR_CEVAP).format(a=a)))
        docs.append(t)
    # 2) devam soruları (başkentler)
    for _ in range(400):
        (u1, e1, b1), (u2, e2, b2) = random.sample(v4.BASKENT, 2)
        t = [(random.choice([f"{u1}'{e1} başkenti neresi", f"{u1}'{e1} başkenti nedir"]), f"{b1}, {u1}'{e1} başkentidir."),
             (random.choice(PEKI).format(u=u2, e=e2), f"{b2}, {u2}'{e2} başkentidir.")]
        if random.random() < 0.3:
            (u3, e3, b3) = random.choice(v4.BASKENT)
            t.append((random.choice(PEKI).format(u=u3, e=e3), f"{b3}, {u3}'{e3} başkentidir."))
        docs.append(t)
    # 3) tekrar söyle
    for _ in range(350):
        s, c = random.choice(tekli)
        docs.append([(s, c), (random.choice(TEKRAR), random.choice(TEKRAR_CEVAP).format(c=c))])
    # 4) rastgele geçmişli sorular: model son soruyu geçmişten bağımsız cevaplamayı öğrenir
    for _ in range(1100):
        docs.append(random.sample(tekli, random.choice([2, 2, 3])))
    # 5) nasılsın zinciri
    for _ in range(120):
        docs.append([("Nasılsın", random.choice(["İyiyim, teşekkür ederim! Sen nasılsın?", "Çok iyiyim! Sen nasılsın?"])),
                     (random.choice(["İyiyim", "Ben de iyiyim", "Çok iyiyim"]), random.choice(["Süper, buna sevindim!", "Harika! Ne yapmak istersin?"]))])
    # 6) tanışmadan sonra "sen kimsin / adın ne" gibi Troy'a dair sorular: isim karışmasın
    kimlik = []
    for sorular, cevaplar in v4.SOSYAL:
        if any(x in sorular for x in ("Kimsin", "Seni kim yaptı", "Ne yapabilirsin", "Adın ne", "Kaç yaşındasın", "Sen robot musun")):
            kimlik += [(q, random.choice(cevaplar)) for q in sorular]
    for _ in range(450):
        a = random.choice(ISIM_EGITIM)
        t = [(random.choice(TANISMA).format(a=a), random.choice(TANISMA_CEVAP).format(a=a))]
        t.append(random.choice(kimlik))
        if random.random() < 0.5:
            t.append((random.choice(ISIM_SOR), random.choice(ISIM_SOR_CEVAP).format(a=a)))
        docs.append(t)
    return [belge_cok(t) for t in docs]


def uret():
    v4.matematik = matematik_genis
    v4.PY += EK_PY
    v4.HTML += EK_HTML
    v4.CSS += EK_CSS
    v4.JS += EK_JS
    egitim, test = v4.uret()
    # Seviye 5 bilgi tabloları v4 yapısıyla
    for sorular, cevaplar in BILGI5:
        for s in sorular:
            for _ in range(4):
                egitim.append((v4.gurultu(s), random.choice(cevaplar)))
    egitim += plaka_uret() + sayilar_uret() + sozluk_uret()
    random.shuffle(egitim)
    docs = [v4.belge(s, c) for s, c in egitim]
    tekli_havuz = [(s, c) for s, c in egitim if "\n" not in c and len(c) < 140]
    docs += cok_turlu(tekli_havuz)
    random.shuffle(docs)
    return docs, test, len(egitim)


if __name__ == "__main__":
    docs, test, n_tekli = uret()
    open(os.path.join(AYNI, "sohbet_veri.txt"), "w", encoding="utf-8").write("".join(docs))
    open(os.path.join(AYNI, "sohbet_test5.txt"), "w", encoding="utf-8").write(
        "\n".join(f"{s}\t{c}".replace("\n", "\\n") for s, c in test))
    print(f"tekli: {n_tekli}  toplam belge: {len(docs)}  test: {len(test)}")
