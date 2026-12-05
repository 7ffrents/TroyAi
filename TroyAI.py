#!/usr/bin/env python3
"""
TroyAI - Kodcu Troy: eğit ve konuş (tek dosya, pencere arayüzlü)

Çalıştırma:  .venv/bin/python3 TroyAI.py

Pencerede:
  - "Kaç adım eğitilsin?" kutusuna bir sayı yaz
  - Eğit   : eğitimi başlatır (kaldığı yerden devam eder)
  - Bitir  : eğitimi durdurur ve beyni kaydeder
  - Konuşma: Troy ile yazışma penceresini açar (eğitim bitmiş olmalı)

Bu dosyanın yanında şunlar durmalı: tokenizer.json, agirlik3.pt, egitim_metni.txt
"""
import math
import os
import queue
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
torch.set_num_threads(max(1, os.cpu_count() or 1))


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
        self.model.eval()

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
        return self.veri

    @staticmethod
    def _parti(d):
        ix = torch.randint(len(d) - BLOK - 1, (TOPLU,))
        return torch.stack([d[i:i + BLOK] for i in ix]), torch.stack([d[i + 1:i + BLOK + 1] for i in ix])

    def kaydet(self, opt=None, hafif=False):
        ayar = {"BLOK": BLOK, "KATMAN": KATMAN, "KAFA": KAFA, "GENISLIK": GENISLIK}
        if opt is not None:
            torch.save({"model": self.model.state_dict(), "opt": opt.state_dict(), "adim": self.adim, "ayarlar": ayar},
                       yol("beyin3.pt.gecici"))
            os.replace(yol("beyin3.pt.gecici"), yol("beyin3.pt"))
        if hafif:
            torch.save({"model": self.model.state_dict(), "ayarlar": ayar, "adim": self.adim}, yol("agirlik3.pt"))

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
            logits, _ = self.model(torch.tensor([ids[-BLOK:]]))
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

    def _metin(self, ids):
        s = self.tok.decode(ids)
        return s.split("\n", 1)[1] if "\n" in s else s


