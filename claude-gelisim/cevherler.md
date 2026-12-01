# Claude gelişim cevherleri (en yeni üstte)

## Skill'e "Gotchas" bölümü + çalıştırma günlüğü (2026-12-01, [Doğrulandı])
Ne: Anthropic'in Claude Code ekibinden Thariq Shihipar'a göre bir skill'deki en değerli içerik "Gotchas" bölümüdür (Claude'un tekrar tekrar düştüğü hatalar). Ek: skill kendi çalıştırma günlüğünü (ör. standups.log) tutarak hafıza kazanır; ana SKILL.md kısa kalır, ayrıntı yan dosyalara açılır; skill çağrılınca devreye giren hook'lar eklenebilir.
Neden değerli: Taha'nın skill'leri (taha-genel-baglam, fistik-ile-bulut, ongoru-firsat) uzuyor ve aynı hatalar tekrar ediyor; "tekrar eden hata → kural" ilkesinin resmî karşılığı.
Nasıl uygularsın (tek somut adım): fistik-ile-bulut skill'inin sonuna "## Gotchas" başlığı aç ve son bölümlerde tekrar eden 3 hatayı (ör. ses cızırtısı, ücretli araç tuzağı) birer satır yaz.
Kaynak: https://claude.com/blog/lessons-from-building-claude-code-how-we-use-skills (3 Haziran 2026, kontrolcü sayfadan okudu)

## Skill'in `model:` alanı alt ajanın modelini değiştirmez (2026-12-01, [Doğrulandı])
Ne: Claude Code v2.1.330 (20 Kas 2026): "model" ayarı olan skill'ler (context: fork olanlar hariç) alt ajanları, fork'ları, compaction'ı ve /recap'i oturum modelinde bırakır.
Neden değerli: Komutan modunda "skill'e model yazdım, alt ajan ucuz modelde çalışır" varsayımı yanlış; maliyet ve model sapması buradan çıkar.
Nasıl uygularsın (tek somut adım): Alt ajan modelini skill'e değil, Agent çağrısındaki model parametresine (sonnet/haiku) yaz; komutan modu skill'indeki emir formatına "model:" satırı ekle.
Kaynak: https://code.claude.com/docs/en/changelog (v2.1.330, 20 Kas 2026)
