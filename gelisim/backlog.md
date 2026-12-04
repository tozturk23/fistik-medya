# Gelişim backlog

## SIRADAKİ 1-2 İYİLEŞTİRME
1. **Bölüm 3'ü birlestir2.py ile üret** (erişim açılınca): ses.tts (Yazgı) + müzik/efekt miksi (bolum02v2/ses_yazgi.py) birlestir2 çıktısına eklenecek; kalite_kapisi.py geçmeden yayın yok.
2. **Şekiller için yeni mekân**: arkaplan_cayir yerine yuva + göl kenarı arka planı (arkaplan.py'den türet; yuvaya kapı/pencere/çatı nesneleri girişi = nesne girişi hareketi).

## Durumlar
- [denendi-işe yarar, 04.12.2026 test] **HAREKET PUANI KAPISI**: uretim3d/kalite_kapisi.py. Saniye saniye kare farkı, 3 sn+ durağan blok = hata, 10 sn'deki hareket sayısı. birlestir2.py hareket ekler (konuşana yavaş kamera yakınlaşma/kayma, Fıstık zıplaması, Bulut salınımı, 1,9 sn hareketsizlikte kamera kayması). 42 sn test: önce 0,71/10 sn ve 3 durağan blok (en uzun 27 sn) -> sonra 4,72/10 sn, 0 blok. Gerçek bölümde doğrulanacak.
- [denendi-işe yarar, 04.12.2026 test] **KAVRAM POP VURGUSU**: birlestir2.py `pop` seçeneği; daire/kare/üçgen/nokta grubu 0->1,1->1 (0,3 sn), replik sonunda söner. Neon oranı 0.
- [ ] Hareket yoğunluğunu 5-7 bandının ortasına çek (test 4,72): nesne girişleri ve Bulut'un şekle dönüşme animasyonu (tint değil gerçek biçim) eklenince ölç.
- [ ] Whisper denetimi için HF'siz yol: openai-whisper (model indirme openaipublic) dene; faster-whisper HF'ye bağlı.
- [ ] 9:16 Shorts sahne kurulumu: birlestir2'ye W,H=1080x1920 düzeni (karakterler dikey yerleşim), 16:9'dan kırpma yok.

## Pazar görevi: lisans doğrula ve dene
- [ ] **Remotion** (remotion.dev): lisans belirsiz (şirketler için ücretli lisans olabilir) -> doğrula.
- [ ] **HyperFrames** (github.com/heygen-com/hyperframes): HTML'den video; lisans doğrulanacak.

## Elenen
- ElevenLabs: ücretsiz plan ticari kullanıma izin vermiyor.
- Banana Studio: ücretli API.
