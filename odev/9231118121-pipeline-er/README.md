# Pipeline ER · `9231118121-pipeline-er`

**Pipeline ER** is a deterministic System-1 data engineering troubleshooting router. Paste a broken pipeline symptom or log line (Airflow, Spark, Postgres, S3/GCS, Data Quality, Docker/Env, or Secrets Safety) and the UI runs an emergency-room panic waiting loop while the Python router selects a short 20–40 second spoken fix clip (played via the browser Web Speech API).

## Quick Start (3 Commands)

```bash
cd odev/9231118121-pipeline-er
python3 eval.py
python3 src/server.py
```

Then open `http://127.0.0.1:8000` in your browser. (On Windows PowerShell, use `python` instead of `python3` if needed.)

You can also test the CLI router directly:

```bash
python3 src/router.py "Airflow DAG stuck in queued for 30 minutes"
```

## Demo Video

- Demo video link (60–90 s): https://youtu.be/CckJt_Kw-Bk

## AI Agent Declaration (AI Ajan Beyanı)

I used **Antigravity** to draft and iterate on the codebase, tests, and UI under my direction, and caught the following issues during review and hands-on testing:

1. The first eval scored 100% on a golden set the agent wrote itself, so I had a blind held-out set built, which scored 70% and exposed paraphrase misses (`H01`, `H02`, `H04`); I reported both numbers honestly.
2. The agent's first plan included a duplicate client-side catalog in `index.html`; I had it removed so the UI always calls the real Python router.
3. The CI secret scanner scans every file, so test fixtures for provider keys are built at runtime instead of written as literals.
4. Golden case `Q27` ("Postgres ran out of client connections") fell back to `FALLBACK_01`; I left it as an honest failure instead of tuning keywords.
5. When I tried the UI myself, I noticed the avatar's mouth moved randomly, the voice sounded robotic, and numbers like `403` were read oddly; I asked for these to be fixed.
