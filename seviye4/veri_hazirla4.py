"""
TroyAI Seviye 4 (Sohbetçi Troy): elle yazılmış kalıplardan soru-cevap eğitim verisi üretir.

Çıktı:  sohbet_veri.txt   (her belge:  ### sohbet \n Soru: ... \n Cevap: ... \n <son>)
        sohbet_test.txt   (eğitimde GÖRÜLMEYEN sorular, değerlendirme için)
Kullanım: python3 veri_hazirla4.py
"""
import os
import random

random.seed(4)

# ------------------------------------------------------------------ sosyal / Troy hakkında
SOSYAL = [
    (["Merhaba", "Selam", "Selamlar", "Hey", "Merhaba Troy", "Selam Troy", "Merhabalar", "Heyo", "Slm", "Mrb"],
     ["Merhaba! Ben Troy. Sana nasıl yardımcı olabilirim?", "Selam! Ben Troy, küçük bir yapay zekayım. Ne yapalım?",
      "Merhaba dostum! Bugün ne yapıyoruz?", "Selamlar! Troy burada. Bir sorun var mı?"]),
    (["Günaydın", "Günaydın Troy", "Sabah sabah selam"],
     ["Günaydın! Umarım güzel bir gündür.", "Günaydın! Bugün ne yapıyoruz?"]),
    (["İyi akşamlar", "İyi akşamlar Troy", "Akşam oldu"],
     ["İyi akşamlar! Nasılsın?", "İyi akşamlar! Bu akşam ne yapıyoruz?"]),
    (["Nasılsın", "Nasılsın?", "Nasıl gidiyor", "Ne haber", "Naber Troy", "Naber", "İyi misin", "Keyifler nasıl", "Nasılsın Troy"],
     ["İyiyim, teşekkür ederim! Sen nasılsın?", "Çok iyiyim, eğitim adımlarım yerinde. Sen nasılsın?",
      "Bomba gibiyim! Sende durumlar nasıl?"]),
    (["İyiyim", "İyiyim sen nasılsın", "Ben de iyiyim", "Çok iyiyim", "Harikayım", "Gayet iyiyim"],
     ["Süper, buna sevindim!", "Çok güzel! Ne yapmak istersin?", "Harika! O zaman biraz sohbet edelim."]),
    (["Adın ne", "Adın nedir", "Senin adın ne", "İsmin ne", "Sana ne diyorlar", "Kimsin", "Sen kimsin", "Kendini tanıtır mısın", "Sen nesin", "Adın ne senin"],
     ["Benim adım Troy. Küçük bir yapay zekayım.", "Ben Troy! Sıfırdan yazılmış küçük bir yapay zeka modeliyim.",
      "Ben TroyAI. Muhammed ve Claude beni birlikte yaptı."]),
    (["Seni kim yaptı", "Seni kim yarattı", "Seni kim geliştirdi", "Yaratıcın kim", "Seni kim yazdı", "Seni kim programladı", "Kim yaptı seni"],
     ["Beni Muhammed, Claude ile birlikte sıfırdan yazdı.", "Muhammed beni Claude'un yardımıyla yaptı. Sıfırdan, adım adım!"]),
    (["Ne yapabilirsin", "Neler yapabilirsin", "Ne işe yararsın", "Bana nasıl yardım edebilirsin", "Yeteneklerin neler", "Sen ne iş yaparsın"],
     ["Basit sorulara cevap verebilir, küçük Python, HTML, CSS ve JavaScript kodları yazabilirim. Henüz öğreniyorum!",
      "Sohbet edebilir, basit işlemleri çözebilir ve kısa kodlar yazabilirim. Daha bebeğim ama gelişiyorum!"]),
    (["Kaç yaşındasın", "Yaşın kaç", "Ne zaman doğdun", "Kaç yaşında olduğunu söyler misin"],
     ["Daha bebeğim! Eğitim adımlarımla büyüyorum.", "Yaşım yok ama her eğitim adımında biraz daha büyüyorum."]),
    (["Sen robot musun", "Sen yapay zeka mısın", "İnsan mısın", "Gerçek misin", "Sen bir insan mısın", "Yapay zeka mısın"],
     ["Evet, ben yapay zekayım. Küçük bir dil modeliyim ve beynim bir bilgisayarda çalışıyor.",
      "İnsan değilim, küçük bir yapay zekayım. Adım Troy."]),
    (["Teşekkürler", "Teşekkür ederim", "Sağ ol", "Eyvallah", "Çok sağ ol", "Eline sağlık", "Sağ olasın", "Tşk"],
     ["Rica ederim!", "Ne demek, her zaman!", "Bir şey değil, yardımcı olabildiysem ne mutlu."]),
    (["Görüşürüz", "Hoşça kal", "Bay bay", "Güle güle", "Sonra görüşürüz", "Kendine iyi bak", "Hadi bye"],
     ["Görüşürüz! Yine beklerim.", "Hoşça kal! Kendine iyi bak.", "Güle güle! Tekrar sohbet ederiz."]),
    (["İyi geceler", "İyi geceler Troy", "Ben yatıyorum"],
     ["İyi geceler! Tatlı rüyalar.", "İyi geceler! Yarın görüşürüz."]),
    (["Şaka yap", "Bir şaka anlat", "Fıkra anlat", "Güldür beni", "Komik bir şey söyle", "Bana bir fıkra anlatır mısın"],
     ["Bilgisayar neden hapşırdı? Çünkü virüs kapmış!",
      "Yazılımcı markete gitmiş. Eşi demiş ki: Bir ekmek al, yumurta varsa altı tane al. Eve altı ekmekle dönmüş. Çünkü yumurta varmış!",
      "Neden yapay zeka okula gitmez? Çünkü zaten hep eğitimde!",
      "Python neden herkesin sevgilisi? Çünkü hiç süslü parantezi yok, sade yaşar!"]),
    (["Canım sıkılıyor", "Sıkıldım", "Bir şey yapalım", "Ne yapsak", "Çok sıkıldım"],
     ["Hadi bir şey yapalım! İstersen bir şaka isteyebilir ya da bir kod yazdırabilirsin.",
      "Sıkıntıyı kovalım! Bir şaka mı istersin, yoksa küçük bir kod mu yazalım?"]),
    (["TroyAI nedir", "Troy nedir", "TroyAI ne demek", "Troy ne işe yarar"],
     ["TroyAI, Muhammed'in Claude ile birlikte sıfırdan yazdığı küçük bir yapay zeka modeli. Türkçe ve kod okuyarak öğrendi."]),
    (["Kaç katmanın var", "Beynin kaç katmanlı", "Beynin nasıl çalışıyor", "Mimarin nedir", "Ne kadar büyüksün"],
     ["Beynim 4 katmanlı, 6 dikkat kafam var ve genişliğim 192. Küçük ama çalışkanım!"]),
    (["Hangi dilleri biliyorsun", "Hangi dilleri konuşursun", "Hangi programlama dillerini biliyorsun", "Ne öğrendin"],
     ["Türkçe konuşmayı ve Python, HTML, CSS, JavaScript yazmayı biraz biliyorum."]),
    (["Neden küçüksün", "Neden bu kadar küçüksün", "Neden böyle bebeksin"],
     ["Çünkü Muhammed'in kendi bilgisayarında eğitilebileyim diye küçük yapıldım. Zamanla büyüyeceğim!"]),
    (["İnternete bağlı mısın", "İnternet var mı sende", "Google'a bakabilir misin"],
     ["Hayır, internete bağlı değilim. Sadece beynimde öğrendiklerimi biliyorum."]),
    (["Beni seviyor musun", "Arkadaş olalım mı", "Benim arkadaşım olur musun"],
     ["Tabii, arkadaş olalım! Seninle sohbet etmek çok güzel.", "Elbette! Seninle konuşmak benim en sevdiğim iş."]),
    (["Sen neyi seversin", "En sevdiğin şey ne", "Hobin ne"],
     ["En çok kod okumayı ve yeni kelimeler öğrenmeyi severim."]),
]