# ---------------------------------------------------------------- pencere
def arayuz():
    import tkinter as tk
    from tkinter import ttk
    from tkinter.scrolledtext import ScrolledText

    kuyruk = queue.Queue()
    kok = tk.Tk()
    kok.title("TroyAI - Kodcu Troy")
    kok.geometry("760x520")

    ust = ttk.Frame(kok, padding=10)
    ust.pack(fill="x")
    ttk.Label(ust, text="Kaç adım eğitilsin?").pack(side="left")
    adim_kutu = ttk.Entry(ust, width=8)
    adim_kutu.insert(0, "1000")
    adim_kutu.pack(side="left", padx=6)
    btn_egit = ttk.Button(ust, text="Eğit")
    btn_bitir = ttk.Button(ust, text="Bitir", state="disabled")
    btn_konus = ttk.Button(ust, text="Konuşma")
    for b in (btn_egit, btn_bitir, btn_konus):
        b.pack(side="left", padx=4)
    durum = ttk.Label(kok, text="", padding=(10, 0))
    durum.pack(fill="x")
    gunluk = ScrolledText(kok, state="disabled", font=("monospace", 10))
    gunluk.pack(fill="both", expand=True, padx=10, pady=10)

    def yaz_log(s):
        kuyruk.put(("log", s))

    try:
        motor = Motor(yaz_log)
    except Exception as e:
        motor = None
        yaz_log(f"HATA: {e}")

    def log_goster(s):
        gunluk.configure(state="normal")
        gunluk.insert("end", s + "\n")
        gunluk.see("end")
        gunluk.configure(state="disabled")

    def bitti():
        kuyruk.put(("bitti", ""))

    def egit_bas():
        if not motor or motor.egitiyor:
            return
        try:
            n = int(adim_kutu.get())
            assert n > 0
        except Exception:
            log_goster("Adım sayısı pozitif bir tam sayı olmalı.")
            return
        btn_egit.configure(state="disabled"); btn_konus.configure(state="disabled"); btn_bitir.configure(state="normal")
        threading.Thread(target=motor.egit, args=(n, bitti), daemon=True).start()

    def bitir():
        if motor and motor.egitiyor:
            motor.dur = True
            log_goster("Bitiriliyor, mevcut adım tamamlanınca kaydedilecek...")

    def konusma():
        if not motor or motor.egitiyor:
            log_goster("Önce eğitimi bitir (Bitir düğmesi).")
            return
        pen = tk.Toplevel(kok)
        pen.title("Troy ile konuşma")
        pen.geometry("700x520")
        satir = ttk.Frame(pen, padding=8)
        satir.pack(fill="x")
        tur = ttk.Combobox(satir, values=["turkce", "python", "html", "css", "javascript"], width=11, state="readonly")
        tur.set("turkce")
        tur.pack(side="left")
        giris = ttk.Entry(satir)
        giris.pack(side="left", fill="x", expand=True, padx=6)
        sic = ttk.Combobox(satir, values=["Sakin", "Normal", "Çılgın"], width=7, state="readonly")
        sic.set("Normal")
        sic.pack(side="left", padx=4)
        gonder = ttk.Button(satir, text="Gönder")
        gonder.pack(side="left")
        cikti = ScrolledText(pen, font=("monospace", 10), wrap="word")
        cikti.pack(fill="both", expand=True, padx=8, pady=8)
        cikti.insert("end", "Bir başlangıç yaz, Troy devam ettirsin. (Örnek: tür python, başlangıç: def topla)\n"
                            "Not: Troy soru-cevap bilmiyor, yazdığın yazıyı devam ettiriyor.\n\n")

        def goster(s):
            kuyruk.put(("sohbet", (cikti, s)))

        def calis(t, b, c):
            motor.yaz(t, b, c, ilerle=goster)
            kuyruk.put(("sohbet_bitti", gonder))

        def yolla(_=None):
            if str(gonder["state"]) == "disabled":
                return
            b = giris.get()
            gonder.configure(state="disabled")
            cikti.insert("end", f"\n--- [{tur.get()}] {b}\n")
            cikti.mark_set("baslangic", "end-1c")
            cikti.mark_gravity("baslangic", "left")
            c = {"Sakin": 0.5, "Normal": 0.7, "Çılgın": 1.0}[sic.get()]
            threading.Thread(target=calis, args=(tur.get(), b, c), daemon=True).start()

        gonder.configure(command=yolla)
        giris.bind("<Return>", yolla)
        giris.focus()

    def kontrol():
        try:
            while True:
                tur, v = kuyruk.get_nowait()
                try:
                    if tur == "log":
                        log_goster(v)
                    elif tur == "bitti":
                        btn_egit.configure(state="normal"); btn_konus.configure(state="normal"); btn_bitir.configure(state="disabled")
                    elif tur == "sohbet":
                        pencere_metni, s = v
                        pencere_metni.delete("baslangic", "end-1c")
                        pencere_metni.insert("end", s)
                        pencere_metni.see("end")
                    elif tur == "sohbet_bitti":
                        v.configure(state="normal")
                except tk.TclError:
                    pass  # pencere kapatılmış
        except queue.Empty:
            pass
        if motor:
            durum.configure(text=f"Beyin: {motor.adim}. adım" + ("  |  eğitiliyor..." if motor.egitiyor else ""))
        kok.after(100, kontrol)

    def kapat():
        if motor and motor.egitiyor:
            motor.dur = True
            durum.configure(text="Beyin kaydediliyor, pencere birazdan kapanacak...")
            kok.after(500, kapat)
        else:
            kok.destroy()

    kok.protocol("WM_DELETE_WINDOW", kapat)
    btn_egit.configure(command=egit_bas)
    btn_bitir.configure(command=bitir)
    btn_konus.configure(command=konusma)
    kontrol()
    kok.mainloop()


if __name__ == "__main__":
    arayuz()
