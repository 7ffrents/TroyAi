// TroyAI Kodcu Troy (Seviye 5): tarayıcıda / Node'da çalışan beyin. Kütüphane gerekmez.
(function (kok) {
  function erf(x) {
    const s = x < 0 ? -1 : 1; x = Math.abs(x);
    const t = 1 / (1 + 0.3275911 * x);
    const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x);
    return s * y;
  }
  const gelu = (x) => 0.5 * x * (1 + erf(x / Math.SQRT2));

  // ---- fp16 -> fp32
  function fp16Coz(u16) {
    const out = new Float32Array(u16.length);
    for (let i = 0; i < u16.length; i++) {
      const h = u16[i], s = (h & 0x8000) ? -1 : 1, e = (h >> 10) & 0x1f, f = h & 0x3ff;
      out[i] = e === 0 ? s * Math.pow(2, -14) * (f / 1024) : e === 31 ? (f ? NaN : s * Infinity) : s * Math.pow(2, e - 15) * (1 + f / 1024);
    }
    return out;
  }
  function b64Bayt(b64) {
    if (typeof Buffer !== "undefined") return new Uint8Array(Buffer.from(b64, "base64"));
    const bin = atob(b64), n = bin.length, u = new Uint8Array(n);
    for (let i = 0; i < n; i++) u[i] = bin.charCodeAt(i);
    return u;
  }

  // ---- ByteLevel BPE
  class Belirtec {
    constructor(tk) {
      this.vocab = tk.vocab;
      this.v2i = new Map(tk.vocab.map((s, i) => [s, i]));
      this.rank = new Map(tk.merges.map((m, i) => [m[0] + " " + m[1], i]));
      this.son = tk.son;
      // GPT-2 bayt <-> unicode eşlemesi
      const bs = [];
      for (let i = 33; i <= 126; i++) bs.push(i);
      for (let i = 161; i <= 172; i++) bs.push(i);
      for (let i = 174; i <= 255; i++) bs.push(i);
      const cs = bs.slice(); let n = 0;
      for (let b = 0; b < 256; b++) if (!bs.includes(b)) { bs.push(b); cs.push(256 + n); n++; }
      this.b2u = new Array(256); this.u2b = new Map();
      bs.forEach((b, i) => { const ch = String.fromCodePoint(cs[i]); this.b2u[b] = ch; this.u2b.set(ch, b); });
      this.re = /'s|'t|'re|'ve|'m|'ll|'d| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+/gu;
      this.onbellek = new Map();
      this.enc = new TextEncoder();
      this.dec = new TextDecoder("utf-8");
    }
    bpe(kelime) {
      if (this.onbellek.has(kelime)) return this.onbellek.get(kelime);
      let p = Array.from(kelime);
      while (p.length > 1) {
        let en = Infinity, k = -1;
        for (let i = 0; i < p.length - 1; i++) {
          const r = this.rank.get(p[i] + " " + p[i + 1]);
          if (r !== undefined && r < en) { en = r; k = i; }
        }
        if (k < 0) break;
        p.splice(k, 2, p[k] + p[k + 1]);
      }
      const ids = p.map((s) => this.v2i.get(s));
      this.onbellek.set(kelime, ids);
      return ids;
    }
    encode(metin) {
      const ids = [];
      for (const m of metin.matchAll(this.re)) {
        const bay = this.enc.encode(m[0]);
        let s = ""; for (const b of bay) s += this.b2u[b];
        for (const i of this.bpe(s)) ids.push(i);
      }
      return ids;
    }
    decode(ids) {
      const bay = [];
      for (const id of ids) {
        if (id === this.son) continue;
        for (const ch of this.vocab[id]) bay.push(this.u2b.get(ch));
      }
      return this.dec.decode(new Uint8Array(bay));
    }
  }

  // ---- model
  class Troy {
    constructor(meta, agirlikB64) {
      const { BLOK, KATMAN, KAFA, GENISLIK } = meta.ayar;
      this.BLOK = BLOK; this.KATMAN = KATMAN; this.KAFA = KAFA; this.C = GENISLIK;
      this.adimSayisi = meta.adim;
      const u8 = b64Bayt(agirlikB64);
      const u16 = new Uint16Array(u8.buffer, u8.byteOffset, u8.byteLength >> 1);
      const tum = fp16Coz(u16);
      this.w = {};
      for (const [ad, sekil, ofs] of meta.tensorler) {
        const n = sekil.reduce((a, b) => a * b, 1);
        this.w[ad] = tum.subarray(ofs, ofs + n);
      }
      this.tok = new Belirtec(meta.tok);
      this.V = meta.tok.vocab.length;
      this.sifirla();
    }
    sifirla() {
      this.pos = 0; this.K = []; this.Vv = [];
      for (let l = 0; l < this.KATMAN; l++) {
        this.K.push(new Float32Array(this.BLOK * this.C));
        this.Vv.push(new Float32Array(this.BLOK * this.C));
      }
    }
    static dogrusal(x, W, b, cikis, girdi, cikti) {
      for (let o = 0; o < cikti; o++) {
        let s = b ? b[o] : 0; const ofs = o * girdi;
        for (let i = 0; i < girdi; i++) s += x[i] * W[ofs + i];
        cikis[o] = s;
      }
    }
    static katmanNorm(x, g, b, cikis) {
      const n = x.length; let m = 0;
      for (let i = 0; i < n; i++) m += x[i]; m /= n;
      let v = 0; for (let i = 0; i < n; i++) { const d = x[i] - m; v += d * d; } v /= n;
      const inv = 1 / Math.sqrt(v + 1e-5);
      for (let i = 0; i < n; i++) cikis[i] = (x[i] - m) * inv * g[i] + b[i];
    }
    // Bir parçayı ileri taşır (KV önbellekli). tamLogit=false ise logits hesaplanmaz.
    adim(id, tamLogit) {
      const C = this.C, H = this.KAFA, D = C / H, w = this.w, pos = this.pos;
      const x = new Float32Array(C), E = w["parca_gomme.weight"], P = w["yer_gomme.weight"];
      for (let i = 0; i < C; i++) x[i] = E[id * C + i] + P[pos * C + i];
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
          const sk = new Float32Array(pos + 1); let mx = -Infinity;
          for (let t = 0; t <= pos; t++) {
            let s = 0; for (let d = 0; d < D; d++) s += qkv[h * D + d] * K[t * C + h * D + d];
            s *= olc; sk[t] = s; if (s > mx) mx = s;
          }
          let top = 0;
          for (let t = 0; t <= pos; t++) { sk[t] = Math.exp(sk[t] - mx); top += sk[t]; }
          for (let d = 0; d < D; d++) {
            let s = 0; for (let t = 0; t <= pos; t++) s += sk[t] * V[t * C + h * D + d];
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
      this.pos++;
      if (!tamLogit) return null;
      Troy.katmanNorm(x, w["son_norm.weight"], w["son_norm.bias"], n);
      const logits = new Float32Array(this.V);
      Troy.dogrusal(n, E, null, logits, C, this.V);
      return logits;
    }
    // ids'i baştan işler, son parçanın logits'ini döndürür
    doldur(ids) {
      this.sifirla(); let lg = null;
      for (let i = 0; i < ids.length; i++) lg = this.adim(ids[i], i === ids.length - 1);
      return lg;
    }
    static ornekle(logits, sicaklik, rnd) {
      const k = 40, V = logits.length;
      const idx = Array.from({ length: V }, (_, i) => i);
      idx.sort((a, b) => logits[b] - logits[a]);
      const ust = idx.slice(0, k), mx = logits[ust[0]];
      const p = ust.map((i) => Math.exp((logits[i] - mx) / sicaklik));
      let top = 0; for (const v of p) top += v;
      let r = rnd() * top;
      for (let j = 0; j < k; j++) { r -= p[j]; if (r <= 0) return ust[j]; }
      return ust[0];
    }
    // Sohbet: gecmis = [[soru, cevap], ...]; ilerle(metin) her parçada çağrılır; asenkron (arayüz donmasın)
    async cevap(soru, sicaklik, gecmis, ilerle, durdur, rnd) {
      rnd = rnd || Math.random;
      const tok = this.tok, BLOK = this.BLOK;
      const turlar = (gecmis || []).slice(-2);
      let ids;
      for (;;) {
        const m = "### sohbet\n" + turlar.map(([s, c]) => `Soru: ${s}\nCevap: ${c}\n`).join("");
        ids = tok.encode(m + `Soru: ${soru.trim()}\nCevap:`);
        if (ids.length <= BLOK - 60 || !turlar.length) break;
        turlar.shift();
      }
      return this._uret(ids, sicaklik, 220, true, ilerle, durdur, rnd);
    }
    // Diğer türler (python, html...): başlangıçtan devam ettirir
    async yaz(tur, bas, sicaklik, ilerle, durdur, rnd) {
      const ids = this.tok.encode(`### ${tur}\n${bas}`);
      return this._uret(ids, sicaklik, 200, false, ilerle, durdur, rnd || Math.random);
    }
    async _uret(ids, sicaklik, enFazla, sohbet, ilerle, durdur, rnd) {
      const tok = this.tok, BLOK = this.BLOK;
      const n0 = ids.length; let tum = ids.slice(), cevap = "";
      if (tum.length > BLOK) tum = tum.slice(-BLOK);
      let lg = this.doldur(tum);
      for (let i = 0; i < enFazla; i++) {
        if (durdur && durdur()) break;
        const yeni = Troy.ornekle(lg, sicaklik, rnd);
        if (yeni === tok.son) break;
        ids.push(yeni); tum.push(yeni);
        const metin = tok.decode(ids.slice(n0));
        if (sohbet) {
          cevap = metin;
          const k = cevap.indexOf("\nSoru:");
          if (k >= 0) { cevap = cevap.slice(0, k); break; }
        } else cevap = metin;
        if (ilerle) ilerle(sohbet ? cevap.trim() : cevap);
        if (tum.length >= BLOK) { tum = tum.slice(-(BLOK - 64)); lg = this.doldur(tum); }
        else lg = this.adim(yeni, true);
        if (i % 4 === 3) await new Promise((r) => setTimeout(r, 0));
      }
      if (ilerle) ilerle(sohbet ? cevap.trim() : cevap);
      return sohbet ? cevap.trim() : cevap;
    }
  }

  const disa = { Troy, Belirtec };
  if (typeof module !== "undefined" && module.exports) module.exports = disa; else kok.TroyJS = disa;
})(typeof self !== "undefined" ? self : this);
