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
