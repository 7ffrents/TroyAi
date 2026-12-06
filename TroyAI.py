#!/usr/bin/env python3
"""
TroyAI - Kodcu Troy: eğit ve konuş (tek dosya, pencere arayüzlü)

Çalıştırma:  .venv/bin/python3 TroyAI.py

Pencerede:
  - "Kaç adım eğitilsin?" kutusuna bir sayı yaz
  - Eğit   : eğitimi başlatır (kaldığı yerden devam eder)
  - Bitir  : eğitimi durdurur ve beyni kaydeder
  - Konuşma: Troy ile yazışma penceresini açar (eğitim bitmiş olmalı); "sohbet" türünde soru sorarsın

Bu dosyanın yanında şunlar durmalı: tokenizer.json, agirlik3.pt (ya da beyin3.pt), egitim_metni.txt
(sohbet_veri.txt de varsa eğitime soru-cevap verisi karışır)
"""
import math
import os
import queue
import random
import threading
import time

import numpy as np
import torch
import torch.nn as nn
from tokenizers import Tokenizer
from torch.nn import functional as F

KLASOR = os.path.dirname(os.path.abspath(__file__))
BLOK, KATMAN, KAFA, GENISLIK, TOPLU = 256, 4, 6, 192, 16
OGRENME = 6e-4
SOHBET_ORAN = float(os.environ.get("TROY_SOHBET", "0.35"))   # her partide örneklerin bu kadarı soru-cevap verisinden gelir (sohbet_veri.txt varsa)
torch.set_num_threads(max(1, os.cpu_count() or 1))


def aygit_sec():
    """Ekran kartı çalışıyorsa onu, yoksa işlemciyi seç. (TROY_AYGIT=cpu yazarsan her zaman CPU)"""
    if os.environ.get("TROY_AYGIT", "").lower() == "cpu" or not torch.cuda.is_available():
        return torch.device("cpu"), "CPU"
    try:  # kart görünüyor ama gerçekten hesap yapabiliyor mu? (eski kartlarda burada patlar)
        a = torch.randn(64, 64, device="cuda")
        torch.softmax(a @ a, dim=-1).sum().item()
        return torch.device("cuda"), "GPU: " + torch.cuda.get_device_name(0)
    except Exception as e:
        return torch.device("cpu"), f"CPU (ekran kartı görünüyor ama çalışmadı: {str(e)[:80]})"


AYGIT, AYGIT_AD = aygit_sec()


def yol(ad):
    return os.path.join(KLASOR, ad)


# ---------------------------------------------------------------- beyin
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
        self.kafa.weight = self.parca_gomme.weight

    def forward(self, idx, hedef=None):
        T = idx.shape[1]
        x = self.parca_gomme(idx) + self.yer_gomme(torch.arange(T, device=idx.device))
        logits = self.kafa(self.son_norm(self.bloklar(x)))
        kayip = None if hedef is None else F.cross_entropy(logits.view(-1, logits.size(-1)), hedef.view(-1))
        return logits, kayip


