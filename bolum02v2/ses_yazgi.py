# Fıstık ile Bulut - ses: TTS (Coqui Türkçe Glow-TTS + HiFiGAN, MIT etiketli), efekt, müzik, miks
import os, hashlib, subprocess, wave, math
import numpy as np

SR = 48000
CACHE = os.environ.get('SES_CACHE', '/tmp/fb_ses_cache')
MODEL_DIR = os.environ.get('TTS_DIR', '/tmp/tts')
os.makedirs(CACHE, exist_ok=True)

# Karakter ses tarifleri (sabit): aynı taban ses, farklı perde/tempo
VOICES = {
    'F': dict(pitch=1.30, tempo=1.00, length=1.0),   # Fıstık: tiz, meraklı
    'B': dict(pitch=0.93, tempo=0.93, length=1.08),  # Bulut: sakin, sıcak
}

_synth = None
def _get_synth():
    global _synth
    if _synth is None:
        from TTS.utils.synthesizer import Synthesizer
        m = os.path.join(MODEL_DIR, 'tts_models--tr--common-voice--glow-tts')
        v = os.path.join(MODEL_DIR, 'vocoder_models--tr--common-voice--hifigan')
        _synth = Synthesizer(tts_checkpoint=os.path.join(m, 'model_file.pth'), tts_config_path=os.path.join(m, 'config.json'),
                             vocoder_checkpoint=os.path.join(v, 'model_file.pth'), vocoder_config=os.path.join(v, 'config.json'))
    return _synth

def tr_lower(s):
    return s.replace('I', 'ı').replace('İ', 'i').lower()

def read_wav(path):
    with wave.open(path) as w:
        n = w.getnframes(); sr = w.getframerate(); ch = w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)/32768
        if ch > 1: a = a.reshape(-1, ch).mean(1)
    return a, sr

def write_wav(path, a, sr=SR):
    a = np.clip(a, -1, 1)
    if a.ndim == 1: a = np.stack([a, a], 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((a*32767).astype(np.int16).tobytes())

YAZGI = {'F': 'female-01', 'B': 'male-02'}   # 30.11: Yazgı TTS (Apache-2.0), perde kaydırma yok
_yz = None
def _get_yazgi():
    global _yz
    if _yz is None:
        from yazgi_tts import YazgiTTS
        _yz = YazgiTTS()
    return _yz

def tts(spk, text):
    """Bir repliği Yazgı ile seslendirir: 4 çekim, DNSMOS'u en yüksek olan; cızırtı EQ'su. Önbellekli."""
    import soundfile as sf, librosa
    from speechmos import dnsmos
    from yazgi_tts import RATE
    key = hashlib.md5(f'yazgi|{spk}|{text}'.encode()).hexdigest()[:16]
    out = os.path.join(CACHE, key + '.wav')
    if not os.path.exists(out):
        raw = os.path.join(CACHE, key + '_raw.wav')
        yz = _get_yazgi(); best = (-1, None)
        for _ in range(4):
            w = np.asarray(yz.say(text, voice=YAZGI[spk]), np.float32)
            s = float(dnsmos.run(librosa.resample(w, orig_sr=RATE, target_sr=16000), 16000)["p808_mos"])
            if s > best[0]: best = (s, w)
        sf.write(raw, best[1], RATE)
        af = (f"silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
              f"silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
              f"aresample={SR},highpass=f=70,equalizer=f=7000:t=q:w=1.2:g=-8,equalizer=f=5200:t=q:w=2:g=-2,"
              f"deesser=i=0.4:m=0.5:f=0.5,lowpass=f=10500")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', af, '-ac', '1', out], check=True)
        with open(os.path.join(CACHE, 'puanlar.txt'), 'a') as f:
            f.write(f"{spk}\t{best[0]:.2f}\t{text}\n")
    a, sr = read_wav(out)
    # statik seviye: RMS -20 dBFS, tepe -1 dBFS sınırı
    rms = np.sqrt(np.mean(a**2) + 1e-12)
    g = 10**(-20/20)/rms
    g = min(g, 10**(-1/20)/(np.abs(a).max() + 1e-9))
    return a*g

def envelope(a, fps=30):
    hop = SR//fps
    n = int(math.ceil(len(a)/hop))
    e = np.array([np.sqrt(np.mean(a[i*hop:(i+1)*hop]**2) + 1e-12) for i in range(n)])
    e = e/(e.max() + 1e-9)
    return np.clip((e - 0.12)*1.6, 0, 1)

# ---------------------------------------------------------------- efektler
def sfx(name):
    t = np.arange(int(SR*0.6))/SR
    if name == 'tok':      # fındık kafaya düşer
        t = t[:int(SR*0.18)]
        a = np.sin(2*np.pi*(900 - 2500*t)*t)*np.exp(-t*40) + 0.3*np.random.RandomState(1).randn(len(t))*np.exp(-t*90)
        return a*0.5
    if name == 'pop':      # fındık bulundu
        t = t[:int(SR*0.25)]
        f = 500 + 1400*t/0.25
        return 0.45*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*14)
    if name == 'chime':    # Bulut sayıya dönüşür
        t = np.arange(int(SR*1.4))/SR
        a = sum(np.sin(2*np.pi*f*t + i)*np.exp(-t*(3 + i)) for i, f in enumerate([1046.5, 1318.5, 1568, 2093]))
        return 0.18*a
    if name == 'hop':
        t = t[:int(SR*0.15)]
        return 0.25*np.sin(2*np.pi*(250 + 600*t/0.15)*t)*np.exp(-t*25)
    if name == 'whoosh' or name == 'wind':
        dur = 1.6 if name == 'whoosh' else 2.4
        t = np.arange(int(SR*dur))/SR
        n = np.random.RandomState(4).randn(len(t))
        # basit alçak geçiren (hareketli ortalama) + zarf
        k = 60; n = np.convolve(n, np.ones(k)/k, mode='same')
        env = np.sin(np.pi*t/dur)**2
        return 2.2*n*env
    if name == 'splash':
        t = np.arange(int(SR*0.5))/SR
        n = np.random.RandomState(9).randn(len(t)); n = np.convolve(n, np.ones(8)/8, mode='same')
        return 0.25*n*np.exp(-t*8)
    if name == 'tada':
        t = np.arange(int(SR*1.6))/SR
        a = np.zeros_like(t)
        for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
            st = int(SR*0.09*i); tt = t[:len(t) - st]
            a[st:] += np.sin(2*np.pi*f*tt)*np.exp(-tt*2.5)*0.6 + 0.3*np.sin(4*np.pi*f*tt)*np.exp(-tt*4)
        return 0.12*a
    if name == 'peek':
        t = np.arange(int(SR*0.3))/SR
        return 0.2*np.sin(2*np.pi*(700 + 300*np.sin(t*40))*t)*np.exp(-t*8)
    raise ValueError(name)