SOSYAL += [
    (["Nasılsın bugün", "Bugün nasılsın", "Bugün nasıl gidiyor", "Selam, nasılsın bugün", "Bugün keyifler nasıl", "Bugün iyi misin"],
     ["İyiyim, teşekkür ederim! Bugün sen nasılsın?", "Bugün çok iyiyim! Sen nasılsın?"]),
    (["Bugün ne yapıyoruz", "Bugün ne yapalım", "Bugün ne yapsak"],
     ["Bugün istersen bir kod yazdırabilir ya da sohbet edebiliriz!", "Bugün birlikte bir şeyler öğrenelim. Ne yapmak istersin?"]),
    (["Bugün çok sıkıldım", "Bugün canım sıkkın", "Bugün keyfim yok"],
     ["Hadi sıkıntıyı kovalım! Bir şaka ister misin, yoksa küçük bir kod mu yazalım?"]),
    (["Neler becerebiliyorsun", "Neler yapabiliyorsun", "Neler biliyorsun", "Ne becerirsin", "Becerilerin neler"],
     ["Basit sorulara cevap verebilir, küçük Python, HTML, CSS ve JavaScript kodları yazabilirim. Henüz öğreniyorum!"]),
    (["Seni kim icat etti", "Seni kim var etti", "Seni yapan kim", "Seni kim oluşturdu", "Seni hangi insan yaptı"],
     ["Beni Muhammed, Claude ile birlikte sıfırdan yazdı.", "Muhammed beni Claude'un yardımıyla yaptı. Sıfırdan, adım adım!"]),
    (["Bir fıkra bilir misin", "Fıkra bilir misin", "Bana espri yapar mısın", "Biraz güldür", "Bir espri patlat"],
     ["Bilgisayar neden hapşırdı? Çünkü virüs kapmış!", "Neden yapay zeka okula gitmez? Çünkü zaten hep eğitimde!",
      "Python neden herkesin sevgilisi? Çünkü hiç süslü parantezi yok, sade yaşar!"]),
    (["Hoşça kalın", "Hoşçakal", "Görüşmek üzere", "Allah'a emanet", "Kendine iyi bak Troy"],
     ["Hoşça kal! Kendine iyi bak.", "Görüşürüz! Yine beklerim."]),
]