# ---------------------------------------------------------------- motor (eğitim + yazma)
class Motor:
    def __init__(self, yaz_log):
        self.log = yaz_log
        self.tok = Tokenizer.from_file(yol("tokenizer.json"))
        self.son = self.tok.token_to_id("<son>")
        self.model = KodcuTroy(self.tok.get_vocab_size())
        self.opt_durum = None
        self.adim = 0
        self.egitiyor = False
        self.dur = False
        self.veri = None
        self.sohbet = None
        tam, hafif = yol("beyin3.pt"), yol("agirlik3.pt")
        if os.path.exists(tam):
            k = torch.load(tam, map_location="cpu", weights_only=False)
            self.model.load_state_dict(k["model"])
            self.adim, self.opt_durum = k["adim"], k.get("opt")
            self.log(f"Beyin yüklendi: {self.adim}. adım (beyin3.pt)")
        elif os.path.exists(hafif):
            k = torch.load(hafif, map_location="cpu", weights_only=False)
            self.model.load_state_dict(k["model"])
            self.adim = k.get("adim", 0)
            self.log(f"Beyin yüklendi: {self.adim}. adım (agirlik3.pt)")
        else:
            self.log("Kayıtlı beyin yok, sıfırdan başlanacak.")
        self.model.to(AYGIT)
        self.model.eval()
        self.log(f"Aygıt: {AYGIT_AD}")

    # ---- veri
    def _veri(self):
        if self.veri is not None:
            return self.veri
        onbellek = yol("tokenler3.npy")
        if os.path.exists(onbellek):
            a = np.load(onbellek)
        else:
            if not os.path.exists(yol("egitim_metni.txt")):
                raise FileNotFoundError("egitim_metni.txt bulunamadı (TroyAI.py ile aynı klasörde olmalı).")
            self.log("Metin kelime parçalarına çevriliyor (ilk seferde bir kere, birkaç dakika sürebilir)...")
            metin = open(yol("egitim_metni.txt"), encoding="utf-8").read()
            ids = []
            for e in self.tok.encode_batch([metin[i:i + 200_000] for i in range(0, len(metin), 200_000)]):
                ids.extend(e.ids)
            a = np.array(ids, dtype=np.uint16)
            np.save(onbellek, a)
        v = torch.from_numpy(a.astype(np.int64))
        n = int(0.98 * len(v))
        self.veri = (v[:n], v[n:])
        self.log(f"Veri hazır: {len(v):,} kelime parçası")
        self._sohbet_yukle()
        return self.veri

    def _sohbet_yukle(self):
        """sohbet_veri.txt varsa soru-cevap belgelerini de eğitime karıştırır."""
        yol_txt, yol_npy = yol("sohbet_veri.txt"), yol("sohbet_tokenler.npy")
        if not os.path.exists(yol_txt):
            return
        if os.path.exists(yol_npy) and os.path.getmtime(yol_npy) >= os.path.getmtime(yol_txt):
            a = np.load(yol_npy)
        else:
            a = np.array(self.tok.encode(open(yol_txt, encoding="utf-8").read()).ids, dtype=np.uint16)
            np.save(yol_npy, a)
        v = torch.from_numpy(a.astype(np.int64))
        bas = [0] + [i + 1 for i in (v == self.son).nonzero().flatten().tolist()]
        bas = [i for i in bas if i + BLOK + 1 < len(v)]
        if bas:
            self.sohbet = (v, bas)
            self.log(f"Sohbet verisi hazır: {len(v):,} kelime parçası (partilerin %{int(SOHBET_ORAN * 100)}'i)")

    def _parti(self, d):
        ix = torch.randint(len(d) - BLOK - 1, (TOPLU,)).tolist()
        pencere = [(d, i) for i in ix]
        if self.sohbet is not None:
            sv, bas = self.sohbet
            for k in range(TOPLU):
                if random.random() < SOHBET_ORAN:
                    pencere[k] = (sv, random.choice(bas))      # belge başından başlar
        return (torch.stack([w[i:i + BLOK] for w, i in pencere]),
                torch.stack([w[i + 1:i + BLOK + 1] for w, i in pencere]))

    def kaydet(self, opt=None, hafif=False):
        ayar = {"BLOK": BLOK, "KATMAN": KATMAN, "KAFA": KAFA, "GENISLIK": GENISLIK}
        if opt is not None:
            torch.save({"model": self.model.state_dict(), "opt": opt.state_dict(), "adim": self.adim, "ayarlar": ayar},
                       yol("beyin3.pt.gecici"))
            os.replace(yol("beyin3.pt.gecici"), yol("beyin3.pt"))
        if hafif:
            torch.save({"model": {k: v.cpu() for k, v in self.model.state_dict().items()}, "ayarlar": ayar, "adim": self.adim},
                       yol("agirlik3.pt"))

    # ---- eğitim (ayrı iş parçacığında çalışır)
    def egit(self, adim_sayisi, bitti):
        self.egitiyor, self.dur = True, False
        try:
            egitim, sinav = self._veri()
            self.model.train()
            opt = torch.optim.AdamW(self.model.parameters(), lr=OGRENME, weight_decay=0.01, betas=(0.9, 0.95))
            if self.opt_durum is not None:
                try:
                    opt.load_state_dict(self.opt_durum)
                except Exception:
                    pass
            ilk, t0 = self.adim, time.time()
            kayip_ort = None
            ysay = max(1, min(20, adim_sayisi // 5))
            self.log(f"Eğitim başladı: {adim_sayisi} adım ({self.adim}. adımdan devam)")
            for i in range(adim_sayisi):
                if self.dur:
                    break
                lr = OGRENME * (i + 1) / ysay if i < ysay else \
                    OGRENME * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * (i - ysay) / max(1, adim_sayisi - ysay))))
                for g in opt.param_groups:
                    g["lr"] = lr
                x, y = self._parti(egitim)
                x, y = x.to(AYGIT), y.to(AYGIT)
                _, kayip = self.model(x, y)
                opt.zero_grad(set_to_none=True)
                kayip.backward()
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                opt.step()
                self.adim += 1
                kayip_ort = kayip.item() if kayip_ort is None else 0.95 * kayip_ort + 0.05 * kayip.item()
                if (i + 1) % 25 == 0 or i + 1 == adim_sayisi:
                    kalan = (time.time() - t0) / (i + 1) * (adim_sayisi - i - 1)
                    self.log(f"adım {self.adim} ({i + 1}/{adim_sayisi}) | kayıp {kayip_ort:.3f} | kalan ~{kalan / 60:.1f} dk")
                if (i + 1) % 100 == 0:
                    self.kaydet(opt)
            self.opt_durum = opt.state_dict()
            self.kaydet(opt, hafif=True)
            self.model.eval()
            self.log(("Eğitim durduruldu" if self.dur else "Eğitim bitti") + f", beyin kaydedildi ({self.adim}. adım).")
        except Exception as e:
            self.log(f"HATA: {e}")
        finally:
            self.egitiyor = False
            bitti()

    # ---- yazma
    @torch.no_grad()
    def yaz(self, tur, bas, sicaklik=0.7, en_fazla=200, ilerle=None):
        self.model.eval()
        ids = self.tok.encode(f"### {tur}\n{bas}").ids
        n0 = len(ids)
        for _ in range(en_fazla):
            logits, _ = self.model(torch.tensor([ids[-BLOK:]], device=AYGIT))
            l = logits[0, -1] / sicaklik
            v, _ = torch.topk(l, 40)
            l[l < v[-1]] = -float("inf")
            yeni = torch.multinomial(F.softmax(l, dim=-1), 1).item()
            if yeni == self.son:
                break
            ids.append(yeni)
            if ilerle:
                ilerle(self._metin(ids))
        return self._metin(ids)

    @torch.no_grad()
    def cevap(self, soru, sicaklik=0.6, en_fazla=220, ilerle=None, gecmis=None):
        """Sohbet: soruyu (ve varsa önceki turları) verir, Troy'un cevabını döndürür.
        <son> ya da yeni bir "Soru:" satırı görünce durur. gecmis = [(soru, cevap), ...]"""
        self.model.eval()
        turlar = list(gecmis or [])[-2:]
        while True:
            metin = "### sohbet\n" + "".join(f"Soru: {s}\nCevap: {c}\n" for s, c in turlar)
            ids = self.tok.encode(metin + f"Soru: {soru.strip()}\nCevap:").ids
            if len(ids) <= BLOK - 60 or not turlar:
                break
            turlar.pop(0)                                   # sığmıyorsa en eski turu at
        n0 = len(ids)
        cevap = ""
        for _ in range(en_fazla):
            logits, _ = self.model(torch.tensor([ids[-BLOK:]], device=AYGIT))
            l = logits[0, -1] / sicaklik
            v, _ = torch.topk(l, 40)
            l[l < v[-1]] = -float("inf")
            yeni = torch.multinomial(F.softmax(l, dim=-1), 1).item()
            if yeni == self.son:
                break
            ids.append(yeni)
            cevap = self.tok.decode(ids[n0:])
            if "\nSoru:" in cevap:
                cevap = cevap.split("\nSoru:")[0]
                break
            if ilerle:
                ilerle(cevap.strip())
        if ilerle:
            ilerle(cevap.strip())          # "Soru" gibi yarım kalan kısım ekranda kalmasın
        return cevap.strip()

    def _metin(self, ids):
        s = self.tok.decode(ids)
        return s.split("\n", 1)[1] if "\n" in s else s


