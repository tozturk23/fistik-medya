"""birlestir.py'nin gelişmiş hali (04.12.2026): sprite + arka plan + ses -> mp4, ARTI
  (a) HAREKET: her replik başında yavaş kamera hareketi (konuşana doğru yakınlaşma/kayma, ease-in-out 1,2 sn),
      Fıstık konuşmaya başlarken zıplar, Bulut süzülür; 1,9 sn hareketsizlikte kendiliğinden küçük
      kamera kayması eklenir (kalite_kapisi.py'deki 3 sn durağan blok kuralını karşılamak için).
  (b) KAVRAM POP: replik seçeneği {"pop": {"sekil": "daire|kare|ucgen|nokta", "renk": "#HEX", "adet": n}}
      -> büyük sembol ölçek 0 -> 1,1 -> 1 (0,3 sn) ile belirir, replik bitince 0,25 sn'de söner. Yazı değil sembol.
Senaryo json: {"arkaplan": png, "cikti": mp4, "senaryo": [[kim, wav, {secenekler}], ...]}
DİKEY (11.12.2026): json'da "dikey": true -> 9:16 (1080x1920) AYRI SAHNE KURULUMU (16:9 kırpma değil):
  Bulut üstte ortada, POP sembolü ortada, Fıstık altta ortada, sprite'lar 1,25 ölçek; arka plan dikey kadraja yeniden
  yerleştirilir; kamera konuşana dikey eksende yaklaşır. Shorts için.
Seçenekler: bulut_renk [r,g,b] (0-1), fistik_poz "salla", pop {...}, bekle (sn, cevap için sessiz bekleme)."""
import json, math, random, subprocess, sys, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FPS, W, H = 24, 1280, 720
DIKEY = False
def duzen():
    """Karakter/sembol yerleşimi. Yatay: eski düzen (değişmedi). Dikey: Shorts için yeniden kurulmuş kadraj."""
    if not DIKEY:
        return dict(olcek=0.95, bulut=(600, -60), fistik_x=120, fistik_alt=40, golge=(285, 528, 475, 570),
                    pop_yer=(0.5, 0.40), cam_f=(1.10, 0.36, 0.55), cam_b=(1.06, 0.62, 0.55), cikis="1920:1080")
    return dict(olcek=1.25, bulut=(-89, -150), fistik_x=28, fistik_alt=100, golge=(250, 1160, 470, 1200),
                pop_yer=(0.5, 0.50), cam_f=(1.08, 0.5, 0.64), cam_b=(1.06, 0.5, 0.36), cikis="1080:1920")
SPR = os.environ.get("SPRITE_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sprite"))
random.seed(7)

def wav_frames(path):
    with wave.open(path) as w:
        sr, n = w.getframerate(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() > 1: a = a.reshape(-1, w.getnchannels()).mean(1)
    hop = sr // FPS
    rms = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) if len(a[i:i + hop]) else 0 for i in range(0, len(a), hop)])
    return rms / (rms.max() + 1e-9)

def mouth_level(v): return 0 if v < 0.12 else (1 if v < 0.45 else 2)

cache = {}
def spr(name, scale=None):
    scale = scale or duzen()["olcek"]
    k = (name, scale)
    if k not in cache:
        im = Image.open(f"{SPR}/{name}.png").convert("RGBA")
        cache[k] = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    return cache[k]

tcache = {}
def tint(im, rgb):
    if max(abs(x - 1) for x in rgb) < 0.01: return im
    key = (id(im), tuple(round(x, 2) for x in rgb))
    if key not in tcache:
        a = np.asarray(im).astype(np.float32)
        lum = a[..., :3].mean(-1, keepdims=True) / 255.0
        col = np.array(rgb, np.float32)[None, None, :] * 255.0
        w = np.clip((lum - 0.55) / 0.35, 0, 1)
        a[..., :3] = a[..., :3] * (1 - w) + (col * (0.55 + 0.45 * lum)) * w
        tcache[key] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return tcache[key]

def hex2rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

