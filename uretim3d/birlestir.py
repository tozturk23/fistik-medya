"""Sprite kütüphanesi + arka plan + ses -> video. Render yok, sadece birleştirme (hızlı).
Senaryo: [(konusan, wav_yolu), ...]. Konuşanın ağzı ses şiddetine göre açılır,
konuşmayan dinler; ikisi de nefes alır, rastgele göz kırpar. Fıstık cümle başında zıplayabilir."""
import json, math, random, subprocess, sys, wave
import numpy as np
from PIL import Image

FPS, W, H = 24, 1280, 720
SPR = "/home/claude/blender/sprite"
random.seed(7)

def wav_frames(path):
    with wave.open(path) as w:
        sr, n = w.getframerate(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() > 1:
            a = a.reshape(-1, w.getnchannels()).mean(1)
    hop = sr // FPS
    rms = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) if len(a[i:i + hop]) else 0 for i in range(0, len(a), hop)])
    return rms / (rms.max() + 1e-9), sr

def mouth_level(v):
    return 0 if v < 0.12 else (1 if v < 0.45 else 2)

cache = {}
def spr(name, scale):
    k = (name, scale)
    if k not in cache:
        im = Image.open(f"{SPR}/{name}.png").convert("RGBA")
        cache[k] = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    return cache[k]

tcache = {}
def tint(im, rgb):
    key = (id(im), tuple(round(x, 2) for x in rgb))
    if rgb == (1.0, 1.0, 1.0) or max(abs(x - 1) for x in rgb) < 0.01:
        return im
    if key not in tcache:
        a = np.asarray(im).astype(np.float32)
        lum = a[..., :3].mean(-1, keepdims=True) / 255.0
        col = np.array(rgb, np.float32)[None, None, :] * 255.0
        # açık tonlar renge döner, koyu (göz, ağız) korunur
        w = np.clip((lum - 0.55) / 0.35, 0, 1)
        a[..., :3] = a[..., :3] * (1 - w) + (col * (0.55 + 0.45 * lum)) * w
        tcache[key] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return tcache[key]

def build(senaryo, bg_path, out_mp4, sessizlik=0.35):
    # sesleri birleştir
    seg, rms_all, who_all, opt_all = [], [], [], []
    for item in senaryo:
        kim, wav = item[0], item[1]
        opt = item[2] if len(item) > 2 else {}
        rms, sr = wav_frames(wav)
        pad = int(sessizlik * FPS)
        rms_all += list(rms) + [0] * pad
        who_all += [kim] * len(rms) + [None] * pad
        opt_all += [opt] * (len(rms) + pad)
        seg.append((wav, sessizlik))
    n = len(rms_all)
    # Bulut rengi: her satırın "bulut_renk" seçeneği, 12 karede yumuşak geçiş
    hedef = [None] * n; cur = (1.0, 1.0, 1.0)
    for i in range(n):
        if "bulut_renk" in opt_all[i]:
            cur = tuple(opt_all[i]["bulut_renk"])
        hedef[i] = cur
    renk = []; c = (1.0, 1.0, 1.0)
    for i in range(n):
        c = tuple(c[k] + (hedef[i][k] - c[k]) * 0.12 for k in range(3)); renk.append(c)
    bg = Image.open(bg_path).convert("RGBA").resize((W, H))
    from PIL import ImageDraw, ImageFilter
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(gl)
    d.ellipse((285, 528, 475, 570), fill=(30, 60, 20, 120)); d.ellipse((790, 600, 1090, 650), fill=(30, 60, 20, 60))
    bg.alpha_composite(gl.filter(ImageFilter.GaussianBlur(12)))
    blink = {"fistik": set(), "bulut": set()}
    for kim in blink:
        f = random.randint(20, 60)
        while f < n:
            blink[kim] |= {f, f + 1, f + 2}
            f += random.randint(55, 110)
    # Fıstık her konuşma başında küçük zıplama
    hop_start = [i for i in range(n) if who_all[i] == "fistik" and (i == 0 or who_all[i - 1] != "fistik")]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "/tmp/_video.mp4"],
                          stdin=subprocess.PIPE)
    for i in range(n):
        fr = bg.copy()
        t = i % 12
        # Bulut
        ag = mouth_level(rms_all[i]) if who_all[i] == "bulut" else 0
        g = 1 if i in blink["bulut"] else 0
        im = tint(spr(f"bulut_nefes{t:02d}_a{ag}_g{g}", 0.95), renk[i])
        y = int(-60 + 12 * math.sin(i / FPS * 2.4))
        fr.alpha_composite(im, (600, y))
        # Fıstık
        ag = mouth_level(rms_all[i]) if who_all[i] == "fistik" else 0
        g = 1 if i in blink["fistik"] else 0
        hop = next((i - h for h in hop_start if 0 <= i - h < 12), None)
        if opt_all[i].get("fistik_poz") == "salla":
            name = f"fistik_salla{t:02d}_a{ag}"
        elif hop is not None and ag == 0:
            name = f"fistik_zipla{hop:02d}"
        else:
            name = f"fistik_nefes{t:02d}_a{ag}_g{g}"
        im = spr(name, 0.95)
        fr.alpha_composite(im, (120, H - im.height + 40))
        ff.stdin.write(fr.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    # ses: konuşmaları sessizlikle art arda ekle
    inputs, filt = [], []
    for j, (wav, s) in enumerate(seg):
        inputs += ["-i", wav]
        filt.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=mono,apad=pad_dur={s}[a{j}]")
    filt.append("".join(f"[a{j}]" for j in range(len(seg))) + f"concat=n={len(seg)}:v=0:a=1[out]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]", "/tmp/_audio.wav"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_video.mp4", "-i", "/tmp/_audio.wav", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", out_mp4], check=True)

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    build([tuple(x) for x in cfg["senaryo"]], cfg["arkaplan"], cfg["cikti"])
