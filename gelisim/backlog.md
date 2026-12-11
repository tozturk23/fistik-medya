# Gelişim backlog

## SIRADAKİ 1-2 İYİLEŞTİRME
1. **HyperFrames ile başlık/kavram katmanı** (S-M): `npm i hyperframes` (5 sn kurulum; bulutta Chromium hazır). Çalışma klasörü `uretim3d/hf/`: `npx hyperframes init sahne -e blank --non-interactive`; `index.html`'e GSAP ile Türkçe başlık pop'u, şekil/konfeti animasyonu, güneş/bulut salınımı yaz (örnek: gelisim/denemeler/2026-12-06/hyperframes_demo_index.html). `npx hyperframes render -o katman.mp4`; ffmpeg ile birlestir2 çıktısının üstüne `overlay` et. Ölçüm: 8 sn = 15,5 sn render (2 çekirdek). Tam bölüm için katmanı sahne başına (5-10 sn) üret. Önce `--format webm` ile saydam katman seçeneğini dene (dokümante: `hyperframes render --help`).
2. **Bölüm 3'ü birlestir2.py ile üret** (erişim açılınca): ses.tts (Yazgı) + müzik/efekt miksi (bolum02v2/ses_yazgi.py) birlestir2 çıktısına eklenecek; kalite_kapisi.py geçmeden yayın yok.
3. **Şekiller için yeni mekân**: arkaplan_cayir yerine yuva + göl kenarı arka planı (arkaplan.py'den türet).

(Not 06.12: GitHub API bu oturumda yalnızca tozturk23/fistik-medya'ya açık; üçüncü taraf depo taraması WebFetch/npm ile yapıldı. Alt ajan ve geniş arama bütçe nedeniyle kullanılmadı.)

## Durumlar
- [denendi-işe yarar, 08.12.2026] **ÖN KONTROL KAPISI** uretim3d/on_kontrol.py: Yazgı erişimi yoksa üretim başlamaz (yerel -> 'yazgi-yerel' dalı -> HF). HF'siz kalıcı yol: Taha Yazgı tekerleği+ağırlıklarını 'yazgi-yerel' dalına koyarsa (Apache-2.0, yeniden dağıtım serbest) kurulum o daldan yapılacak; kurulum adımını erişim gelince yaz.
- [denendi-işe yarar, 06.12.2026] **HyperFrames** (npm `hyperframes` 0.10.15, github.com/heygen-com/hyperframes). Lisans: Apache-2.0 (LICENSE ve npm'den doğrulandı). HTML+GSAP -> MP4, GPU'suz. Test: Fıstık+Bulut sprite'lı 8 sn 1080p sahne, zıplama squash/stretch, elastic başlık, şekil pop+dönüş, Bulut renk/şekil değişimi: 15,5 sn render, 0,7 MB. Kazandırır: görsel çeşitlilik, kolay çoğaltılan motion-graphics, ~450 hazır blok (geçiş, konfeti, altyazı), beat tespiti (`hyperframes beats`). Zayıf: sprite 3B render kadar zengin hareket vermez (yalnız dönüşüm). Efor: M. Çıktı: gelisim/denemeler/2026-12-06/.
- [denendi-işe yarar, 04.12.2026 test] **HAREKET PUANI KAPISI**: uretim3d/kalite_kapisi.py. Saniye saniye kare farkı, 3 sn+ durağan blok = hata, 10 sn'deki hareket sayısı. birlestir2.py hareket ekler. 42 sn test: önce 0,71/10 sn ve 3 durağan blok -> sonra 4,72/10 sn, 0 blok. Gerçek bölümde doğrulanacak.
- [denendi-işe yarar, 04.12.2026 test] **KAVRAM POP VURGUSU**: birlestir2.py `pop` seçeneği; daire/kare/üçgen/nokta grubu 0->1,1->1 (0,3 sn), replik sonunda söner. Neon oranı 0.
- [ ] Hareket yoğunluğunu 5-7 bandının ortasına çek (test 4,72): nesne girişleri ve Bulut'un şekle dönüşme animasyonu (tint değil gerçek biçim) eklenince ölç.
- [ ] Whisper denetimi için HF'siz yol: openai-whisper (model indirme openaipublic) dene; faster-whisper HF'ye bağlı.
- [denendi-işe yarar, 11.12.2026 test] **9:16 SHORTS SAHNE KURULUMU**: birlestir2.py json'da `"dikey": true` -> 1080x1920 ayrı render (Bulut üstte, POP ortada, Fıstık altta, sprite 1,25 ölçek, arka plan dikeye yeniden yerleştirilir, kamera dikey eksende). 16:9 kırpma yok. Yatay düzen değişmedi (aynı 13 sn test: yatay 5,45/10 sn, 0 uzun durağan blok). Dikey 13 sn test: 8,57/10 sn (sık replikli sentetik test; büyük sprite daha çok piksel farkı). Gerçek Shorts'ta 7'yi aşarsa dikeyde kamera mikro kaymasını seyrelt (1,9 sn -> 2,6 sn).

## Pazar görevi: lisans doğrula ve dene
- [elendi, 06.12] **Remotion**: lisansı doğrulandı (github.com/remotion-dev/remotion LICENSE.md); ücretsiz yalnız bireyler / ≤3 çalışanlı kâr amaçlı şirket / kâr amacı gütmeyen; kanal şirketleşirse ücretli lisans gerekir -> HyperFrames (Apache-2.0) tercih.
- [x] HyperFrames: bkz. Durumlar (denendi).

## Elenen
- ElevenLabs: ücretsiz plan ticari kullanıma izin vermiyor.
- Banana Studio: ücretli API.
