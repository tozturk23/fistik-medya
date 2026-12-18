# Üretim günlüğü

## 04.12.2026 Cuma: Bölüm 3 (Şekiller: Kayıp Kapı) YAYINLANMADI
- Neden: bulut ortamının ağ politikası huggingface.co'yu engelliyor (403, "no rule or network setting allows this host").
  Yazgı TTS tekerleği ve ağırlıkları HF'de; ses üretilemedi. Kötü sesle (Coqui yedek) yayın, Taha'nın 1 numaralı şikayetini
  ("Türkçe ses kötü") geri getireceği için yapılmadı. Taha'ya Telegram ile erişim isteği gönderildi (09:09).
- Uygulanan iyileştirme (kod, test edildi):
  - uretim3d/kalite_kapisi.py: süre, siyah kare, sessiz boşluk, ilk 3 sn karakter, hareket puanı, neon, senkron, DNSMOS, emoji/'abone ol', başlık uzunluğu. Geçmezse çıkış 1.
  - uretim3d/birlestir2.py: kamera hareketi + zıplama/salınım + kavram POP sembolü, 1920x1080 çıktı.
- Ölçümler:
  - Bölüm 2 (bolum02v2, 2D): süre 290,5 sn; durağan 210 sn; 1,62 hareket/10 sn; 3 sn+ durağan blok 19 (en uzun 23 sn). Siyah kare/sessiz boşluk yok, senkron farkı 0.
  - 42 sn sentetik test (aynı sesler): eski birlestir 0,71/10 sn, durağan 39 sn, 3 blok -> birlestir2 4,72/10 sn, durağan 11 sn, 0 blok.
  - DNSMOS: ölçülemedi (ses yok).
- Hazır: bolum03/senaryo.json + metin.txt (65 replik, 378 kelime, tahmini 4:30-4:50), atolye/marka.md, referans/ kimlik ve oran sayfası.
- Sonraki koşu: erişim açıksa önce Bölüm 3 (backlog madde 1).

## 08.12.2026 Salı: Bölüm 3 (Şekiller: Kayıp Kapı) YİNE YAYINLANMADI
- Neden: huggingface.co hâlâ ağ politikasıyla engelli (403). Yazgı TTS kurulamadı; github.com sayfaları ve hf-mirror da kapalı, PyPI'de yazgi-tts yok.
  Kötü sesle (Coqui) yayın, 1 numaralı şikayeti ("Türkçe ses kötü") geri getireceği için yapılmadı.
- Uygulanan iyileştirme (kod, test edildi): uretim3d/on_kontrol.py ÖN KONTROL KAPISI (hatalar.md 2. kayıt). Test: çıkış 1, "ENGEL" (doğru).
  Kapı, Taha bir kaynak sağladığında (yerel kopya veya 'yazgi-yerel' dalı) HF'siz üretimi mümkün kılar.
- Ölçümler: DNSMOS/süre/durağan saniye/hareket ölçülemedi (bölüm üretilmedi). Bölüm 3 senaryosu hazır (bolum03/).
- Taha'ya Telegram ile tek erişim mesajı gönderildi.
- Sonraki koşu: önce `python uretim3d/on_kontrol.py`; TAMAM ise Bölüm 3, değilse aynı kayıt (yeni mesaj yok, 2 kez gitti).

## 11.12.2026 Cuma: Bölüm 3 (Şekiller: Kayıp Kapı) 3. KEZ YAYINLANMADI
- Neden: on_kontrol.py ENGEL (huggingface.co 403). Yazgı TTS yok; Whisper için openaipublic.azureedge.net ve modelscope da engelli. Kötü sesle yayın yapılmadı (1 numaralı şikayet).
- Uygulanan iyileştirme (kod, test edildi): birlestir2.py 9:16 DİKEY SAHNE KURULUMU (`"dikey": true`): Shorts artık 16:9'dan kırpılmıyor, karakterler/sembol dikey kadraja yeniden yerleşiyor (1080x1920).
- Ölçümler (13 sn sentetik ses testi): yatay 5,45 hareket/10 sn, durağan 3 sn, uzun durağan blok 0 (eski düzen bozulmadı); dikey 8,57/10 sn, durağan 1 sn, blok 0, neon 0. DNSMOS/süre: ölçülemedi (bölüm üretilmedi).
- Taha'ya Telegram ile tek erişim mesajı gönderildi (3. hafta üst üste).
- Sonraki koşu: önce `python uretim3d/on_kontrol.py`; TAMAM ise Bölüm 3 (uzun: birlestir2, Shorts: aynı senaryodan en iyi sahne `"dikey": true`).

## 15.12.2026 Salı: Bölüm 3 (Şekiller: Kayıp Kapı) 4. KEZ YAYINLANMADI
- Neden: on_kontrol.py ENGEL (huggingface.co 403). 'yazgi-yerel' dalı yok, PyPI'de yazgi-tts yok. Kötü sesle yayın yapılmadı (1 numaralı şikayet).
- Uygulanan iyileştirme (kod, test edildi): uretim3d/hf_katman.py: HyperFrames saydam kavram katmanı (sembol pop + süzülme + yaprak), birlestir2 çıktısına sahne zamanında bindirilir.
- Ölçümler (bolum02 12 sn kesit, 2 kavram): hareket 0,83 -> 2,50/10 sn; durağan 9 -> 8 sn; neon 0; senkron < 1 kare. DNSMOS/süre: ölçülemedi (bölüm üretilmedi).
- Taha'ya Telegram ile tek erişim mesajı (4. hafta).
- Sonraki koşu: önce `python uretim3d/on_kontrol.py`; TAMAM ise Bölüm 3: birlestir2 -> hf_katman (şekil anları) -> kalite_kapisi.

## 18.12.2026 Cuma: Bölüm 3 (Şekiller: Kayıp Kapı) 5. KEZ YAYINLANMADI
- Neden: on_kontrol.py ENGEL (huggingface.co 403, ağ politikası). 'yazgi-yerel' dalı yok. Kötü sesle yayın yapılmadı (1 numaralı şikayet: "Türkçe ses kötü").
- Uygulanan iyileştirme (kod, test edildi): uretim3d/arkaplan_yuva.py YENİ MEKÂN (kapısı kayıp yuvarlak kovuklu yuva ağacı + göl kenarı); bolum03/senaryo.json buna bağlandı. Blender'sız kurulum: `pip install bpy` (render 17 sn).
- Ölçümler (15,4 sn birlestir2 testi, bolum02 sesinden 4 replik): yuva 4,57 hareket/10 sn, durağan 3 sn, uzun blok 0, neon 0, senkron < 1 kare; aynı test çayırda 5,22/10 sn, durağan 4 sn. DNSMOS/süre: ölçülemedi (bölüm üretilmedi).
- Taha'ya Telegram ile tek erişim mesajı (5. hafta): ortam ağ ayarına huggingface.co izni veya 'yazgi-yerel' dalı.
- Sonraki koşu: önce `python uretim3d/on_kontrol.py`; TAMAM ise Bölüm 3: birlestir2 (yuva arka planı) -> hf_katman -> kalite_kapisi. Backlog 4 (yuva mekânında hareket 5+).