# ---------------------------------------------------------------- pencere
RENK = {
    "zemin": "#0a0a0c", "panel": "#131317", "cizgi": "#2a2a31",
    "kirmizi": "#ff1f1f", "koyu": "#8f1010", "parlak": "#ff4d4d",
    "metin": "#ececf0", "soluk": "#8a8a94", "terminal": "#050506",
}
YAZI = "DejaVu Sans Mono"
BASLIK = "DejaVu Sans"

_HARFLER = [
    [" _____ ", "|_   _|", "  | |  ", "  | |  ", "  |_|  "],
    [" ____  ", "|  _ \\ ", "| |_) |", "|  _ < ", "|_| \\_\\"],
    ["  ___  ", " / _ \\ ", "| | | |", "| |_| |", " \\___/ "],
    ["__   __", "\\ \\ / /", " \\ V / ", "  | |  ", "  |_|  "],
]
BANNER = "\n".join("".join(h[i] for h in _HARFLER) for i in range(5))


def arayuz():
    import re
    import tkinter as tk

    R = RENK

    class Dugme(tk.Label):
        """Kırmızı ROG tarzı düğme (dolu ya da çerçeveli)."""

        def __init__(self, ana, metin, komut, dolu=False, genislik=12):
            super().__init__(ana, text=metin, width=genislik, font=(YAZI, 10, "bold"),
                             padx=10, pady=6, bd=0)
            self.komut, self.dolu, self.etkin = komut, dolu, True
            self.bind("<Button-1>", self._tikla)
            self.bind("<Enter>", lambda e: self._boya(True))
            self.bind("<Leave>", lambda e: self._boya(False))
            self._boya(False)

        def _tikla(self, _=None):
            if self.etkin:
                self.komut()

        def _boya(self, ustunde):
            if not self.etkin:
                self.configure(bg=R["panel"], fg="#55555d", cursor="arrow", highlightthickness=1,
                               highlightbackground=R["cizgi"], highlightcolor=R["cizgi"])
            elif self.dolu:
                self.configure(bg=R["parlak"] if ustunde else R["kirmizi"], fg="#ffffff",
                               cursor="hand2", highlightthickness=0)
            else:
                self.configure(bg=R["koyu"] if ustunde else R["panel"],
                               fg="#ffffff" if ustunde else R["parlak"], cursor="hand2",
                               highlightthickness=1, highlightbackground=R["kirmizi"],
                               highlightcolor=R["kirmizi"])

        def ac(self, durum):
            self.etkin = bool(durum)
            self._boya(False)

    class Secici(tk.Frame):
        """Yan yana etiketlerden biri seçilir."""

        def __init__(self, ana, secenekler, varsayilan):
            super().__init__(ana, bg=R["zemin"])
            self.deger = varsayilan
            self.etiketler = {}
            for s in secenekler:
                e = tk.Label(self, text=s, font=(YAZI, 9, "bold"), padx=8, pady=3, cursor="hand2")
                e.pack(side="left", padx=2)
                e.bind("<Button-1>", lambda ev, s=s: self.sec(s))
                self.etiketler[s] = e
            self.sec(varsayilan)

        def sec(self, s):
            self.deger = s
            for k, e in self.etiketler.items():
                if k == s:
                    e.configure(bg=R["kirmizi"], fg="#ffffff")
                else:
                    e.configure(bg=R["panel"], fg=R["soluk"])

    kuyruk = queue.Queue()
    kok = tk.Tk()
    kok.title("TroyAI")
    kok.geometry("920x680")
    kok.minsize(720, 540)
    kok.configure(bg=R["zemin"])

    # ---- üst şerit
    ust = tk.Frame(kok, bg=R["zemin"])
    ust.pack(fill="x", padx=18, pady=(14, 6))
    tk.Label(ust, text="TROY", font=(BASLIK, 30, "bold"), fg=R["kirmizi"], bg=R["zemin"]).pack(side="left")
    tk.Label(ust, text="AI", font=(BASLIK, 30, "bold"), fg=R["metin"], bg=R["zemin"]).pack(side="left", padx=(6, 0))
    sag = tk.Frame(ust, bg=R["zemin"])
    sag.pack(side="right")
    durum = tk.Label(sag, text="BEYİN  ...", font=(YAZI, 11, "bold"), fg=R["metin"], bg=R["zemin"], anchor="e")
    durum.pack(anchor="e")
    aygit_et = tk.Label(sag, text="Aygıt: ...", font=(YAZI, 9), fg=R["soluk"], bg=R["zemin"], anchor="e")
    aygit_et.pack(anchor="e")
    tk.Frame(kok, height=2, bg=R["kirmizi"]).pack(fill="x", padx=18)

    # ---- kontrol paneli
    pano = tk.Frame(kok, bg=R["panel"], highlightthickness=1, highlightbackground=R["cizgi"])
    pano.pack(fill="x", padx=18, pady=(12, 0))
    ic = tk.Frame(pano, bg=R["panel"])
    ic.pack(fill="x", padx=12, pady=10)
    tk.Label(ic, text="ADIM SAYISI", font=(YAZI, 9, "bold"), fg=R["soluk"], bg=R["panel"]).pack(side="left")
    adim_kutu = tk.Entry(ic, width=9, font=(YAZI, 12, "bold"), bg=R["zemin"], fg=R["metin"],
                         insertbackground=R["kirmizi"], relief="flat", justify="center",
                         highlightthickness=1, highlightbackground=R["cizgi"], highlightcolor=R["kirmizi"])
    adim_kutu.insert(0, "1000")
    adim_kutu.pack(side="left", padx=10, ipady=4)
    btn_egit = Dugme(ic, "▶  EĞİT", lambda: egit_bas(), dolu=True)
    btn_bitir = Dugme(ic, "■  BİTİR", lambda: bitir())
    btn_konus = Dugme(ic, "💬  KONUŞMA", lambda: konusma(), genislik=14)
    for b in (btn_egit, btn_bitir, btn_konus):
        b.pack(side="left", padx=5)
    btn_bitir.ac(False)

    # ---- ilerleme çubuğu ve kayıp grafiği
    ilerleme = tk.Canvas(kok, height=8, bg=R["panel"], highlightthickness=0)
    ilerleme.pack(fill="x", padx=18, pady=(10, 0))
    grafik = tk.Canvas(kok, height=76, bg=R["panel"], highlightthickness=1, highlightbackground=R["cizgi"])
    grafik.pack(fill="x", padx=18, pady=(8, 0))
    kayiplar = []

    def ilerleme_ciz(oran):
        w = max(ilerleme.winfo_width(), 1)
        ilerleme.delete("all")
        ilerleme.create_rectangle(0, 0, int(w * max(0.0, min(1.0, oran))), 8, fill=R["kirmizi"], outline="")

    def grafik_ciz():
        grafik.delete("all")
        w, h = max(grafik.winfo_width(), 40), max(grafik.winfo_height(), 40)
        grafik.create_text(8, 6, anchor="nw", text="KAYIP", font=(YAZI, 8, "bold"), fill=R["soluk"])
        if len(kayiplar) < 2:
            return
        son = kayiplar[-300:]
        lo, hi = min(son), max(son)
        aralik = (hi - lo) or 1.0
        nok = []
        for i, v in enumerate(son):
            nok.append(8 + (w - 16) * i / (len(son) - 1))
            nok.append(h - 8 - (h - 28) * (v - lo) / aralik)
        grafik.create_line(*nok, fill=R["kirmizi"], width=2)
        grafik.create_text(w - 8, 6, anchor="ne", text=f"{son[-1]:.3f}", font=(YAZI, 10, "bold"), fill=R["metin"])

    # ---- günlük
    kutu = tk.Frame(kok, bg=R["panel"], highlightthickness=1, highlightbackground=R["cizgi"])
    kutu.pack(fill="both", expand=True, padx=18, pady=12)
    kay = tk.Scrollbar(kutu, troughcolor=R["panel"], bg=R["cizgi"], bd=0, highlightthickness=0, width=10)
    gunluk = tk.Text(kutu, bg=R["panel"], fg=R["metin"], font=(YAZI, 10), relief="flat", bd=0,
                     padx=10, pady=8, wrap="word", state="disabled", yscrollcommand=kay.set)
    kay.configure(command=gunluk.yview)
    kay.pack(side="right", fill="y")
    gunluk.pack(side="left", fill="both", expand=True)
    gunluk.tag_configure("kayip", foreground=R["parlak"])
    gunluk.tag_configure("hata", foreground="#ff6b6b", font=(YAZI, 10, "bold"))
    gunluk.tag_configure("soluk", foreground=R["soluk"])

    def yaz_log(s):
        kuyruk.put(("log", s))

    def log_goster(s):
        m = re.search(r"\((\d+)/(\d+)\) \| kayıp ([0-9.]+)", s)
        if m:
            ilerleme_ciz(int(m.group(1)) / max(1, int(m.group(2))))
            kayiplar.append(float(m.group(3)))
            grafik_ciz()
        if s.startswith("Aygıt:"):
            aygit_et.configure(text=s)
        etiket = "hata" if s.startswith("HATA") else ("kayip" if m else "soluk")
        gunluk.configure(state="normal")
        gunluk.insert("end", s + "\n", etiket)
        gunluk.see("end")
        gunluk.configure(state="disabled")

    try:
        motor = Motor(yaz_log)
    except Exception as e:
        motor = None
        yaz_log(f"HATA: {e}")

    def bitti():
        kuyruk.put(("bitti", ""))

    def egit_bas():
        if not motor or motor.egitiyor:
            return
        try:
            n = int(adim_kutu.get())
            assert n > 0
        except Exception:
            log_goster("HATA: adım sayısı pozitif bir tam sayı olmalı.")
            return
        kayiplar.clear()
        ilerleme_ciz(0)
        grafik_ciz()
        btn_egit.ac(False)
        btn_konus.ac(False)
        btn_bitir.ac(True)
        threading.Thread(target=motor.egit, args=(n, bitti), daemon=True).start()

    def bitir():
        if motor and motor.egitiyor:
            motor.dur = True
            log_goster("Bitiriliyor, mevcut adım tamamlanınca beyin kaydedilecek...")

    sohbet_pen = []

    def konusma():
        if not motor or motor.egitiyor:
            log_goster("Önce eğitimi bitir (BİTİR düğmesi).")
            return
        if sohbet_pen and sohbet_pen[0].winfo_exists():
            sohbet_pen[0].lift()
            return
        pen = tk.Toplevel(kok)
        sohbet_pen[:] = [pen]
        pen.title("Troy ile konuşma")
        pen.geometry("900x660")
        pen.configure(bg=R["zemin"])

        sira = tk.Frame(pen, bg=R["zemin"])
        sira.pack(fill="x", padx=14, pady=(12, 6))
        tk.Label(sira, text="TÜR", font=(YAZI, 9, "bold"), fg=R["soluk"], bg=R["zemin"]).pack(side="left")
        tur = Secici(sira, ["sohbet", "python", "html", "css", "javascript", "turkce"], "sohbet")
        tur.pack(side="left", padx=(8, 22))
        tk.Label(sira, text="SICAKLIK", font=(YAZI, 9, "bold"), fg=R["soluk"], bg=R["zemin"]).pack(side="left")
        sic = Secici(sira, ["Sakin", "Normal", "Çılgın"], "Normal")
        sic.pack(side="left", padx=8)
        gecmis = []        # (soru, cevap) çiftleri: Troy son 2 turu hatırlar
        yeni_btn = Dugme(sira, "↺ YENİ SOHBET", lambda: temizle(), genislik=15)
        yeni_btn.pack(side="right")
        tk.Frame(pen, height=2, bg=R["kirmizi"]).pack(fill="x", padx=14)

        # alt çubuk önce paketlenir ki küçük pencerede kaybolmasın
        alt = tk.Frame(pen, bg=R["panel"], highlightthickness=1, highlightbackground=R["kirmizi"])
        alt.pack(side="bottom", fill="x", padx=14, pady=(0, 14))
        cerceve = tk.Frame(pen, bg=R["terminal"], highlightthickness=1, highlightbackground=R["cizgi"])
        cerceve.pack(fill="both", expand=True, padx=14, pady=12)
        kay2 = tk.Scrollbar(cerceve, troughcolor=R["terminal"], bg=R["cizgi"], bd=0, highlightthickness=0, width=10)
        cikti = tk.Text(cerceve, bg=R["terminal"], fg=R["metin"], font=(YAZI, 11), relief="flat", bd=0,
                        padx=14, pady=10, wrap="word", yscrollcommand=kay2.set)
        kay2.configure(command=cikti.yview)
        kay2.pack(side="right", fill="y")
        cikti.pack(side="left", fill="both", expand=True)
        cikti.tag_configure("banner", foreground=R["kirmizi"], font=(YAZI, 11, "bold"))
        cikti.tag_configure("komut", foreground=R["parlak"], font=(YAZI, 11, "bold"))
        cikti.tag_configure("troy", foreground=R["metin"])
        cikti.tag_configure("bilgi", foreground=R["soluk"])
        cikti.insert("end", BANNER + "\n", "banner")
        cikti.insert("end", "\nSOHBET: bir soru yaz, Troy cevaplasın.  Örnek: Merhaba / 5 + 3 kaç eder / Python'da topla fonksiyonu yaz\n"
                            "DİĞER TÜRLER (python, html...): bir başlangıç yaz, Troy devam ettirsin.  Örnek: def topla\n"
                            "Not: Troy son 2 soru-cevabı hatırlar. Konu değiştirirken YENİ SOHBET düğmesine basabilirsin.\n", "bilgi")
        cikti.configure(state="disabled")

        tk.Label(alt, text="troy@kodcu:~$", font=(YAZI, 11, "bold"), fg=R["kirmizi"], bg=R["panel"]).pack(
            side="left", padx=(10, 6), pady=8)
        gonder = Dugme(alt, "GÖNDER ⏎", lambda: yolla(), dolu=True, genislik=10)
        gonder.pack(side="right", padx=6, pady=5)
        giris = tk.Entry(alt, font=(YAZI, 11), bg=R["panel"], fg=R["metin"], insertbackground=R["kirmizi"],
                         relief="flat", highlightthickness=0)
        giris.pack(side="left", fill="x", expand=True, ipady=4)

        def goster(s):
            kuyruk.put(("sohbet", (cikti, s)))

        def temizle():
            gecmis.clear()
            cikti.configure(state="normal")
            cikti.insert("end", "\n--- yeni sohbet: Troy önceki konuşmayı unuttu ---\n", "bilgi")
            cikti.see("end")
            cikti.configure(state="disabled")

        def calis(t, b, c):
            try:
                if t == "sohbet":
                    cvp = motor.cevap(b, c, ilerle=goster, gecmis=list(gecmis))
                    if cvp:
                        gecmis.append((b, cvp))
                        del gecmis[:-2]
                else:
                    motor.yaz(t, b, c, ilerle=goster)
            except Exception as e:
                kuyruk.put(("log", f"HATA (konuşma): {e}"))
            kuyruk.put(("sohbet_bitti", (gonder, cikti)))

        def yolla(_=None):
            if not gonder.etkin:
                return
            b = giris.get()
            gonder.ac(False)
            cikti.configure(state="normal")
            etiket = "" if tur.deger == "sohbet" else f"[{tur.deger}] "
            cikti.insert("end", f"\ntroy@kodcu:~$ {etiket}{b}\n", "komut")
            cikti.mark_set("baslangic", "end-1c")
            cikti.mark_gravity("baslangic", "left")
            cikti.see("end")
            cikti.configure(state="disabled")
            if tur.deger == "sohbet":
                c = {"Sakin": 0.3, "Normal": 0.6, "Çılgın": 1.0}[sic.deger]
            else:
                c = {"Sakin": 0.5, "Normal": 0.7, "Çılgın": 1.0}[sic.deger]
            threading.Thread(target=calis, args=(tur.deger, b, c), daemon=True).start()

        giris.bind("<Return>", yolla)
        giris.insert(0, "Merhaba")
        giris.focus()

    def kontrol():
        try:
            while True:
                tur, v = kuyruk.get_nowait()
                try:
                    if tur == "log":
                        log_goster(v)
                    elif tur == "bitti":
                        btn_egit.ac(True)
                        btn_konus.ac(True)
                        btn_bitir.ac(False)
                    elif tur == "sohbet":
                        pencere_metni, s = v
                        pencere_metni.configure(state="normal")
                        pencere_metni.delete("baslangic", "end-1c")
                        pencere_metni.insert("end", s + "▌", "troy")
                        pencere_metni.see("end")
                        pencere_metni.configure(state="disabled")
                    elif tur == "sohbet_bitti":
                        gonder, pencere_metni = v
                        pencere_metni.configure(state="normal")
                        if pencere_metni.get("end-2c", "end-1c") == "▌":
                            pencere_metni.delete("end-2c", "end-1c")
                        pencere_metni.insert("end", "\n")
                        pencere_metni.configure(state="disabled")
                        gonder.ac(True)
                except tk.TclError:
                    pass  # pencere kapatılmış
        except queue.Empty:
            pass
        if motor:
            durum.configure(text=f"BEYİN  {motor.adim}. adım" + ("   ●  EĞİTİLİYOR" if motor.egitiyor else ""))
        kok.after(100, kontrol)

    def kapat():
        if motor and motor.egitiyor:
            motor.dur = True
            durum.configure(text="Beyin kaydediliyor, pencere birazdan kapanacak...")
            kok.after(500, kapat)
        else:
            kok.destroy()

    kok.protocol("WM_DELETE_WINDOW", kapat)
    kontrol()
    kok.mainloop()


if __name__ == "__main__":
    arayuz()