# ---------------------------------------------------------------- müzik (kodla üretilir, telifsiz)
def music(dur, seed=2, bpm=92, vol=0.07, key=0):
    rnd = np.random.RandomState(seed)
    N = int(dur*SR); out = np.zeros(N)
    beat = 60/bpm
    base = 261.63*2**(key/12)
    scale = [0, 2, 4, 7, 9, 12, 14, 16]
    chords = [[0, 4, 7], [7, 11, 14], [9, 12, 16], [5, 9, 12]]  # I V vi IV
    def pluck(f, d, amp):
        n = int(d*SR); tt = np.arange(n)/SR
        return amp*(np.sin(2*np.pi*f*tt) + 0.3*np.sin(4*np.pi*f*tt) + 0.1*np.sin(6*np.pi*f*tt))*np.exp(-tt*3.2)*(1 - np.exp(-tt*300))
    def pad(fs, d, amp):
        n = int(d*SR); tt = np.arange(n)/SR
        env = np.minimum(1, tt/0.6)*np.minimum(1, (d - tt)/0.6)
        return amp*env*sum(np.sin(2*np.pi*f*tt) + 0.2*np.sin(2*np.pi*f*2.003*tt) for f in fs)/len(fs)
    melody = [rnd.choice(scale) for _ in range(16)]
    t = 0.0; bar = 0
    while t < dur:
        ch = chords[bar % 4]
        fs = [base/2*2**(c/12) for c in ch]
        seg = pad(fs, beat*4, 0.35)
        i0 = int(t*SR); i1 = min(N, i0 + len(seg)); out[i0:i1] += seg[:i1 - i0]
        bass = pluck(base/4*2**(ch[0]/12), beat*2, 0.5)
        for b in (0, 2):
            j0 = int((t + b*beat)*SR); j1 = min(N, j0 + len(bass))
            if j0 < N: out[j0:j1] += bass[:j1 - j0]
        for k in range(4):
            if rnd.rand() < 0.8:
                nn = melody[(bar*4 + k) % 16]
                if bar % 8 >= 4: nn = melody[(bar*4 + k + 5) % 16]
                f = base*2**(nn/12)
                p = pluck(f, beat*1.5, 0.45)
                j0 = int((t + k*beat)*SR); j1 = min(N, j0 + len(p))
                if j0 < N: out[j0:j1] += p[:j1 - j0]
        t += beat*4; bar += 1
    out = out/(np.abs(out).max() + 1e-9)*vol
    fade = int(SR*2.5); out[:fade] *= np.linspace(0, 1, fade); out[-fade:] *= np.linspace(1, 0, fade)
    return out

def mix(total, voices, effects, mus, duck_db=-8):
    """voices: [(t, arr)], effects: [(t, arr, gain)]"""
    N = int(total*SR) + SR
    v = np.zeros(N); e = np.zeros(N)
    for t, a in voices:
        i = int(t*SR); v[i:i + len(a)] += a[:N - i]
    for t, a, g in effects:
        # 30.11: her efekt konuşmanın ~12 dB altına sabitlenir (RMS -32 dBFS * kazanç, tepe en fazla -12 dBFS)
        r = np.sqrt(np.mean(a**2)) + 1e-9
        b = a * (10**(-32/20) / r) * min(g, 1.0)
        pk = np.abs(b).max() + 1e-9
        if pk > 10**(-12/20): b *= 10**(-12/20) / pk
        i = int(t*SR); e[i:i + len(b)] += b[:N - i]
    # ducking zarfı
    act = np.zeros(N);
    for t, a in voices:
        i = int(t*SR); act[i:i + len(a)] = 1
    k = int(SR*0.25); act = np.convolve(act, np.ones(k)/k, mode='same')
    duck = 10**(duck_db*act/20)
    m = np.zeros(N); m[:min(N, len(mus))] = mus[:N]
    out = v + e*duck + m*duck
    pk = np.abs(out).max()
    if pk > 0.97: out *= 0.97/pk
    return out[:int(total*SR)]
