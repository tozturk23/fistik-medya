# Bulutta üretim (bilgisayarsız)

- `cizim.py`: Fıstık ve Bulut'un sabit görünümleri, ortam parçaları (cairo). Karakter görünümünü değiştirme; her bölüm bunu kullanır. Referans çizimler: `../referans/`.
- `motor.py`: zaman çizelgesi (Track/Step izleri, replik, efekt).
- `ses.py`: seslendirme, efektler, kodla üretilen müzik, miks.
- `bolumNN.py`: bölümün senaryosu ve sahneleri. `render.py bolumNN ../bolumNN` ile video + Shorts + kapak üretilir.

## Kurulum (bulut oturumu)
```
python3 -m venv /tmp/ttsenv && . /tmp/ttsenv/bin/activate
pip install torch torchaudio torchcodec coqui-tts six pycairo pillow
# TTS modeli (GitHub release, HF gerekmez):
curl -L -o g.zip https://github.com/coqui-ai/TTS/releases/download/v0.6.1_models/tts_models--tr--common-voice--glow-tts.zip
curl -L -o v.zip https://github.com/coqui-ai/TTS/releases/download/v0.6.1_models/vocoder_models--tr--common-voice--hifigan.zip
unzip g.zip -d /tmp/tts && unzip v.zip -d /tmp/tts
# Yazı tipleri (OFL): Fredoka (rakamlar), Nunito (yazılar) -> ~/.fonts
```

## Ses lisansı durumu (30.11.2026)
- Model: Coqui `tts_models/tr/common-voice/glow-tts` + `vocoder_models/tr/common-voice/hifigan` (yazar: Fatih Akademi). Coqui `.models.json` lisansı **MIT** yazıyor.
- Belirsiz: eğitim verisinin (Common Voice konuşmacısı) kaynağı ve koşulu birincil kaynaktan doğrulanamadı. Bu yüzden bölümler bu ses çözülene kadar **gizli** yüklenir.
- Tek konuşmacı var; Fıstık ve Bulut perde/tempo ile ayrılır (rubberband).