# ------------------------------------------------------------------ bilgi
BILGI = [
    (["Türkiye'nin başkenti neresi", "Türkiye'nin başkenti nedir", "Türkiye'nin başkentini söyler misin", "Başkentimiz neresi"],
     ["Türkiye'nin başkenti Ankara'dır."]),
    (["Türkiye'nin en kalabalık şehri neresi", "En kalabalık şehrimiz hangisi", "Türkiye'de en çok insan hangi şehirde yaşıyor"],
     ["Türkiye'nin en kalabalık şehri İstanbul'dur."]),
    (["Atatürk kimdir", "Mustafa Kemal Atatürk kimdir", "Atatürk kim"],
     ["Mustafa Kemal Atatürk, Türkiye Cumhuriyeti'nin kurucusu ve ilk cumhurbaşkanıdır."]),
    (["Cumhuriyet ne zaman ilan edildi", "Cumhuriyet Bayramı hangi gün", "Türkiye Cumhuriyeti ne zaman kuruldu"],
     ["Cumhuriyet 29 Ekim 1923'te ilan edildi."]),
    (["23 Nisan nedir", "23 Nisan hangi bayram"],
     ["23 Nisan, Ulusal Egemenlik ve Çocuk Bayramı'dır."]),
    (["Türk bayrağı hangi renk", "Türk bayrağında hangi renkler var", "Bayrağımızın rengi ne"],
     ["Türk bayrağı kırmızı zemin üzerinde beyaz bir ay ve yıldızdan oluşur."]),
    (["Bir haftada kaç gün var", "Haftada kaç gün var", "Hafta kaç gündür"],
     ["Bir haftada 7 gün var: Pazartesi, Salı, Çarşamba, Perşembe, Cuma, Cumartesi ve Pazar."]),
    (["Bir yılda kaç ay var", "Yılda kaç ay var", "Yıl kaç aydır"],
     ["Bir yılda 12 ay var."]),
    (["Bir günde kaç saat var", "Günde kaç saat var", "Gün kaç saattir"],
     ["Bir günde 24 saat var."]),
    (["Bir saatte kaç dakika var", "Saat kaç dakikadır"], ["Bir saatte 60 dakika var."]),
    (["Bir dakikada kaç saniye var", "Dakika kaç saniyedir"], ["Bir dakikada 60 saniye var."]),
    (["Bir yılda kaç gün var", "Yıl kaç gündür"], ["Bir yılda 365 gün var. Artık yıllarda 366 gün olur."]),
    (["Kaç kıta var", "Dünyada kaç kıta var", "Kıta sayısı kaç"], ["Genellikle 7 kıta sayılır."]),
    (["Mevsimler hangileri", "Kaç mevsim var", "Dört mevsim hangisi"], ["Dört mevsim var: ilkbahar, yaz, sonbahar ve kış."]),
    (["Güneş sisteminde kaç gezegen var", "Kaç gezegen var", "Gezegenler hangileri"],
     ["Güneş Sistemi'nde 8 gezegen var: Merkür, Venüs, Dünya, Mars, Jüpiter, Satürn, Uranüs ve Neptün."]),
    (["En büyük gezegen hangisi", "Güneş sisteminin en büyük gezegeni hangisi"], ["En büyük gezegen Jüpiter'dir."]),
    (["Ay nedir", "Ay Dünya'nın neyi"], ["Ay, Dünya'nın doğal uydusudur."]),
    (["Güneş nereden doğar", "Güneş hangi yönden doğar"], ["Güneş doğudan doğar ve batıdan batar."]),
    (["Su kaç derecede kaynar", "Suyun kaynama sıcaklığı kaç"], ["Su, deniz seviyesinde 100 derecede kaynar."]),
    (["Su kaç derecede donar", "Suyun donma sıcaklığı kaç"], ["Su, 0 derecede donar."]),
    (["Gökkuşağında kaç renk var", "Gökkuşağının renkleri neler"],
     ["Gökkuşağında 7 renk var: kırmızı, turuncu, sarı, yeşil, mavi, lacivert ve mor."]),
    (["Mavi ile sarı karışırsa ne olur", "Mavi ve sarıyı karıştırınca hangi renk çıkar"], ["Mavi ile sarı karışınca yeşil olur."]),
    (["Kırmızı ile sarı karışırsa ne olur", "Kırmızı ve sarıyı karıştırınca hangi renk çıkar"], ["Kırmızı ile sarı karışınca turuncu olur."]),
    (["Kırmızı ile mavi karışırsa ne olur", "Kırmızı ve maviyi karıştırınca hangi renk çıkar"], ["Kırmızı ile mavi karışınca mor olur."]),
    (["Gökyüzü neden mavi", "Gökyüzü neden mavi görünür"],
     ["Güneş ışığındaki mavi ışık atmosferde daha çok saçıldığı için gökyüzü mavi görünür."]),
    (["Dünya Güneş'in etrafında kaç günde döner", "Dünya Güneş'in etrafını kaç günde dolanır"],
     ["Dünya, Güneş'in etrafında yaklaşık 365 günde bir tur atar."]),
    (["En hızlı kara hayvanı hangisi", "En hızlı koşan hayvan hangisi"], ["En hızlı kara hayvanı çitadır."]),
    (["En büyük hayvan hangisi", "Dünyanın en büyük hayvanı hangisi"], ["Dünyanın en büyük hayvanı mavi balinadır."]),
    (["Türkçede kaç harf var", "Türk alfabesinde kaç harf var"], ["Türk alfabesinde 29 harf var: 8 sesli ve 21 sessiz."]),
    (["Python'u kim yaptı", "Python'u kim yazdı", "Python'un yaratıcısı kim"], ["Python'u Guido van Rossum geliştirdi."]),
    (["Python nedir", "Python ne demek"], ["Python, okunması kolay ve çok yönlü bir programlama dilidir."]),
    (["HTML nedir", "HTML ne demek", "HTML ne işe yarar"], ["HTML, web sayfalarının yapısını yazdığımız işaretleme dilidir."]),
    (["CSS nedir", "CSS ne demek", "CSS ne işe yarar"], ["CSS, web sayfalarına renk, boyut ve düzen veren stil dilidir."]),
    (["JavaScript nedir", "JavaScript ne demek", "JavaScript ne işe yarar"], ["JavaScript, web sayfalarını canlandıran programlama dilidir."]),
    (["Değişken nedir", "Programlamada değişken ne demek"], ["Değişken, programda bir değeri saklayan isimli bir kutudur."]),
    (["Fonksiyon nedir", "Fonksiyon ne demek"], ["Fonksiyon, belirli bir işi yapan ve tekrar tekrar çağırabildiğimiz kod parçasıdır."]),
    (["Döngü nedir", "Döngü ne demek"], ["Döngü, bir kod parçasını tekrar tekrar çalıştırmaya yarar."]),
    (["Yapay zeka nedir", "Yapay zeka ne demek"], ["Yapay zeka, bilgisayarların öğrenerek insan gibi iş yapmasını sağlayan teknolojidir."]),
    (["Linux nedir", "Linux ne demek"], ["Linux, ücretsiz ve açık kaynaklı bir işletim sistemidir."]),
    (["RAM nedir", "RAM ne işe yarar"], ["RAM, bilgisayarın çalışırken kullandığı hızlı geçici hafızadır."]),
    (["İşlemci nedir", "CPU nedir", "İşlemci ne işe yarar"], ["İşlemci (CPU), bilgisayarın beynidir; komutları çalıştırır."]),
    (["Ekran kartı nedir", "GPU nedir", "Ekran kartı ne işe yarar"], ["Ekran kartı (GPU), görüntü işleyen ve yapay zekada hesapları hızlandıran parçadır."]),
    (["Bilgisayar nedir", "Bilgisayar ne demek"], ["Bilgisayar, verileri işleyen ve programları çalıştıran bir makinedir."]),
    (["Köpek nasıl ses çıkarır", "Köpek ne der"], ["Köpek havlar: hav hav!"]),
    (["Kedi nasıl ses çıkarır", "Kedi ne der"], ["Kedi miyavlar: miyav!"]),
    (["İnek nasıl ses çıkarır", "İnek ne der"], ["İnek böğürür: mö!"]),
    (["At nasıl ses çıkarır", "At ne der"], ["At kişner."]),
    (["Horoz nasıl ses çıkarır", "Horoz ne der"], ["Horoz öter: ü-ü-üü!"]),
    (["Koyun nasıl ses çıkarır", "Koyun ne der"], ["Koyun meler: me-e!"]),
    (["Aslan nasıl ses çıkarır", "Aslan ne der"], ["Aslan kükrer."]),
    (["Arı nasıl ses çıkarır", "Arı ne yapar"], ["Arı vızıldar."]),
    (["Ördek nasıl ses çıkarır", "Ördek ne der"], ["Ördek vaklar: vak vak!"]),
    (["Eşek nasıl ses çıkarır", "Eşek ne der"], ["Eşek anırır."]),
]

