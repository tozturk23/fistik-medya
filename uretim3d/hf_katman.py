"""HyperFrames saydam KAVRAM KATMANI (backlog 1, 15.12.2026).

Bir kavram için (şekil/renk/sayı) saydam VP9-alfa webm üretir ve bölüm videosunun üstüne
sahne zamanında bindirir. Sprite hattına dokunmaz; ses kopyalanır (kayma olmaz).
Yazı YOK, yalnız sembol (marka.md). Renkler marka.md'den; neon yok, parlama yok.

Kullanım:
  python uretim3d/hf_katman.py girdi.mp4 cikti.mp4 --kavram daire:2.0 --kavram kare:9.5 --kavram sayi3:15:0.7
  kavram: daire | kare | ucgen | yildiz | sayiN (N nokta) | renk-kirmizi/mavi/sari/kahve/yesil
Kurulum (bir kez): HF_DIZIN içinde `npm i hyperframes gsap`.
"""
import argparse, os, shutil, subprocess, tempfile, pathlib

HF_DIZIN = os.environ.get("HF_DIZIN", "/tmp/claude-0/hf")
RENK = {"kirmizi": "#E8504A", "mavi": "#4A90D9", "sari": "#F2C14E", "kahve": "#B5743A", "yesil": "#61CE89",
        "turuncu": "#F9B359"}
SEKIL_RENK = {"daire": "kirmizi", "kare": "mavi", "ucgen": "sari", "yildiz": "turuncu"}
SURE = 4.0   # katman süresi (sn)


def sembol_html(kavram, w, h, xo=0.5):
    s = int(min(w, h) * 0.34); x = int(w * xo - s / 2); y = int(h * 0.12)
    kenar = "border:10px solid #FFFFFF;"
    if kavram.startswith("sayi"):
        n = int(kavram[4:]); d = s // 3; gap = d // 3
        tw = n * d + (n - 1) * gap; x0 = int(w * xo - tw / 2)
        return "".join(f'<div class="s" style="left:{x0 + i * (d + gap)}px;top:{y + s // 3}px;width:{d}px;height:{d}px;'
                       f'border-radius:50%;background:{RENK["turuncu"]};{kenar}"></div>' for i in range(n))
    if kavram.startswith("renk-"):
        return f'<div class="s" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;border-radius:50%;background:{RENK[kavram[5:]]};{kenar}"></div>'
    r = RENK[SEKIL_RENK[kavram]]
    if kavram == "daire":
        return f'<div class="s" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;border-radius:50%;background:{r};{kenar}"></div>'
    if kavram == "kare":
        return f'<div class="s" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;border-radius:18px;background:{r};{kenar}"></div>'
    pts = {"ucgen": "50,4 96,92 4,92",
           "yildiz": "50,4 62,38 98,38 69,59 80,94 50,73 20,94 31,59 2,38 38,38"}[kavram]
    return (f'<svg class="s" viewBox="0 0 100 100" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px">'
            f'<polygon points="{pts}" fill="{r}" stroke="#FFFFFF" stroke-width="4" stroke-linejoin="round"/></svg>')


def html(kavram, w, h, xo=0.5):
    yaprak = "".join(f'<div class="y" style="left:{int(w * (0.08 + 0.84 * i / 9))}px;background:{c}"></div>'
                     for i, c in enumerate([RENK[k] for k in ("sari", "yesil", "turuncu", "mavi", "kirmizi")] * 2))
    return f"""<!doctype html><html lang="tr"><head><meta charset="UTF-8"/>
<script src="gsap.min.js"></script>
<style>*{{margin:0;padding:0}}html,body{{width:{w}px;height:{h}px;overflow:hidden;background:transparent}}
#root{{position:relative;width:100%;height:100%}}.s{{position:absolute;opacity:0;transform-origin:50% 50%}}
.y{{position:absolute;top:-40px;width:26px;height:18px;border-radius:50% 0 50% 0;opacity:.9}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{SURE}" data-width="{w}" data-height="{h}">
{sembol_html(kavram, w, h, xo)}{yaprak}</div>
<script>
const tl=gsap.timeline({{paused:true}});
tl.fromTo(".s",{{opacity:0,scale:0}},{{opacity:1,scale:1.1,duration:.2,ease:"power2.out",stagger:.12}},0);
tl.to(".s",{{scale:1,duration:.1,ease:"sine.out",stagger:.12}},.2);
tl.to(".s",{{y:-40,rotation:6,duration:.6,yoyo:true,repeat:4,ease:"sine.inOut"}},.5);
document.querySelectorAll(".y").forEach((e,i)=>tl.fromTo(e,{{y:0,rotation:0}},{{y:{h}+80,rotation:(i%2?1:-1)*200,
  duration:2.6+(i%3)*.3,ease:"sine.in"}},.3+(i%5)*.15));
tl.to(".s",{{opacity:0,scale:.9,duration:.4}},{SURE - 0.5});
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;
</script></body></html>"""


def katman_uret(kavram, w, h, cikti, xo=0.5):
    bin_ = pathlib.Path(HF_DIZIN) / "node_modules/.bin/hyperframes"
    gsap = pathlib.Path(HF_DIZIN) / "node_modules/gsap/dist/gsap.min.js"
    if not bin_.exists() or not gsap.exists():
        raise SystemExit(f"HyperFrames yok: cd {HF_DIZIN} && npm i hyperframes gsap")
    d = pathlib.Path(tempfile.mkdtemp(dir=HF_DIZIN))
    subprocess.run([str(bin_), "init", "sahne", "-e", "blank", "--non-interactive"], cwd=d, check=True,
                   capture_output=True)
    (d / "sahne/index.html").write_text(html(kavram, w, h, xo), encoding="utf-8")
    shutil.copy(gsap, d / "sahne/gsap.min.js")
    subprocess.run([str(bin_), "render", "--format", "webm", "-o", str(pathlib.Path(cikti).resolve()), "--quiet"],
                   cwd=d / "sahne", check=True)
    shutil.rmtree(d, ignore_errors=True)


def boyut(path):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
    return int(o[0]), int(o[1])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("girdi"); ap.add_argument("cikti")
    ap.add_argument("--kavram", action="append", required=True, help="ad:baslangic_sn[:x_orani]")
    a = ap.parse_args(); w, h = boyut(a.girdi)
    tmp = pathlib.Path(tempfile.mkdtemp(dir=HF_DIZIN))
    girdiler, zincir, onceki = ["-i", a.girdi], "", "0:v"
    for i, k in enumerate(a.kavram):
        p = k.split(":"); ad, bas = p[0], float(p[1]); xo = float(p[2]) if len(p) > 2 else 0.5; wb = tmp / f"k{i}.webm"
        katman_uret(ad, w, h, wb, xo)
        girdiler += ["-itsoffset", str(bas), "-c:v", "libvpx-vp9", "-i", str(wb)]
        zincir += (f"[{onceki}][{i + 1}:v]overlay=0:0:eof_action=pass:"
                   f"enable='between(t,{bas},{bas + SURE})'[v{i}];")
        onceki = f"v{i}"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *girdiler, "-filter_complex", zincir.rstrip(";"),
                    "-map", f"[{onceki}]", "-map", "0:a?", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", a.cikti], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print("TAMAM", a.cikti)


if __name__ == "__main__":
    main()
