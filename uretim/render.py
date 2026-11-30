# Kullanım: python render.py bolum02 ../bolum02
import sys, os, subprocess, importlib, time
import numpy as np
from multiprocessing import Pool
import ses

mod = importlib.import_module(sys.argv[1]); OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
TMP = '/tmp/fb_render'; os.makedirs(TMP, exist_ok=True)
FPS = 30
D = mod.D

def enc(path, W, H):
    return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)

def chunk(args):
    i, f0, f1, W, H, vertical, t_off = args
    path = f'{TMP}/{"v" if vertical else "h"}_{i:02d}.mp4'
    p = enc(path, W, H)
    for f in range(f0, f1):
        t = t_off + f/FPS
        cam = mod.shorts_cam(t) if vertical else None
        s = mod.frame(t, W, H, vertical, cam)
        if vertical: mod.shorts_overlay(s, t - t_off)
        p.stdin.write(bytes(s.get_data()))
    p.stdin.close(); p.wait()
    return path

def render_video(t0, t1, W, H, vertical, out, audio):
    n = int((t1 - t0)*FPS); k = 8
    parts = [(i, i*n//k, (i + 1)*n//k, W, H, vertical, t0) for i in range(k)]
    with Pool(4) as pool:
        paths = pool.map(chunk, parts)
    lst = f'{TMP}/list_{int(vertical)}.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in paths))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', audio,
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)

if __name__ == '__main__':
    st = time.time()
    total = mod.TOTAL
    mus = ses.music(total + 1, seed=2)
    full = ses.mix(total, D.voices, D.fx, mus)
    wav = f'{TMP}/ses.wav'; ses.write_wav(wav, full)
    # konuşma dökümü (altyazı için)
    with open(os.path.join(OUT, 'metin.txt'), 'w') as f:
        for t, spk, text in D.lines:
            f.write(f"{int(t//60):02d}:{t%60:05.2f} {'Fıstık' if spk=='F' else 'Bulut'}: {text}\n")
    which = sys.argv[3] if len(sys.argv) > 3 else 'all'
    if which in ('all', 'main'):
        render_video(0, total, 1920, 1080, False, os.path.join(OUT, f'{sys.argv[1]}.mp4'), wav)
        print('ana video', time.time() - st, flush=True)
    if which in ('all', 'shorts'):
        a, b = mod.SHORTS
        seg = full[int(a*ses.SR):int(b*ses.SR)].copy()
        fd = int(0.4*ses.SR); seg[:fd] *= np.linspace(0, 1, fd); seg[-int(1.0*ses.SR):] *= np.linspace(1, 0, int(1.0*ses.SR))
        swav = f'{TMP}/ses_shorts.wav'; ses.write_wav(swav, seg)
        render_video(a, b, 1080, 1920, True, os.path.join(OUT, f'{sys.argv[1]}_shorts.mp4'), swav)
        print('shorts', time.time() - st, flush=True)
    if which in ('all', 'thumb'):
        mod.thumbnail(os.path.join(OUT, 'kapak.png'))
        print('kapak', flush=True)