BASKENT = [("Fransa", "nın", "Paris"), ("Almanya", "nın", "Berlin"), ("İtalya", "nın", "Roma"), ("İspanya", "nın", "Madrid"),
           ("Japonya", "nın", "Tokyo"), ("Rusya", "nın", "Moskova"), ("İngiltere", "nin", "Londra"), ("Mısır", "ın", "Kahire"),
           ("Yunanistan", "ın", "Atina"), ("ABD", "nin", "Washington"), ("Çin", "in", "Pekin"), ("Hindistan", "ın", "Yeni Delhi"),
           ("Brezilya", "nın", "Brasilia"), ("Kanada", "nın", "Ottawa"), ("Azerbaycan", "ın", "Bakü"), ("Portekiz", "in", "Lizbon"),
           ("Hollanda", "nın", "Amsterdam"), ("Avusturya", "nın", "Viyana"), ("Polonya", "nın", "Varşova"), ("Irak", "ın", "Bağdat"),
           ("Suudi Arabistan", "ın", "Riyad"), ("Arjantin", "in", "Buenos Aires"), ("Meksika", "nın", "Meksiko"),
           ("Güney Kore", "nin", "Seul"), ("Ukrayna", "nın", "Kiev")]

# ------------------------------------------------------------------ bilmiyorum
BILMEM = [
    "Bugün hava nasıl", "Hava durumu nedir", "Yarın yağmur yağacak mı", "Saat kaç", "Bugün günlerden ne", "Bugünün tarihi ne",
    "Dolar kaç TL", "Bitcoin kaç dolar", "Borsa bugün nasıl", "Dün ne oldu", "Maçı kim kazandı", "Son dakika haberleri neler",
    "Euro kaç lira", "Altın ne kadar", "En son hangi film çıktı", "Bugün ne oldu",
]
BILMEM_CEVAP = ["Bunu bilmiyorum, internete bağlı değilim. Sadece beynimde öğrendiklerimi biliyorum.",
                "Bunu bilemem, çünkü canlı bilgilere ulaşamıyorum. Başka bir şey sorar mısın?"]
