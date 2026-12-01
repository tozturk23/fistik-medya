# Claude gelişim bilgi notu (güncelleme: 2026-12-01)
## Model durumu
- [Doğrulandı] Opus 5.6 RESMÎ DEĞİL (1 Ara 2026): model listesinde claude-opus-5-6 yok. Güncel ID'ler: claude-fable-5-2, claude-opus-5-5, claude-sonnet-5-5, claude-haiku-5-5 (https://platform.claude.com/docs/en/about-claude/models/overview).
- [Doğrulandı] 30 Kas 2026: Opus 4.8'de fast mode kaldırıldı, Sonnet 4.5 API'den emekli (Sonnet 5.5'e geç). Opus 4.5 deprecated (23 Kas), kapanış 22 Oca 2027 (release notes).
- Fable 5.2/Mythos 5.2 (9 Kas): 1M bağlam, $8/$40 per MTok (release notes).
## Opus 5.6 ilk gün yapılacaklar
1) Model kartı + release notes oku. 2) Aynı 3 test görevini (yazı, kod/otomasyon, çok adımlı ajan) 5.5 vs 5.6 karşılaştır. 3) Effort'u işe göre seç. 4) Skill'lerdeki gereksiz talimatları temizle.
## Claude Code (v2.1.329-333, 19-30 Kas 2026; tek kaynak changelog)
- Scheduled task ve /loop 30 güne çıktı (oturum sürdükçe; eski görevler 7 günde biter). Bulut rutinlerine uygulanıp uygulanmadığı belirsiz.
- Yeni hook PreSkillShellCommand; Code Mode'da hatalı PreToolUse hook artık çağrıyı engellemez, engellemek için "onFailure":"block".
- Skill `model:` alt ajan modelini değiştirmez. MCP skill'leri `/` menüsünde (beta). REVIEW.md varsayılan daldan okunur.
## Açık
- Avenox GitHub (avenoxbeyin, avenoxskills) README'leri okunmadı; ileride metin olarak tara. Anthropic engineering yazıları (evals, long-running harness) tarihleri doğrulanmadı.
- 1 Ara anthropic.com/news "Announcements" yazısının başlığı görülemedi; yarın tekrar bak.