scache = {}
def sembol(sekil, renk, adet=1, boy=230):
    """Düz renkli, koyu kenarlı, yumuşak gölgeli sembol (parlama/neon yok)."""
    key = (sekil, renk, adet, boy)
    if key in scache: return scache[key]
    c = hex2rgb(renk); kenar = tuple(int(x * 0.62) for x in c)
    n = max(1, adet); hucre = boy if n == 1 else int(boy * 0.62)
    Wc = hucre * n + 30 * (n - 1) + 40; Hc = hucre + 40
    im = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(n):
        x0 = 20 + i * (hucre + 30); y0 = 14; x1 = x0 + hucre; y1 = y0 + hucre
        if sekil == "kare": d.rounded_rectangle((x0, y0, x1, y1), radius=hucre // 10, fill=c, outline=kenar, width=8)
        elif sekil == "ucgen": d.polygon([(x0 + hucre / 2, y0), (x1, y1), (x0, y1)], fill=c, outline=kenar, width=8)
        else: d.ellipse((x0, y0, x1, y1), fill=c, outline=kenar, width=8)
    golge = Image.new("RGBA", im.size, (0, 0, 0, 0)); golge.putalpha(im.getchannel("A").point(lambda v: int(v * 0.25)))
    golge = golge.filter(ImageFilter.GaussianBlur(8)); out = Image.new("RGBA", (Wc + 10, Hc + 12), (0, 0, 0, 0))
    out.alpha_composite(golge, (8, 12)); out.alpha_composite(im, (0, 0)); scache[key] = out
    return out

def pop_olcek(t, sure):
    """0 -> 1,1 (0,2 sn) -> 1 (0,1 sn); sonda 0,25 sn'de 1 -> 0."""
    if t < 0: return 0
    if t < 0.2: s = 1.1 * math.sin(t / 0.2 * math.pi / 2)
    elif t < 0.3: s = 1.1 - 0.1 * (t - 0.2) / 0.1
    else: s = 1.0
    kalan = sure - t
    if kalan < 0.25: s *= max(0, kalan / 0.25)
    return s

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def build(senaryo, bg_path, out_mp4, sessizlik=0.35, tmp="/tmp/claude-0/b2"):
    os.makedirs(tmp, exist_ok=True)
    rms_all, who_all, opt_all, satir_bas, seg = [], [], [], [], []
    for item in senaryo:
        kim, wav = item[0], item[1]; opt = item[2] if len(item) > 2 else {}
        rms = wav_frames(wav); pad = int((sessizlik + opt.get("bekle", 0)) * FPS)
        satir_bas.append((len(rms_all), len(rms) + pad, kim, opt))
        rms_all += list(rms) + [0] * pad; who_all += [kim] * len(rms) + [None] * pad
        opt_all += [opt] * (len(rms) + pad); seg.append((wav, sessizlik + opt.get("bekle", 0)))
    n = len(rms_all)
    # Bulut rengi
    renk, c, cur = [], (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)
    for i in range(n):
        if "bulut_renk" in opt_all[i]: cur = tuple(opt_all[i]["bulut_renk"])
        c = tuple(c[k] + (cur[k] - c[k]) * 0.12 for k in range(3)); renk.append(c)
    # KAMERA planı: her satır başında konuşana doğru hedef (zoom, merkez x); uzun durgunlukta küçük kayma
    D = duzen()
    hedefler = []  # (kare, zoom, cx, cy)
    son = -999
    for (b, L, kim, opt) in satir_bas:
        z, cx, cy0 = D["cam_f"] if kim == "fistik" else D["cam_b"]
        if opt.get("pop"): z, cx, cy0 = 1.0, 0.5, 0.5
        hedefler.append((b, z, cx, cy0)); son = b
        f = b + int(1.9 * FPS)
        while f < b + L - int(0.8 * FPS):
            hedefler.append((f, 1.03 + 0.04 * random.random(), 0.45 + 0.1 * random.random(), 0.52)); f += int(1.9 * FPS)
    hedefler.sort()
    cam = []; z0, x0, y0 = 1.0, 0.5, 0.5; hi = 0; bas_k = 0; onceki = (1.0, 0.5, 0.5); hedef = (1.0, 0.5, 0.5)
    for i in range(n):
        while hi < len(hedefler) and hedefler[hi][0] <= i:
            onceki = cam[-1] if cam else (1.0, 0.5, 0.5); hedef = hedefler[hi][1:]; bas_k = hedefler[hi][0]; hi += 1
        e = ease((i - bas_k) / (1.2 * FPS))
        cam.append(tuple(onceki[k] + (hedef[k] - onceki[k]) * e for k in range(3)))
    bg0 = Image.open(bg_path).convert("RGBA")
    if DIKEY:  # arka planı dikey kadraja yeniden yerleştir (boyu doldur, ortadan al)
        k = H / bg0.height; bg0 = bg0.resize((int(bg0.width * k), H), Image.LANCZOS)
        l = (bg0.width - W) // 2; bg = bg0.crop((l, 0, l + W, H))
    else:
        bg = bg0.resize((W, H))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(gl)
    d.ellipse(D["golge"], fill=(30, 60, 20, 120)); bg.alpha_composite(gl.filter(ImageFilter.GaussianBlur(12)))
    blink = {"fistik": set(), "bulut": set()}
    for kim in blink:
        f = random.randint(20, 60)
        while f < n: blink[kim] |= {f, f + 1, f + 2}; f += random.randint(55, 110)
    zipla = [b for (b, L, kim, opt) in satir_bas if kim == "fistik"]
    bulut_bas = [b for (b, L, kim, opt) in satir_bas if kim == "bulut"]
    pops = [(b, L, opt["pop"]) for (b, L, kim, opt) in satir_bas if opt.get("pop")]
    vtmp = f"{tmp}/_video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-vf", f"scale={D['cikis']}:flags=lanczos", "-c:v", "libx264",
                           "-pix_fmt", "yuv420p", "-crf", "21", "-preset", "medium", vtmp], stdin=subprocess.PIPE)
    for i in range(n):
        fr = bg.copy(); t = i % 12
        # Bulut: süzülme + konuşma başında yumuşak yana salınım
        ag = mouth_level(rms_all[i]) if who_all[i] == "bulut" else 0
        im = tint(spr(f"bulut_nefes{t:02d}_a{ag}_g{1 if i in blink['bulut'] else 0}"), renk[i])
        sal = next((math.sin((i - b) / (0.9 * FPS) * math.pi) for b in bulut_bas if 0 <= i - b < 0.9 * FPS), 0)
        fr.alpha_composite(im, (D["bulut"][0] + int(28 * sal), int(D["bulut"][1] + 12 * math.sin(i / FPS * 2.4))))
        # Fıstık: konuşmaya başlarken 0,5 sn'lik zıplama
        ag = mouth_level(rms_all[i]) if who_all[i] == "fistik" else 0
        hop = next((i - b for b in zipla if 0 <= i - b < 12), None)
        name = (f"fistik_salla{t:02d}_a{ag}" if opt_all[i].get("fistik_poz") == "salla"
                else f"fistik_nefes{t:02d}_a{ag}_g{1 if i in blink['fistik'] else 0}")
        im = spr(name); dy = int(34 * math.sin(hop / 12 * math.pi)) if hop is not None else 0
        fr.alpha_composite(im, (D["fistik_x"], H - im.height + D["fistik_alt"] - dy))
        # POP sembol
        for (b, L, p) in pops:
            s = pop_olcek((i - b) / FPS, L / FPS)
            if s > 0.01:
                sm = sembol(p.get("sekil", "daire"), p.get("renk", "#F2C14E"), p.get("adet", 1))
                sw, sh = max(1, int(sm.width * s)), max(1, int(sm.height * s))
                sm2 = sm.resize((sw, sh), Image.LANCZOS)
                cx, cy = p.get("yer", D["pop_yer"]); fr.alpha_composite(sm2, (int(W * cx - sw / 2), int(H * cy - sh / 2)))
        # kamera
        z, cx, cy = cam[i]
        if abs(z - 1) > 1e-3:
            cw, ch = W / z, H / z
            l = min(max(cx * W - cw / 2, 0), W - cw); u = min(max(cy * H - ch / 2, 0), H - ch)
            fr = fr.resize((W, H), Image.BICUBIC, box=(l, u, l + cw, u + ch))
        ff.stdin.write(fr.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    inputs, filt = [], []
    for j, (wav, s) in enumerate(seg):
        inputs += ["-i", wav]; filt.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=mono,apad=pad_dur={s}[a{j}]")
    filt.append("".join(f"[a{j}]" for j in range(len(seg))) + f"concat=n={len(seg)}:v=0:a=1[out]")
    atmp = f"{tmp}/_audio.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]", atmp], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vtmp, "-i", atmp, "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", out_mp4], check=True)

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    if cfg.get("dikey"): DIKEY = True; W, H = 720, 1280
    build([tuple(x) for x in cfg["senaryo"]], cfg["arkaplan"], cfg["cikti"])
