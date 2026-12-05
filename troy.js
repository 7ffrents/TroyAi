// TroyAI: Bebek Troy'un tarayıcıda (ve Node'da) çalışan beyni.
// Hiçbir kütüphane gerekmez. beyin.bin + beyin.json dosyalarını okur.
(function (kok) {
  function erf(x) {
    // Abramowitz-Stegun 7.1.26 (hata ~1.5e-7)
    const s = x < 0 ? -1 : 1;
    x = Math.abs(x);
    const t = 1 / (1 + 0.3275911 * x);
    const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x);
    return s * y;
  }
  const gelu = (x) => 0.5 * x * (1 + erf(x / Math.SQRT2));

  class Troy {
    constructor(meta, agirlikBuffer) {
      this.meta = meta;
      this.harfler = Array.from(meta.harfler);
      this.h2i = new Map(this.harfler.map((h, i) => [h, i]));
      const { BLOK, KATMAN, KAFA, GENISLIK } = meta.ayarlar;
      this.BLOK = BLOK; this.KATMAN = KATMAN; this.KAFA = KAFA; this.C = GENISLIK;
      const tum = new Float32Array(agirlikBuffer);
      this.w = {};
      for (const t of meta.tensorler) {
        const n = t.sekil.reduce((a, b) => a * b, 1);
        this.w[t.ad] = tum.subarray(t.baslangic, t.baslangic + n);
      }
      this.V = this.harfler.length;
      this.sifirla();
    }

    sifirla() {
      this.pos = 0;
      this.K = []; this.Vv = [];
      for (let l = 0; l < this.KATMAN; l++) {
        this.K.push(new Float32Array(this.BLOK * this.C));
        this.Vv.push(new Float32Array(this.BLOK * this.C));
      }
    }

    static dogrusal(x, W, b, cikis, girdi, cikti) {
      for (let o = 0; o < cikti; o++) {
        let s = b[o];
        const ofs = o * girdi;
        for (let i = 0; i < girdi; i++) s += x[i] * W[ofs + i];
        cikis[o] = s;
      }
    }

    static katmanNorm(x, g, b, cikis) {
      const n = x.length;
      let m = 0; for (let i = 0; i < n; i++) m += x[i]; m /= n;
      let v = 0; for (let i = 0; i < n; i++) { const d = x[i] - m; v += d * d; } v /= n;
      const inv = 1 / Math.sqrt(v + 1e-5);
      for (let i = 0; i < n; i++) cikis[i] = (x[i] - m) * inv * g[i] + b[i];
    }

    // Bir harfi ileri taşır (önbellekli), son harf için logits döndürür.
    adim(id) {
      const C = this.C, H = this.KAFA, D = C / H, w = this.w, pos = this.pos;
      const x = new Float32Array(C);
      for (let i = 0; i < C; i++) x[i] = w["harf_gomme.weight"][id * C + i] + w["yer_gomme.weight"][pos * C + i];
      const n = new Float32Array(C), qkv = new Float32Array(3 * C), att = new Float32Array(C);
      const proj = new Float32Array(C), h1 = new Float32Array(4 * C), h2 = new Float32Array(C);
      const olc = 1 / Math.sqrt(D);
      for (let l = 0; l < this.KATMAN; l++) {
        const p = "bloklar." + l + ".";
        Troy.katmanNorm(x, w[p + "n1.weight"], w[p + "n1.bias"], n);
        Troy.dogrusal(n, w[p + "dikkat.qkv.weight"], w[p + "dikkat.qkv.bias"], qkv, C, 3 * C);
        const K = this.K[l], V = this.Vv[l];
        for (let i = 0; i < C; i++) { K[pos * C + i] = qkv[C + i]; V[pos * C + i] = qkv[2 * C + i]; }
        for (let h = 0; h < H; h++) {
          const sk = new Float32Array(pos + 1);
          let mx = -Infinity;
          for (let t = 0; t <= pos; t++) {
            let s = 0;
            for (let d = 0; d < D; d++) s += qkv[h * D + d] * K[t * C + h * D + d];
            s *= olc; sk[t] = s; if (s > mx) mx = s;
          }
          let top = 0;
          for (let t = 0; t <= pos; t++) { sk[t] = Math.exp(sk[t] - mx); top += sk[t]; }
          for (let d = 0; d < D; d++) {
            let s = 0;
            for (let t = 0; t <= pos; t++) s += sk[t] * V[t * C + h * D + d];
            att[h * D + d] = s / top;
          }
        }
        Troy.dogrusal(att, w[p + "dikkat.cikis.weight"], w[p + "dikkat.cikis.bias"], proj, C, C);
        for (let i = 0; i < C; i++) x[i] += proj[i];
        Troy.katmanNorm(x, w[p + "n2.weight"], w[p + "n2.bias"], n);
        Troy.dogrusal(n, w[p + "ag.0.weight"], w[p + "ag.0.bias"], h1, C, 4 * C);
        for (let i = 0; i < 4 * C; i++) h1[i] = gelu(h1[i]);
        Troy.dogrusal(h1, w[p + "ag.2.weight"], w[p + "ag.2.bias"], h2, 4 * C, C);
        for (let i = 0; i < C; i++) x[i] += h2[i];
      }
      Troy.katmanNorm(x, w["son_norm.weight"], w["son_norm.bias"], n);
      const logits = new Float32Array(this.V);
      Troy.dogrusal(n, w["kafa.weight"], w["kafa.bias"], logits, C, this.V);
      this.pos++;
      return logits;
    }

    // Son BLOK harfe bakarak sıfırdan hesaplar (Python'daki idx[:, -BLOK:] ile aynı).
    pencere(idler) {
      this.sifirla();
      const son = idler.slice(-this.BLOK);
      let lg;
      for (const id of son) lg = this.adim(id);
      return lg;
    }

    kodla(metin) {
      const r = [];
      for (const h of metin) if (this.h2i.has(h)) r.push(this.h2i.get(h));
      return r;
    }

    // Harf harf üretir (generator). Sayfa bunu yazı yazma efekti için kullanır.
    // Pencere dolunca son (BLOK-32) harften yeniden başlar, böylece uzun metinde hızlı kalır.
    *akis(baslangic, { enFazla = 200, sicaklik = 0.7, dur = null, rastgele = Math.random } = {}) {
      const idler = this.kodla(baslangic);
      for (let k = 0; k < enFazla; k++) {
        let lg;
        if (k === 0) lg = this.pencere(idler);
        else if (this.pos < this.BLOK) lg = this.adim(idler[idler.length - 1]);
        else lg = this.pencere(idler.slice(-(this.BLOK - 32)));
        let mx = -Infinity;
        for (let i = 0; i < lg.length; i++) if (lg[i] > mx) mx = lg[i];
        const p = new Float64Array(lg.length);
        let top = 0;
        for (let i = 0; i < lg.length; i++) { p[i] = Math.exp((lg[i] - mx) / sicaklik); top += p[i]; }
        let r = rastgele() * top, secilen = lg.length - 1;
        for (let i = 0; i < lg.length; i++) { r -= p[i]; if (r <= 0) { secilen = i; break; } }
        const harf = this.harfler[secilen];
        if (dur && harf === dur) return;
        idler.push(secilen);
        yield harf;
      }
    }

    uret(baslangic, secenek = {}) {
      let cikti = "";
      for (const h of this.akis(baslangic, secenek)) cikti += h;
      return cikti;
    }
  }

  kok.Troy = Troy;
  if (typeof module !== "undefined") module.exports = { Troy };
})(typeof window !== "undefined" ? window : globalThis);
