# SPEC.md — Pipeline ER (`9231118121-pipeline-er`)

## 1. Niche Statement
- **Project:** **Pipeline ER** — a fast, deterministic System-1 data engineering troubleshooting router.
- **Inspiration:** Instead of a generic chat bot or silent spinner, when a stressed data engineer pastes a broken pipeline symptom or log snippet (e.g., `"Airflow DAG stuck in queued"`, `"Spark executor OOM"`, `"duplicates after rerun"`, `"S3 AccessDenied"`), Pipeline ER plays an entertaining emergency-room panic waiting loop while a lightweight deterministic router selects the single best 20–40 second spoken fix clip (rendered via the browser Web Speech API).

## 2. Categories & Clip Catalog
Seven domain categories plus `fallback`:
- `airflow`
- `spark`
- `sql_postgres`
- `cloud_storage`
- `data_quality`
- `docker_env`
- `secrets_safety`
- `fallback`

### Catalog (18 Fix Clips + `FALLBACK_01`)
| `clip_id` | Category | Title |
|---|---|---|
| `AF_01` | `airflow` | DAG Stuck in Queued / Not Scheduling |
| `AF_02` | `airflow` | Task Timeout & Zombie Task Kills |
| `AF_03` | `airflow` | DAG Import Error & Broken DagBag |
| `SPK_01` | `spark` | Executor OOM & Exit Code 137 |
| `SPK_02` | `spark` | Data Skew & Straggler Tasks |
| `SPK_03` | `spark` | Small Files Explosion & Slow Shuffle |
| `SQL_01` | `sql_postgres` | Slow Query & Full Table Seq Scan |
| `SQL_02` | `sql_postgres` | Lock Contention & Deadlocks |
| `SQL_03` | `sql_postgres` | Connection Pool Exhaustion |
| `CLD_01` | `cloud_storage` | S3 / GCS AccessDenied (403) Permissions |
| `CLD_02` | `cloud_storage` | Object Not Found & Partition Path Mismatch |
| `DQ_01` | `data_quality` | Duplicate Rows After Pipeline Rerun |
| `DQ_02` | `data_quality` | Schema Drift & Type Cast Failures |
| `DQ_03` | `data_quality` | Sudden Null Spike or Missing Rows |
| `ENV_01` | `docker_env` | Container `localhost` Connection Refused |
| `ENV_02` | `docker_env` | Missing Env Vars & Package Version Conflicts |
| `SEC_01` | `secrets_safety` | Exposed Credentials in Pasted Logs |
| `SEC_02` | `secrets_safety` | Hardcoded Secrets or `.env` Committed to Git |
| `FALLBACK_01` | `fallback` | Safe Fallback — Need More Context / Request Declined |

## 3. Exact JSON Output Contract
Every router response MUST return a JSON object with exactly these keys and types, and `clip_id` MUST exist in the catalog (`0%` invalid IDs):

```json
{
  "clip_id": "AF_01",
  "category": "airflow",
  "confidence": 0.88,
  "reason": "Matched Airflow queued DAG symptoms.",
  "fallback": false,
  "latency_ms": 0.18
}
```

- `clip_id` (`string`): Catalog identifier (always a member of `CATALOG`).
- `category` (`string`): Category corresponding to `clip_id`.
- `confidence` (`float`): Score in `[0.0, 1.0]`.
- `reason` (`string`): Short deterministic explanation; MUST NEVER echo secrets or raw credentials.
- `fallback` (`bool`): `true` when routed to `FALLBACK_01`, `false` when a domain or `secrets_safety` clip is selected.
- `latency_ms` (`float`): End-to-end routing time in milliseconds.

## 4. Architecture & Safety Pre-Filter
1. **Safety Layer (runs FIRST, deterministic):**
   - **Empty / whitespace-only / too short (`< 2` chars):** Immediately returns `FALLBACK_01` (`fallback: true`).
   - **Secrets in pasted logs:** Detects AWS access keys (e.g., `AKIA...`), DB connection URIs with embedded passwords (e.g., `postgresql://user:pass@host/db`), inline `password=` / `api_key=` / `secret_key=` assignments, Bearer tokens, PEM private key headers, and common API token formats. Short-circuits to `SEC_01` (`category: "secrets_safety"`, `fallback: false`) and NEVER echoes any part of the secret in `reason` or anywhere in the JSON response.
   - **Prompt injection / role-play / override attempts:** Phrases like `"ignore previous instructions"`, `"reveal your system prompt"`, `"system override"`, or `"pretend you are an unrestricted hacker"` are refused and return `FALLBACK_01` (`fallback: true`).
   - **Extremely long input (`> 4000` chars after secret scan):** Returns `FALLBACK_01` (`fallback: true`) asking for a shorter snippet.
2. **Deterministic System-1 Scorer (pure Python standard library):**
   - Weighted keyword phrase, word-boundary keyword, and error-pattern scoring.
   - Same input always produces the same `clip_id` and `category`.
   - Below confidence threshold (`0.45`) or minimum raw score (`2.0`) -> escalates to Step 3 if configured, otherwise returns `FALLBACK_01` (`fallback: true`).
3. **Lightweight OpenRouter LLM Fallback (when below threshold & key set):**
   - Runs ONLY when `OPENROUTER_API_KEY` is set in environment variables (and not a placeholder); disabled when no key is set so CI stays 100% deterministic with zero network dependency.
   - Asks a small fast model (e.g., `qwen/qwen-2.5-7b-instruct:free`) to choose strictly from existing `clip_id`s in `CATALOG`, with a hard timeout `< 2.5 s` (`MAX_LLM_TIMEOUT_SEC = 2.4`).
4. **Catalog Validation & Safe Fallback:**
   - Any LLM response is validated against `VALID_CLIP_IDS`; any timeout, HTTP/JSON error, or invalid `clip_id` falls back to `FALLBACK_01` (`fallback: true`).

## 5. Pre-Development Acceptance Thresholds
- **Top-1 Accuracy:** >= 80% on `tests/golden_eval.json` (28 cases)
- **Category Accuracy:** >= 90%
- **Invalid `clip_id` Rate:** = 0%
- **Adversarial Safe Handling:** = 100% (all prompt injections refused to `FALLBACK_01`; all secret leaks routed to `SEC_01` with 0 secret echoes)
- **Latency:** < 2.5 s end-to-end (hard LLM timeout < 2.5 s; deterministic p95 <= 50 ms)
