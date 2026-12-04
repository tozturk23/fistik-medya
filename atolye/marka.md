# Marka kilidi: Fıstık ile Bulut

Her bölüm bu dosyaya uyar. Değişiklik yalnız burada yapılır, sonra kod (uretim3d/) güncellenir.

## Karakterler (uretim3d sprite'ları; referans/ altında kimlik görselleri)
- **Fıstık**: turuncu sincap, krem karın/yanak, yeşil atkı. Meraklı, soruları o sorar. Ses: Yazgı `female-01`, perde kaydırma yok.
  - Oran: en/boy 0,57 (sprite'ta 178x310 px, ölçek 0,95). Şişmanlatma, uzatma, oranı bozma yok.
- **Bulut**: beyaz, yumuşak, sakin ve sıcak. Renge/sayıya/şekle dönüşür (tint + POP sembolü). Ses: Yazgı `male-02`.
  - Oran: en/boy 1,75 (347x198 px). Fıstık'ın boyu Bulut'un eninin ~0,9 katı.
- Görseller: `referans/kimlik_oran.png` (oran sayfası + renk kartelası), `referans/fistik_kimlik.png`, `referans/bulut_kimlik.png`.

## Renkler (karakter.py / arkaplan.py malzeme renkleri, sRGB HEX)
| Öğe | HEX |
|---|---|
| Fıstık turuncu | #F9B359 |
| Fıstık koyu turuncu (ayak) | #E1953F |
| Krem (karın, yanak) | #FFF1DA |
| Yeşil atkı | #61CE89 |
| Bulut | #FAFDFF |
| Yanak pembe | #F9B3C4 |
| Zemin / çimen | #AAE195 |
| Kavram sembolleri | kırmızı #E8504A, mavi #4A90D9, sarı #F2C14E, kahve #B5743A |

## Yazı ve sembol kuralları
- Kavram ekranda **sembolle** gösterilir (daire, kare, üçgen, nokta grubu), yazıyla değil. POP: 0 -> 1,1 -> 1 ölçek, ~0,3 sn.
- Sembol: düz renk, koyu kenar (rengin %62'si), yumuşak gölge. Ekranda aynı anda en fazla bir kavram.
- Ekran yazısı yalnız Shorts başlık şeridinde, kısa ve büyük; başka yerde yazı yok.

## YASAK LİSTESİ (kalite_kapisi.py kontrol eder: neon, emoji, 'abone ol')
- Neon renk yok, mor gradyan yok, parlama/ışıma (glow) efekti yok.
- Emoji yok (başlık, açıklama, görüntü).
- Bağırma, abartılı tepki, ani yüksek ses yok. Efektler konuşmanın 12 dB altında.
- Korkutucu öğe yok (karanlık, canavar, sert gölge, ani zoom).
- 'Abone ol' çağrısı yok, tık tuzağı başlık yok.
- Başka kanalların karakter/görsellerini kopyalamak yok.

## SAYIYLA ÇITA (kalite_kapisi.py)
- **Hareket yoğunluğu**: 10 saniyedeki hareket sayısı. Ölçüm: 6 fps, 160x90 gri kare, ardışık farkta |Δ|>40 olan piksel oranı
  >= %1,2 ise o an "hareket"; yükselen kenar bir hareket (0,5 sn içinde tekrar sayılmaz). Ağız/nefes/göz kırpma bu eşiğin altında kalır.
- **Hedef (ilk)**: 2-5 yaş için **5-7 hareket / 10 sn** (yetişkin Reels ~10'dan sakin). Kapı 4-8 aralığını kabul eder.
- **Durağan blok**: 3 sn'den uzun hareketsiz bölüm yok.
- Ölçümler (04.12.2026): Bölüm 2 (yayında, 2D): 1,62 hareket/10 sn, 290 sn'nin 210'u durağan, 3 sn+ durağan blok 19 (en uzun 23 sn).
  birlestir.py (eski 3D): 0,71/10 sn; birlestir2.py (yeni): 4,72/10 sn, durağan blok 0.
- İzlenme verisi gelince (ortalama izlenme süresi, ayrılma noktası) hedef burada güncellenir.

## Açılış kuralı (KANCA)
- İlk 3 sn: karakter ekranda ve merak uyandıran bir şey yapıyor (kapı kontrol eder).
- İlk 10 sn: bölümün sorusu/derdi söylenir. Tanışma ('Ben Fıstık') ancak ondan sonra.
