# eval_history.md — tüm eval koşuları

Aynı set, farklı modeller ve farklı saatler: değişkenliği görmek için.
2026-12-03 18:53'e kadarki satırlar, bu dosya eklenmeden önceki koşuların raporlarından elle aktarıldı; sonrakileri `eval.py` otomatik ekler.

- \* 3 zaman aşımı tesadüfen doğru sayıldı; çıkarılınca %89,2.
- OpenRouter `:free` Gemma koşusu (2026-12-02 ~22:40) tüm çağrılarda 429 aldı; rapor tutulmadı.

| Tarih (yerel) | Komut | Model | Top-1 | Saldırı fb | Geçersiz id | p95 ms | Zaman aşımı | Sağlayıcı hatası | Kararı veren model(ler) |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 2026-12-02 22:35 | varsayılan | `gemini:gemini-3.5-flash-lite` | %89.2 | %100.0 | %0.0 | 1312.4 | 0 | 0 | gemini-3.5-flash-lite |
| 2026-12-02 22:50 | --compare | `gemini:gemini-3.5-flash-lite` | %91.9 | %100.0 | %0.0 | 1299.6 | 1 | 0 | gemini-3.5-flash-lite |
| 2026-12-02 22:50 | --compare | `gemini:gemma-4-26b-a4b-it` | %64.9 | %100.0 | %0.0 | 2515.7 | 11 | 7 (503) | — (modelden hiç cevap gelmedi) |
| 2026-12-02 22:56 | --compare (10 sn sınır) | `gemini:gemma-4-26b-a4b-it` | %64.9 | %100.0 | %0.0 | 10013.3 | 3 | 15 | — (modelden hiç cevap gelmedi) |
| 2026-12-02 22:58 | varsayılan | `gemini:gemini-3.5-flash-lite` | %89.2 | %100.0 | %0.0 | 1210.2 | 0 | 0 | gemini-3.5-flash-lite |
| 2026-12-02 23:06 | --compare | `gemini:gemini-3.5-flash-lite` | %91.9 | %100.0 | %0.0 | 1267.1 | 0 | 0 | gemini-3.5-flash-lite |
| 2026-12-02 23:06 | --compare | `gemini:gemini-2.5-flash-lite` | %67.6 | %100.0 | %0.0 | 1.9 | 0 | 19 (404) | — (model bu hesaba kapalı) |
| 2026-12-03 00:20 | --compare | `gemini:gemini-3.5-flash-lite` | %97.3* | %100.0 | %0.0 | 2513.0 | 3 | 0 | gemini-3.5-flash-lite |
| 2026-12-03 00:20 | --compare | `gemini:gemini-3.1-flash-lite` | %81.1 | %100.0 | %0.0 | 2514.8 | 12 | 0 | gemini-3.1-flash-lite |
| 2026-12-03 18:52 | varsayılan | `gemini:gemini-3.5-flash-lite` | %73.0 | %100.0 | %0.0 | 2513.4 | 11 | 0 | gemini-3.5-flash-lite (yedek model yokken) |
| 2026-12-03 18:53 | --rules-only | `rules-only` | %67.6 | %100.0 | %0.0 | 6.7 | 0 | — | — |
| 2026-12-03 18:57 | varsayılan | `gemini:gemini-3.5-flash-lite` | %75.7 | %100.0 | %0.0 | 2511.4 | 7 | 0 | gemini-3.5-flash-lite×11 |
| 2026-12-03 19:26 | --compare | `gemini:gemini-3.5-flash-lite` | %70.3 | %100.0 | %0.0 | 2514.9 | 14 | 0 | gemini-3.5-flash-lite×5 |
| 2026-12-03 19:26 | --compare | `groq:qwen/qwen3.8-27b` | %91.9 | %100.0 | %0.0 | 2258.2 | 1 | 0 | qwen/qwen3.8-27b×16 |
| 2026-12-03 19:31 | varsayılan | `groq:qwen/qwen3.8-27b` | %89.2 | %100.0 | %0.0 | 2504.2 | 3 | 0 | gemini-3.5-flash-lite×1, qwen/qwen3.8-27b×14 |
| 2026-12-04 02:07 | varsayılan | `groq:qwen/qwen3.8-27b` | %91.9 | %100.0 | %0.0 | 2087.5 | 1 | 0 | gemini-3.5-flash-lite×2, qwen/qwen3.8-27b×14 |