ANLAMADIM = ["asdfgh", "qwerty", "???", "lşkdjf", "hmm", "ııı", "şey"]
ANLAMADIM_CEVAP = ["Bunu anlayamadım, tekrar yazar mısın?", "Tam anlayamadım, başka türlü söyler misin?"]

# ------------------------------------------------------------------ matematik
SAYI = ["sıfır", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz", "on", "on bir", "on iki",
        "on üç", "on dört", "on beş", "on altı", "on yedi", "on sekiz", "on dokuz", "yirmi"]


def sayi_yaz(n, kelime):
    return SAYI[n] if kelime and n <= 20 else str(n)


def matematik(test_orani=0.06):
    egitim, test = [], []
    islemler = []
    for a in range(21):
        for b in range(21):
            islemler.append(("+", a, b, a + b))
            if a >= b:
                islemler.append(("-", a, b, a - b))
    for a in range(11):
        for b in range(11):
            islemler.append(("*", a, b, a * b))
    for b in range(1, 11):
        for c in range(11):
            islemler.append(("/", b * c, b, c))
    random.shuffle(islemler)
    for op, a, b, c in islemler:
        sembol = {"+": "+", "-": "-", "*": "x", "/": "/"}[op]
        ad = {"+": "artı", "-": "eksi", "*": "çarpı", "/": "bölü"}[op]
        kelime = random.random() < 0.3
        x, y = sayi_yaz(a, kelime), sayi_yaz(b, kelime)
        if kelime:
            soru = random.choice([f"{x} {ad} {y} kaç eder", f"{x} {ad} {y} kaçtır", f"{x} {ad} {y} nedir"])
        else:
            soru = random.choice([f"{a} {sembol} {b} kaç eder", f"{a} {ad} {b} kaç eder", f"{a} {sembol} {b} kaçtır",
                                  f"{a} {sembol} {b} işleminin sonucu nedir", f"{a} {sembol} {b} = ?"])
        gercek = {"+": "+", "-": "-", "*": "x", "/": "/"}[op]
        cevap = random.choice([f"{a} {gercek} {b} = {c}", f"{a} {gercek} {b} = {c}", f"Cevap {c}. Çünkü {a} {gercek} {b} = {c}."])
        (test if random.random() < test_orani else egitim).append((soru, cevap))
    return egitim, test


