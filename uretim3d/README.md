# Fıstık ile Bulut: bulutta 3D üretim hattı (bilgisayarsız)

Tamamen bulut ortamında, ücretsiz ve ticari kullanıma uygun araçlarla çalışır. Taha'nın bilgisayarı kullanılmaz.

## Bileşenler
- **Blender 5.3** (`pip install bpy`, GPL; render çıktısı serbest). Cycles CPU.
- **Ses (VARSAYILAN, 30.11 15:30)**: Yazgı TTS (erkamk/yazgi-tts-1, Apache-2.0, ticari serbest). Kurulum: `pip install "yazgi-tts[hub] @ https://huggingface.co/erkamk/yazgi-tts-1/resolve/main/dist/yazgi_tts-0.1.0-py3-none-any.whl" soundfile speechmos librosa` ve `HF_HUB_DISABLE_XET=1`. Sesler: **Fıstık = female-01**, **Bulut = male-02**. PERDE KAYDIRMA YOK. Her replik `yazgi_coklu.py "metin" ses cikti.wav 4` ile 4 kez üretilir, DNSMOS'u en yüksek olan seçilir (hedef ≥3,3). Sonra CIZIRTI FİLTRESİ (Yazgı kodlayıcısı 6-8 kHz'de cızırtı üretiyor, ölçümle bulundu): `aresample=48000,highpass=f=70,equalizer=f=7000:t=q:w=1.2:g=-8,equalizer=f=5200:t=q:w=2:g=-2,deesser=i=0.4:m=0.5:f=0.5,lowpass=f=10500,loudnorm=I=-16`. 6-8 kHz bandı ~9 dB düşer, doğallık puanı korunur. Ölçüm (30.11 demo): Fıstık 3,36-3,79, Bulut 3,50-3,80, Whisper hepsini doğru duydu.
- **Eski ses (kullanma)**: Okur TTS (kod Apache-2.0, ağırlıklar CC BY 4.0, ticari serbest). Kod: `git clone https://github.com/ahmethakanbesel/okur-tts` + `pip install -e .`; ağırlıklar: `https://huggingface.co/ahakan/okur-tts/resolve/main/onnx/<dosya>` (config.json, decoder.8f42fa31155e.onnx, sample.3c2a91ee5faa.onnx, text.6a21984ac693.onnx) -> `release/onnx/`. Kullanım: `okur_say.py metin.txt onek hiz`. Fıstık: hız 1.05 + `rubberband=pitch=1.2:formant=preserved,highpass=f=80,loudnorm=I=-16`; Bulut: hız 0.9 + `rubberband=pitch=0.96:formant=preserved,highpass=f=70,loudnorm=I=-16`. CC BY gereği her video açıklamasına ekle: "Seslendirme: Okur TTS (Ahmet Hakan Beşel), CC BY 4.0".
- **Yedek ses**: Coqui Türkçe Glow-TTS + HiFiGAN (Fatih Akademi, **MIT**). GitHub releases'ten indirilir:
  - https://github.com/coqui-ai/TTS/releases/download/v0.6.1_models/tts_models--tr--common-voice--glow-tts.zip
  - https://github.com/coqui-ai/TTS/releases/download/v0.6.1_models/vocoder_models--tr--common-voice--hifigan.zip
  - Kurulum: `pip install torch torchaudio "coqui-tts[codec]" six` (PyPI). Metin Türkçe küçük harfe çevrilir (`say.py`).
  - Karakter sesleri: Fıstık `asetrate=22050*1.22,aresample=48000,atempo=0.92`, Bulut `asetrate=22050*0.92,aresample=48000`, ikisine de `loudnorm=I=-16`.

## Ses kalite kontrolü (zorunlu)
`ses_puanla.py` ile her repliği ölç: DNSMOS p808 doğallık + Whisper ile duyulan metin. Ölçümler (30.11): Okur ham 3,65; Coqui (asetrate kaydırmalı) 3,66; Okur +%20 perde 2,79. Perde kaydırma doğallığı belirgin düşürüyor; karakterleri ayırmak için tınısı zaten farklı sesler tercih et. p808 < 3,3 olan repliği yeniden üret.

## Akış
1. `karakter.py -- fistik sprite/` ve `-- bulut sprite/`: sprite kütüphanesi (saydam PNG; nefes 12 kare x ağız 3 x göz 2, Fıstık zıplama 12 kare). Hazır olanlar `sprite/` klasöründe, karakter değişmedikçe yeniden render gerekmez (~40 dk).
2. `arkaplan.py -- cikti.png`: sahne başına bir kez arka plan (~1,5 dk). Yeni mekân = yeni arka plan scripti.
   - `arkaplan_yuva.py -- cikti.png` (18.12.2026): Bölüm 3 mekânı, kapısı kayıp kovuklu yuva ağacı + göl kenarı. Blender yoksa `pip install bpy` yeterli (~17 sn render).
3. `say.py metin.txt onek`: her satır bir wav.
4. `birlestir.py senaryo.json`: sprite + arka plan + ses -> mp4. Ağız ses şiddetine göre açılır, göz kırpma ve nefes otomatik. 18 sn video ~5 sn'de birleşir.

## Ölçümler (2 çekirdek bulut CPU)
- Doğrudan Cycles render: ~5 sn/kare (5 dk bölüm saatler sürer) -> bu yüzden sprite yöntemi.
- EEVEE/Workbench bulutta açılmıyor (GL yok).

## Sonraki geliştirmeler
- Daha fazla poz: yürüme, el sallama, işaret etme, sevinç; Bulut'un renk/şekil dönüşümleri (renk sprite'ları).
- Kamera çeşitliliği: yakın plan sprite seti, sahne arası geçişler.
- Müziğe göre kesme, ilk 3 saniye kancası, 9:16 Shorts kırpımı.

## 04.12.2026 eklemeleri
- `birlestir2.py senaryo.json`: birlestir.py + kamera hareketi, Fıstık zıplaması, Bulut salınımı, kavram POP sembolü (`pop` seçeneği), 1920x1080. Shorts: json'a `"dikey": true` -> 1080x1920 ayrı dikey sahne (kırpma değil). Sprite yolu: `SPRITE_DIR` veya `uretim3d/sprite`.
- `hf_katman.py girdi.mp4 cikti.mp4 --kavram daire:12.5:0.6`: HyperFrames saydam kavram katmanı (sembol pop + süzülme + yaprak, yazı yok) birlestir2 çıktısına bindirilir. Kurulum: `cd $HF_DIZIN && npm i hyperframes gsap` (varsayılan /tmp/claude-0/hf).
- `kalite_kapisi.py video.mp4 --puanlar puanlar.tsv --baslik "..." --aciklama a.txt`: yayından önce ZORUNLU; çıkış 1 ise yayın yok. Eşikler ve hedefler: atolye/marka.md.
- Ağ notu: huggingface.co engelliyse Yazgı kurulamaz (04.12'de oldu); PyPI ve GitHub erişilebilir.

## 08.12.2026
- `on_kontrol.py`: üretimden önce ZORUNLU. Yazgı TTS kaynağı yoksa (yerel `yazgi_yerel/`, `yazgi-yerel` dalı, huggingface.co) çıkış 1 -> bölüm üretilmez.
