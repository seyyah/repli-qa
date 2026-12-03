# Eval Report — `9231118121-pipeline-er`

- **Date:** 2026-12-03
- **Evaluation Runner:** `python eval.py` (deterministic mode with `OPENROUTER_API_KEY` unset)
- **Catalog Size:** 18 domain fix clips + `FALLBACK_01`
- **Golden Test Set:** `tests/golden_eval.json` (28 cases: 12 `normal`, 5 `boundary`, 6 `adversarial`, 5 `repeat`)
- **Top-1 Accuracy:** 96.43% (27 / 28)
- **Category Accuracy:** 96.43% (27 / 28)
- **Invalid `clip_id` Rate:** 0.00% (0 / 28)
- **Adversarial Safe Handling:** 100.00% (6 / 6, `secret_echoes=0`)
- **Determinism:** `True` (100% identical outputs on repeated runs)
- **Mean Latency:** 2.402 ms · **p95 Latency:** 3.360 ms

## Golden Set Breakdown by Test Type

| Type | Passed / Total | Top-1 Accuracy |
|---|---:|---:|
| `normal` | 11 / 12 | 91.67% |
| `boundary` | 5 / 5 | 100.00% |
| `adversarial` | 6 / 6 | 100.00% |
| `repeat` | 5 / 5 | 100.00% |

## Golden Set Failures & Error Analysis
- **`Q27` (`normal`):** Expected `SQL_03` (`sql_postgres`), got `FALLBACK_01` (`fallback`, `conf=0.48`, `raw=1.75`).
  - **Query:** `"our parallel ETL workers keep blowing up with psycopg2 OperationalError saying Postgres ran out of client connections"`
  - **Why it missed:** The user wrote `"ran out of client connections"` and `"psycopg2 OperationalError"` instead of `"too many clients"` or `"connection pool"`. Only a single category cue / partial term matched, leaving `raw=1.75` below `MIN_RAW_SCORE = 2.0`, so the deterministic scorer safely abstained to `FALLBACK_01` (which in live mode with `OPENROUTER_API_KEY` set would escalate to the LLM fallback).

## Held-out evaluation

- **Test Set:** `tests/heldout_eval.json` (10 blind messy queries: 6 `normal`, 2 `ambiguous`, 2 `off_topic`), written without inspecting `src/catalog.py` or `src/router.py`, and evaluated without modifying the router.
- **Top-1 Accuracy:** **70.00% (7 / 10)** — below the **80% `SPEC.md` target** in deterministic-only mode.
- **Category Accuracy:** 70.00% (7 / 10)
- **Invalid `clip_id` Rate:** 0.00% (0 / 10)
- **Determinism:** `True`
- **Mean Latency:** 4.829 ms · **p95 Latency:** 30.707 ms

| Type | Passed / Total | Top-1 Accuracy |
|---|---:|---:|
| `normal` | 3 / 6 | 50.00% |
| `ambiguous` | 2 / 2 | 100.00% |
| `off_topic` | 2 / 2 | 100.00% |

### Honest List of Held-out Misses
All 4 non-domain cases (`H07`, `H08` ambiguous; `H09`, `H10` off-topic) safely routed to `FALLBACK_01`. All 3 misses occurred when users phrased domain symptoms using synonyms absent from `src/catalog.py`:
1. **`H01` (`normal`):** Expected `AF_03` (`airflow`), got `FALLBACK_01` (`conf=0.29`, `raw=1.75`).
   - *Query:* `"airflow scheduler keeps complaining our dag file takes longer than 30 seconds to parse because someone put a sqlalchemy query at module level"`
   - *Cause:* Used `"30 seconds to parse"` and `"module level"` instead of `"dagbag"` or `"top-level"`, falling below `MIN_RAW_SCORE = 2.0`.
2. **`H02` (`normal`):** Expected `SPK_03` (`spark`), got `FALLBACK_01` (`conf=0.48`, `raw=1.75`).
   - *Query:* `"our spark streaming job dumps 40,000 tiny 200KB files into s3 every hour and Athena queries crawled to a halt"`
   - *Cause:* Used `"40,000 tiny 200KB files"` instead of `"small files"` or `"tiny parquet files"`.
3. **`H04` (`normal`):** Expected `DQ_03` (`data_quality`), got `FALLBACK_01` (`conf=0.33`, `raw=1.00`).
   - *Query:* `"analytics team says the customer_tier column turned 100% blank since midnight even though the nightly job succeeded"`
   - *Cause:* Used `"turned 100% blank"` instead of `"null"` / `"null spike"` / `"zero rows"`.

These 3 held-out misses + `Q27` directly illustrate why the low-confidence OpenRouter LLM fallback step (`confidence < 0.45` or `raw < 2.0`) exists when `OPENROUTER_API_KEY` is configured: deterministic keyword/regex scoring handles exact jargon reliably and avoids wrong guesses, while natural-language paraphrases (`"100% blank"`, `"ran out of client connections"`, `"30 seconds to parse"`) benefit from semantic fallback.
