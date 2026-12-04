"""KALİTE KAPISI (yayından önce zorunlu). Geçmezse çıkış kodu 1 -> video YAYINLANMAZ.
Kullanım:
  python kalite_kapisi.py video.mp4 [--tur uzun|shorts] [--puanlar puanlar.tsv] [--metin metin.txt]
                          [--baslik "..."] [--aciklama aciklama.txt] [--json cikti.json]
Kontroller (hepsi kod, kulak/göz yerine):
  1) süre: uzun 240-360 sn, shorts 20-55 sn
  2) siyah kare yok (ffmpeg blackdetect), 2 sn'den uzun sessiz boşluk yok (silencedetect -45 dB)
  3) ilk 3 sn'de karakter ekranda (Fıstık turuncusu piksel oranı, 0.5/1.5/2.9 sn kareleri)
  4) HAREKET PUANI: 6 fps'te ardışık kare farkı. Ağız/nefes küçük farktır (eşik altı).
     - durağan saniye: içindeki en büyük fark eşik altında olan saniye; 3 sn'den uzun durağan blok = HATA
     - 10 sn'deki hareket sayısı: eşiği yukarı kesen olay sayısı / süre * 10; hedef atolye/marka.md (5-7)
  5) ses-görüntü senkronu: ses ve görüntü akışlarının başlangıç ve süre farkı <= 1 kare
  6) DNSMOS: puanlar.tsv'deki her replik p808 >= 3.3 (sütunlar: kisi, puan, metin)
  7) yasak liste: başlık/açıklamada emoji yok, 'abone ol' yok; görüntüde neon (aşırı doygun+parlak) piksel oranı < %0.5
"""
import argparse, json, re, subprocess, sys
import numpy as np

PIKSEL_ESIK = 40        # 160x90 gri karede piksel değişti sayılır (0-255); 40: 3D nefes/ağız/süzülme ~0.006 altında kalır
HAREKET_ESIK = 0.012    # değişen alan oranı; ağız/nefes/göz/yaprak ~0.003-0.006 (Bölüm 2 ölçümü), jest/zıplama ~0.02-0.04
DURAGAN_MAX = 3.0       # sn
HEDEF_10SN = (5.0, 7.0)  # atolye/marka.md SAYIYLA ÇITA
DNSMOS_MIN = 3.3

def ff(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True).stderr

def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,start_time,duration,r_frame_rate,width,height",
                          "-show_entries", "format=duration", "-of", "json", path], capture_output=True, text=True).stdout
    return json.loads(out)

def kareler(path, fps=6, w=160, h=90):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)

def hareket_olc(fr, fps=6):
    g = fr.astype(np.float32).mean(-1)
    d = (np.abs(np.diff(g, axis=0)) > PIKSEL_ESIK).mean((1, 2))   # kare i -> i+1 değişen alan oranı
    n_sn = len(fr) // fps
    sn_max = np.array([d[i * fps:(i + 1) * fps].max() if len(d[i * fps:(i + 1) * fps]) else 0 for i in range(n_sn)])
    duragan = sn_max < HAREKET_ESIK
    bloklar, bas = [], None
    for i, s in enumerate(list(duragan) + [False]):
        if s and bas is None: bas = i
        if not s and bas is not None:
            if i - bas > DURAGAN_MAX: bloklar.append((bas, i))
            bas = None
    ust = d >= HAREKET_ESIK
    olay, son = 0, -99
    for i in range(len(ust)):   # yükselen kenar = bir hareket; 0,5 sn içinde tekrar sayılmaz
        if ust[i] and (i == 0 or not ust[i - 1]) and i - son >= fps // 2:
            olay += 1; son = i
    sure = len(fr) / fps
    return dict(duragan_saniye=int(duragan.sum()), uzun_duragan_bloklar=bloklar,
                hareket_10sn=round(olay / max(sure, 1e-9) * 10, 2), olay=olay)

def karakter_var(rgb):
    a = rgb.astype(np.int16); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    turuncu = (r > 200) & (g > 120) & (g < 200) & (b < 120) & (r - b > 110)
    return float(turuncu.mean())

def neon_orani(fr):
    a = fr.astype(np.float32) / 255; mx = a.max(-1); mn = a.min(-1)
    sat = (mx - mn) / (mx + 1e-6)
    return float(((sat > 0.92) & (mx > 0.97)).mean())

EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⬆↔-⇿]")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--tur", default="uzun"); ap.add_argument("--puanlar")
    ap.add_argument("--baslik", default=""); ap.add_argument("--aciklama"); ap.add_argument("--json")
    a = ap.parse_args()
    sonuc, hatalar = {}, []
    p = probe(a.video); sure = float(p["format"]["duration"]); sonuc["sure_sn"] = round(sure, 2)
    lo, hi = (240, 360) if a.tur == "uzun" else (20, 55)
    if not lo <= sure <= hi: hatalar.append(f"süre {sure:.1f} sn, hedef {lo}-{hi}")
    log = ff(["-i", a.video, "-vf", "blackdetect=d=0.1:pic_th=0.95", "-af", "silencedetect=n=-45dB:d=2", "-f", "null", "-"])
    siyah = re.findall(r"black_start:([\d.]+)", log); sessiz = re.findall(r"silence_start: ([\d.]+)", log)
    sonuc["siyah"] = siyah; sonuc["sessiz_bosluk"] = sessiz
    if siyah: hatalar.append(f"siyah kare: {siyah[:5]}")
    if sessiz: hatalar.append(f"2 sn+ sessiz boşluk: {sessiz[:5]}")
    fr = kareler(a.video)
    ilk = [karakter_var(fr[min(int(t * 6), len(fr) - 1)]) for t in (0.5, 1.5, 2.9)]
    sonuc["ilk3sn_karakter_orani"] = [round(x, 4) for x in ilk]
    if min(ilk) < 0.005: hatalar.append(f"ilk 3 sn'de karakter görünmüyor ({ilk})")
    h = hareket_olc(fr); sonuc.update(h)
    if h["uzun_duragan_bloklar"]: hatalar.append(f"3 sn+ durağan bloklar: {h['uzun_duragan_bloklar'][:8]}")
    if not HEDEF_10SN[0] <= h["hareket_10sn"] <= HEDEF_10SN[1] + 1.0:
        hatalar.append(f"hareket yoğunluğu {h['hareket_10sn']}/10 sn, hedef {HEDEF_10SN[0]}-{HEDEF_10SN[1]}")
    neon = neon_orani(fr[::6]); sonuc["neon_orani"] = round(neon, 5)
    if neon > 0.005: hatalar.append(f"neon piksel oranı {neon:.4f}")
    st = {s["codec_type"]: s for s in p["streams"]}
    if "audio" in st and "video" in st:
        fps = eval(st["video"]["r_frame_rate"]); kare = 1 / fps
        bas_fark = abs(float(st["audio"].get("start_time", 0)) - float(st["video"].get("start_time", 0)))
        sure_fark = abs(float(st["audio"].get("duration", sure)) - float(st["video"].get("duration", sure)))
        sonuc["senkron"] = dict(baslangic_fark=round(bas_fark, 4), sure_fark=round(sure_fark, 4), kare=round(kare, 4))
        if bas_fark > kare: hatalar.append(f"ses-görüntü başlangıç kayması {bas_fark:.3f} sn")
        if sure_fark > 2 * kare: hatalar.append(f"ses-görüntü süre farkı {sure_fark:.3f} sn")
    else:
        hatalar.append("ses veya görüntü akışı yok")
    if a.puanlar:
        rows = [l.rstrip("\n").split("\t") for l in open(a.puanlar, encoding="utf-8") if l.strip()]
        pu = [float(r[1]) for r in rows]; sonuc["dnsmos_ort"] = round(float(np.mean(pu)), 3); sonuc["dnsmos_min"] = min(pu)
        kotu = [r for r in rows if float(r[1]) < DNSMOS_MIN]
        if kotu: hatalar.append(f"DNSMOS < {DNSMOS_MIN}: {len(kotu)} replik, ör. {kotu[0]}")
    else:
        hatalar.append("DNSMOS puan dosyası verilmedi")
    metin = a.baslik + "\n" + (open(a.aciklama, encoding="utf-8").read() if a.aciklama else "")
    if EMOJI.search(metin): hatalar.append("başlık/açıklamada emoji var")
    if re.search(r"abone ol", metin, re.I): hatalar.append("'abone ol' çağrısı var")
    if a.baslik and len(a.baslik) >= 60: hatalar.append(f"başlık {len(a.baslik)} karakter (60 altı olmalı)")
    sonuc["hatalar"] = hatalar; sonuc["gecti"] = not hatalar
    print(json.dumps(sonuc, ensure_ascii=False, indent=1))
    if a.json: json.dump(sonuc, open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(0 if not hatalar else 1)

if __name__ == "__main__":
    main()
