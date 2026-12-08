"""ÖN KONTROL KAPISI (üretimden önce zorunlu; 08.12.2026, hatalar.md'deki HF engeli 2. kez -> kapı).
Ses aracı (Yazgı TTS) erişilemiyorsa çıkış 1: bölüm üretilmez, kötü sesle (Coqui) yayın YAPILMAZ.
Kaynaklar sırayla denenir:
  1) Yerel kopya: $YAZGI_YEREL veya uretim3d/yazgi_yerel/ içinde yazgi_tts-*.whl (+ ağırlıklar)
  2) Depo dalı/release: Taha'nın yüklediği kopya (git ls-remote ile 'yazgi-yerel' dalı var mı)
  3) huggingface.co (wheel URL'ine HEAD isteği)
Kullanım: python on_kontrol.py  -> 'TAMAM <kaynak>' veya 'ENGEL <neden>'
"""
import glob, os, subprocess, sys, urllib.request

KOK = os.path.dirname(os.path.abspath(__file__))
HF = "https://huggingface.co/erkamk/yazgi-tts-1/resolve/main/dist/yazgi_tts-0.1.0-py3-none-any.whl"

def yerel():
    d = os.environ.get("YAZGI_YEREL", os.path.join(KOK, "yazgi_yerel"))
    w = glob.glob(os.path.join(d, "yazgi_tts-*.whl"))
    return w[0] if w else None

def dal():
    r = subprocess.run(["git", "-C", KOK, "ls-remote", "--heads", "origin", "yazgi-yerel"], capture_output=True, text=True, timeout=30)
    return "origin/yazgi-yerel" if r.stdout.strip() else None

def hf():
    try:
        req = urllib.request.Request(HF, method="HEAD")
        with urllib.request.urlopen(req, timeout=15) as r:
            return HF if r.status < 400 else None
    except Exception as e:
        print("  huggingface.co:", str(e)[:120]); return None

def main():
    for ad, f in (("yerel", yerel), ("dal", dal), ("huggingface", hf)):
        k = f()
        if k:
            print("TAMAM", ad, k); sys.exit(0)
    print("ENGEL Yazgı TTS hiçbir kaynaktan alınamıyor (yerel yok, 'yazgi-yerel' dalı yok, huggingface.co engelli).")
    sys.exit(1)

if __name__ == "__main__":
    main()
