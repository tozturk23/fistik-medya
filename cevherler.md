# Cevherler (en yeni üstte)

## Açılışta soru kancası (ters sıra) + 30 sn boyunca durağan görüntü bulgusu (2026-12-01)
Ne: Bölüm 2'nin ilk 30 sn'sini, sahnedeki soru ("Kaç tane fındık lazım? / Beş ne kadar?") 8 sn'lik kanca olarak başa alıp yeniden kurguladık.
Neden değerli: Kanal stratejisi taramasına göre MFK'da bitiş ekranı/kart yok, tutma yalnızca videonun içinden gelir; ilk 30 sn düşüşü kritik (hipotez, çocuk kanalı için kanıtlı değil).
Denendi mi, sonuç: DENENDİ, İŞE YARADIĞI KANITLANAMADI. Kontrolcü: teknik olarak sağlam, ama sadece sıra değişikliği; kanca görsel olarak zayıf (soru metni okunmuyor, 0-7 sn durağan, birleşmede 0,35 sn ölü sessizlik). Asıl somut bulgu: ilk 30 sn'de her iki sürümde de sahne değişimi yok (karakter neredeyse aynı pozda) => görsel çeşitlilik düşük, bu gerçek bir kalite açığı.
Örnek dosyası: ornekler/2026-12-01/once_ilk30sn.mp4, sonra_kancali_acilis30sn.mp4, once_sonra_kareler.png
Kaynak: https://outlierkit.com/resources/youtube-hooks-and-retention/ (genel YouTube, tek satıcı), https://support.google.com/youtube/answer/9632097 (MFK kısıtları)

## Aday (denenemedi): FreyaTTS-small ikinci Türkçe ses (2026-12-01)
Ne: Apache-2.0, 183M, CPU'da çalışır; seed konuşmacıyı seçiyor (farklı seed = farklı kişi), duygu/klonlama yok.
Durum: Kurulum yapıldı ama üçüncü taraf model kodunu çalıştırma izni sistem tarafından reddedildi; DENENMEDİ. Yarın izin/yol bulunursa: aynı cümle Yazgı vs Freya seed 1-3 (DNSMOS + Whisper).
Kaynak: https://huggingface.co/freyavoice/freya-tts , https://github.com/freyavoiceai/FreyaTTS
