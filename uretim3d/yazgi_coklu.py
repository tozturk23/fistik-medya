import sys, warnings; warnings.filterwarnings("ignore")
import soundfile as sf, numpy as np, librosa
from yazgi_tts import YazgiTTS, RATE
from speechmos import dnsmos
tts = YazgiTTS()
line, voice, out, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
best = (-1, None)
for k in range(n):
    a = tts.say(line, voice=voice)
    s = float(dnsmos.run(librosa.resample(np.asarray(a, np.float32), orig_sr=RATE, target_sr=16000), 16000)["p808_mos"])
    if s > best[0]: best = (s, a)
sf.write(out, best[1], RATE); print(round(best[0], 2))
