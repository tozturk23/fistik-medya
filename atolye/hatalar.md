# Hatalar

Her yeni hata tarihiyle. Yazmadan önce ara: aynı hata ikinci kez yazılıyorsa KAPI (kod kontrolü) açılır ve satıra eklenir.

- 04.12.2026: Bölüm 2'de 3 sn'den uzun durağan bloklar (19 blok, en uzun 23 sn; 1,62 hareket/10 sn). -> Kapı zaten açıldı: kalite_kapisi.py hareket puanı.
- 04.12.2026: Bulut ortamında huggingface.co ağ politikasıyla engelli (403). Yazgı TTS (ve faster-whisper modelleri) indirilemedi; Bölüm 3 üretilemedi. Taha'ya Telegram ile erişim isteği gitti. Tekrarlarsa: Yazgı tekerleği ve ağırlıklarını (Apache-2.0) depoya veya GitHub release'e koyma kapısı.
- 08.12.2026: huggingface.co yine engelli (403, 2. kayıt). -> KAPI AÇILDI: uretim3d/on_kontrol.py (üretimden önce zorunlu; Yazgı yerel kopya / 'yazgi-yerel' dalı / HF sırayla denenir, hiçbiri yoksa çıkış 1, bölüm üretilmez). Kalıcı çözüm Taha'da: ortam ağ politikasında huggingface.co izni VEYA Yazgı tekerleği+ağırlıklarını depoda 'yazgi-yerel' dalına koymak.
- 11.12.2026: huggingface.co 3. kez engelli (403); openaipublic.azureedge.net (Whisper) ve modelscope da engelli. Kapı (on_kontrol.py) doğru çalıştı: çıkış 1, üretim başlamadı. Yeni kapı gerekmiyor; çözüm Taha'da (ağ izni veya 'yazgi-yerel' dalı).
- 15.12.2026: huggingface.co 4. kez engelli (403). Kapı doğru çalıştı (çıkış 1). Yeni kapı yok; çözüm Taha'da.
- 18.12.2026: huggingface.co 5. kez engelli (403). Kapı doğru çalıştı (çıkış 1). Yeni kapı yok; çözüm Taha'da (ortam ağ izni).