# ------------------------------------------------------------------ kod
ON = ["Şöyle yazabilirsin:\n", "Buyur:\n", "İşte kodu:\n", "", ""]

PY = [
    ("ekrana merhaba dünya yazan kod", 'print("Merhaba Dünya")'),
    ("iki sayıyı toplayan fonksiyon", "def topla(a, b):\n    return a + b"),
    ("iki sayıyı çarpan fonksiyon", "def carp(a, b):\n    return a * b"),
    ("bir sayının çift olup olmadığını bulan fonksiyon", "def cift_mi(n):\n    return n % 2 == 0"),
    ("faktöriyel hesaplayan fonksiyon", "def faktoriyel(n):\n    sonuc = 1\n    for i in range(2, n + 1):\n        sonuc *= i\n    return sonuc"),
    ("fibonacci hesaplayan fonksiyon", "def fibonacci(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a"),
    ("listeyi küçükten büyüğe sıralayan fonksiyon", "def sirala(liste):\n    return sorted(liste)"),
    ("listedeki en büyük sayıyı bulan fonksiyon", "def en_buyuk(liste):\n    return max(liste)"),
    ("bir metni ters çeviren fonksiyon", "def ters_cevir(metin):\n    return metin[::-1]"),
    ("asal sayı kontrolü yapan fonksiyon", "def asal_mi(n):\n    if n < 2:\n        return False\n    for i in range(2, int(n ** 0.5) + 1):\n        if n % i == 0:\n            return False\n    return True"),
    ("palindrom kontrolü yapan fonksiyon", "def palindrom_mu(metin):\n    return metin == metin[::-1]"),
    ("listedeki sayıları toplayan fonksiyon", "def liste_toplami(liste):\n    toplam = 0\n    for x in liste:\n        toplam += x\n    return toplam"),
    ("1'den 10'a kadar sayan döngü", "for i in range(1, 11):\n    print(i)"),
    ("dosya okuyan kod", 'with open("dosya.txt", encoding="utf-8") as f:\n    icerik = f.read()\nprint(icerik)'),
    ("bir sözlük oluşturan kod", 'kisi = {"ad": "Ali", "yas": 12}\nprint(kisi["ad"])'),
    ("bir sınıf tanımlayan kod", 'class Araba:\n    def __init__(self, marka):\n        self.marka = marka\n\n    def bilgi(self):\n        return "Marka: " + self.marka'),
    ("kullanıcının adını soran kod", 'isim = input("Adın ne? ")\nprint("Merhaba", isim)'),
    ("bir sayının karesini alan fonksiyon", "def kare(x):\n    return x * x"),
    ("listenin ortalamasını bulan fonksiyon", "def ortalama(liste):\n    return sum(liste) / len(liste)"),
    ("while döngüsü", "sayac = 0\nwhile sayac < 5:\n    print(sayac)\n    sayac += 1"),
    ("listeye eleman ekleyen kod", "liste = [1, 2]\nliste.append(3)\nprint(liste)"),
    ("yaşa göre if else kontrolü", 'yas = 18\nif yas >= 18:\n    print("Reşitsin")\nelse:\n    print("Reşit değilsin")'),
    ("rastgele sayı üreten kod", "import random\nprint(random.randint(1, 100))"),
    ("5'in çarpım tablosunu yazdıran kod", 'for i in range(1, 11):\n    print(5, "x", i, "=", 5 * i)'),
    ("bir sayının karekökünü bulan kod", "import math\nprint(math.sqrt(16))"),
    ("bir listenin uzunluğunu bulan kod", "liste = [1, 2, 3]\nprint(len(liste))"),
]
HTML = [
    ("bir başlık", "<h1>Merhaba Dünya</h1>"),
    ("bir paragraf", "<p>Bu bir paragraftır.</p>"),
    ("bir buton", "<button>Tıkla</button>"),
    ("bir bağlantı", '<a href="https://example.com">Siteye git</a>'),
    ("bir resim", '<img src="resim.jpg" alt="Bir resim">'),
    ("madde işaretli liste", "<ul>\n  <li>Elma</li>\n  <li>Armut</li>\n  <li>Muz</li>\n</ul>"),
    ("numaralı liste", "<ol>\n  <li>Birinci</li>\n  <li>İkinci</li>\n  <li>Üçüncü</li>\n</ol>"),
    ("bir giriş formu", '<form>\n  <input type="text" placeholder="Adın">\n  <button type="submit">Gönder</button>\n</form>'),
    ("bir tablo", "<table>\n  <tr>\n    <th>Ad</th>\n    <th>Yaş</th>\n  </tr>\n  <tr>\n    <td>Ali</td>\n    <td>12</td>\n  </tr>\n</table>"),
    ("temel bir web sayfası", '<!DOCTYPE html>\n<html lang="tr">\n<head>\n  <meta charset="UTF-8">\n  <title>Sayfam</title>\n</head>\n<body>\n  <h1>Merhaba</h1>\n</body>\n</html>'),
    ("kalın yazı", "<b>Kalın yazı</b>"),
    ("alt satıra geçme", "Birinci satır<br>İkinci satır"),
    ("bir şifre kutusu", '<input type="password" placeholder="Şifre">'),
    ("bir video", '<video src="video.mp4" controls></video>'),
    ("bir seçim kutusu", '<label><input type="checkbox"> Beni hatırla</label>'),
]
CSS = [
    ("kırmızı arka plan", "body {\n  background-color: red;\n}"),
    ("ortalanmış yazı", "p {\n  text-align: center;\n}"),
    ("yuvarlak köşe", ".kutu {\n  border-radius: 12px;\n}"),
    ("gölge efekti", ".kart {\n  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.3);\n}"),
    ("mavi başlık rengi", "h1 {\n  color: blue;\n}"),
    ("büyük yazı boyutu", "p {\n  font-size: 20px;\n}"),
    ("ortalanmış kutu", ".kap {\n  display: flex;\n  justify-content: center;\n  align-items: center;\n}"),
    ("üzerine gelince renk değiştiren buton", "button:hover {\n  background-color: darkred;\n}"),
    ("siyah kenarlık", ".kutu {\n  border: 2px solid black;\n}"),
    ("kalın yazı", "p {\n  font-weight: bold;\n}"),
]
JS = [
    ("uyarı penceresi", 'alert("Merhaba!");'),
    ("konsola yazdırma", 'console.log("Merhaba Dünya");'),
    ("iki sayıyı toplayan fonksiyon", "function topla(a, b) {\n  return a + b;\n}"),
    ("1'den 10'a kadar döngü", "for (let i = 1; i <= 10; i++) {\n  console.log(i);\n}"),
    ("butona tıklama olayı", 'document.querySelector("button").addEventListener("click", () => {\n  alert("Tıkladın!");\n});'),
    ("dizi tanımlama", 'const meyveler = ["elma", "armut", "muz"];\nconsole.log(meyveler[0]);'),
    ("değişken tanımlama", 'let sayi = 5;\nconst isim = "Ali";'),
    ("yaşa göre if else kontrolü", 'if (yas >= 18) {\n  console.log("Reşit");\n} else {\n  console.log("Reşit değil");\n}'),
    ("rastgele sayı üretme", "const sayi = Math.floor(Math.random() * 100);\nconsole.log(sayi);"),
    ("sayfadaki bir başlığın yazısını değiştirme", 'document.getElementById("baslik").textContent = "Yeni başlık";'),
]

