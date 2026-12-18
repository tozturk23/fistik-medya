# Gelişim backlog

## SIRADAKİ 1-2 İYİLEŞTİRME
1. [UYGULANDI 15.12 -> uretim3d/hf_katman.py] **Saydam HyperFrames katmanı (webm alfa) birlestir2 çıktısına bindir** (S, 13.12'de ÖLÇÜLDÜ, işe yarıyor): `mkdir uretim3d/hf && cd uretim3d/hf && npm i hyperframes && npx hyperframes init sahne -e blank --non-interactive`; `sahne/index.html` yerine gelisim/denemeler/2026-12-13/katman_index.html'i kopyala (arka plan `transparent`, başlık+şekil pop+konfeti; kökte `data-composition-id="main"` ve `window.__timelines["main"]=tl` ŞART). Render: `npx hyperframes render --format webm -o katman.webm --quiet` (6 sn 1080p = 25 sn, 3,2 MB, alfa var). Bindirme: `ffmpeg -i bolum.mp4 -c:v libvpx-vp9 -i katman.webm -filter_complex "[0][1]overlay=0:0:enable='between(t,BAŞ,BİT)'" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy cikti.mp4` (bindirme 6 sn için 3,3 sn). Ses kaymasın diye katmanı sahne başına ayrı üret, `-itsoffset BAŞ` ile yerleştir. Kavram başlığını Türkçe büyük harfle (İ,Ğ,Ş çalışıyor) kullan; kalite_kapisi.py'den geçir. DİKKAT: gsap CDN'den geliyor (jsdelivr); ağ yoksa `npm i gsap` ile yerel yap.
2. **Bölüm 3'ü birlestir2.py ile üret** (erişim açılınca): ses.tts (Yazgı) + müzik/efekt miksi (bolum02v2/ses_yazgi.py); kalite_kapisi.py geçmeden yayın yok. `on_kontrol.py` önce.
3. [UYGULANDI 18.12 -> uretim3d/arkaplan_yuva.png] ~~Şekiller için yeni mekân~~
4. **Hareket yoğunluğunu yuva mekânında 5'in üstüne çek** (yuva testi 4,57/10 sn; çayır 5,22): sade arka planda piksel farkı az; göl suyunda yavaş dalga/saz salınımı (2-3 katman, birlestir2'de arka plan alt bölgesine hafif kayma) veya hf_katman yaprakları.

(Not 13.12: bu hafta arama/alt ajan kullanılmadı; backlog'daki HyperFrames kalemi ilerletildi. Sürüm 0.10.40 çalıştı. Çıktı: gelisim/denemeler/2026-12-13/.)

(Not 06.12: GitHub API bu oturumda yalnızca tozturk23/fistik-medya'ya açık; üçüncü taraf depo taraması WebFetch/npm ile yapıldı. Alt ajan ve geniş arama bütçe nedeniyle kullanılmadı.)

## Durumlar
- [denendi-işe yarar, 18.12.2026] **YENİ MEKÂN: uretim3d/arkaplan_yuva.py** (Bölüm 3 hikâyesine bağlı: kapısı kayıp yuvarlak kovuk + göl kenarı, sazlar, taşlar, nilüfer). Blender yerine `pip install bpy` (5.3.1) ile 17 sn render. bolum03/senaryo.json artık bunu kullanır. Test (4 replik, 15,4 sn, birlestir2): neon 0, uzun durağan blok 0, durağan 3 sn (çayır 4), hareket 4,57/10 sn (çayır 5,22; hedef 5-7 -> backlog 4). Kare: gelisim/denemeler/2026-12-18/kare_yuva.png.
- [denendi-işe yarar, 15.12.2026] **uretim3d/hf_katman.py** (backlog 1 hatta bağlandı): `--kavram ad:bas_sn[:x_orani]` (daire/kare/ucgen/yildiz/sayiN/renk-X), yalnız sembol (yazı yok), marka.md renkleri, pop 0->1,1->1 (0,3 sn) + süzülme + 10 yaprak; gsap yerel kopya (CDN'siz). Ses kopyalanır. Test (bolum02 30-42 sn kesiti, 2 kavram): hareket 0,83 -> 2,50/10 sn, durağan 9 -> 8 sn, neon 0, senkron 1 kare altı; 2 katman render+bindirme 38 sn. Sınır: süzülme kapı eşiğini (0,012) geçmiyor; uzun durağanı tek başına çözmez, birlestir2 kamera hareketiyle birlikte kullanılmalı. Bölüm 3'te birlestir2 çıktısına şekil anlarında uygula.
- [denendi-işe yarar, 13.12.2026] **HyperFrames saydam webm katman**: 6 sn, 1080p, VP9 alfa, 25 sn render (2 çekirdek), 3,2 MB; Fıstık/Bulut videosunun üstüne ffmpeg overlay 3,3 sn. Lisans Apache-2.0 (06.12 doğrulandı). Kazandırır: görsel çeşitlilik (konfeti, elastik başlık, şekil pop) sprite hattına dokunmadan. Efor S. Dosyalar: gelisim/denemeler/2026-12-13/ (kaplama_test.mp4, kare_3s.png, katman_index.html).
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
