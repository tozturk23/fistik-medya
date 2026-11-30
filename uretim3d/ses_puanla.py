"""Ses kalite kontrolü (otomatik, kulak yerine): DNSMOS doğallık (p808, 5 üzerinden) + Whisper anlaşılırlık.
Kurulum: pip install speechmos faster-whisper librosa ; Whisper indirmesi için HF_HUB_DISABLE_XET=1.
Kullanım: python ses_puanla.py dosya1.wav dosya2.wav ...  -> her dosya için puan ve duyulan metin.
Kural: p808 < 3.3 olan veya duyulan metni senaryodan farklı olan replik yeniden üretilir; perde kaydırma puanı düşürür, kaçın."""
import sys, json, warnings; warnings.filterwarnings("ignore")
import librosa
from speechmos import dnsmos
from faster_whisper import WhisperModel
asr = WhisperModel("small", device="cpu", compute_type="int8")
for p in sys.argv[1:]:
    w, _ = librosa.load(p, sr=16000)
    r = dnsmos.run(w, 16000)
    segs, _ = asr.transcribe(w, language="tr")
    print(json.dumps({"dosya": p, "dogallik": round(float(r["p808_mos"]), 2), "genel": round(float(r["ovrl_mos"]), 2),
                      "duyulan": " ".join(s.text.strip() for s in segs)}, ensure_ascii=False), flush=True)