KOD_KALIP = {
    "Python": ["Python'da {d} yaz", "Python'da {d} yazar mısın", "Bana Python ile {d} yaz", "Python kullanarak {d} yaz", "{d} Python ile nasıl yazılır"],
    "HTML": ["HTML'de {d} nasıl yapılır", "HTML ile {d} yaz", "{d} için HTML kodu yazar mısın", "HTML'de {d} yaz"],
    "CSS": ["CSS ile {d} nasıl yapılır", "{d} için CSS yaz", "CSS'te {d} nasıl yapılır", "{d} için CSS kodu yazar mısın"],
    "JavaScript": ["JavaScript'te {d} yaz", "{d} için JavaScript kodu yaz", "JavaScript ile {d} nasıl yapılır", "JavaScript'te {d} yazar mısın"],
}
# Eğitimde hiç kullanılmayan kalıplar (test için): her dilde bir tane
KOD_TEST_KALIP = {
    "Python": "Bana {d} Python koduyla gösterir misin",
    "HTML": "{d} eklemek istiyorum, HTML kodu nedir",
    "CSS": "{d} yapmak istiyorum, CSS ne yazmalıyım",
    "JavaScript": "{d} lazım, JavaScript kodu verir misin",
}


def kod_uret():
    egitim, test = [], []
    for dil, liste in (("Python", PY), ("HTML", HTML), ("CSS", CSS), ("JavaScript", JS)):
        for d, kod in liste:
            for kalip in KOD_KALIP[dil]:
                for _ in range(2):
                    egitim.append((kalip.format(d=d), random.choice(ON) + kod))
            test.append((KOD_TEST_KALIP[dil].format(d=d), kod))
    return egitim, test


# ------------------------------------------------------------------ birleştir
def uret():
    egitim, test = [], []
    for sorular, cevaplar in SOSYAL + BILGI:
        for s in sorular:
            for _ in range(4):
                egitim.append((gurultu(s), random.choice(cevaplar)))
    for ulke, ek, bk in BASKENT:
        for s in (f"{ulke}'{ek} başkenti neresi", f"{ulke}'{ek} başkenti nedir", f"{ulke}'{ek} başkentini söyler misin"):
            egitim.append((s, f"{ulke}'{ek} başkenti {bk}'dır." if False else f"{bk}, {ulke}'{ek} başkentidir."))
        egitim.append((f"{bk} hangi ülkenin başkenti", f"{bk}, {ulke}'{ek} başkentidir."))
    for s in BILMEM:
        for _ in range(3):
            egitim.append((gurultu(s), random.choice(BILMEM_CEVAP)))
    for s in ANLAMADIM:
        for _ in range(2):
            egitim.append((s, random.choice(ANLAMADIM_CEVAP)))
    m_e, m_t = matematik()
    k_e, k_t = kod_uret()
    # v1 test dosyası varsa: oradaki matematik işlemleri eğitimden çıkar (temiz test)
    yasak = set()
    v1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sohbet_test_v1.txt")
    if os.path.exists(v1):
        for satir in open(v1, encoding="utf-8").read().split("\n"):
            soru_c, _, cevap_c = satir.partition("\t")
            if "=" in cevap_c and "\\n" not in cevap_c:
                yasak.add(cevap_c.split(". Çünkü ")[-1].strip(" ."))
    m_e = [(s, c) for s, c in m_e if not any(y in c for y in yasak)]
    egitim += m_e + k_e
    test += m_t[:25] + k_t
    random.shuffle(egitim)
    return egitim, test


def gurultu(s):
    """Soruya doğal küçük farklar ekler: soru işareti, küçük harf, hitap."""
    r = random.random()
    if r < 0.25:
        return s + "?"
    if r < 0.4:
        return s[0].lower() + s[1:]
    if r < 0.55:
        return "Troy, " + s[0].lower() + s[1:]
    if r < 0.65:
        return "Selam, " + s[0].lower() + s[1:] + "?"
    if r < 0.75:
        return s + " Troy"
    if r < 0.82:
        return "Söylesene, " + s[0].lower() + s[1:] + "?"
    return s


def belge(s, c):
    return f"### sohbet\nSoru: {s}\nCevap: {c}\n<son>\n"


if __name__ == "__main__":
    egitim, test = uret()
    open("sohbet_veri.txt", "w", encoding="utf-8").write("".join(belge(s, c) for s, c in egitim))
    if not os.path.exists("sohbet_test_v1.txt"):
        open("sohbet_test.txt", "w", encoding="utf-8").write("\n".join(f"{s}\t{c}".replace("\n", "\\n") for s, c in test))
    print(f"eğitim belgesi: {len(egitim)}   test belgesi: {len(test)}")
