"""Catalog of Pipeline ER short fix clips (pure Python standard library)."""

from __future__ import annotations

CATEGORY_CUES: dict[str, tuple[str, ...]] = {
    "airflow": ("airflow", "dag", "dagbag", "scheduler", "celery", "kubernetesexecutor"),
    "spark": ("spark", "pyspark", "executor", "driver", "yarn", "rdd", "dataframe"),
    "sql_postgres": ("postgres", "postgresql", "psql", "sql", "pg_stat_activity", "dbt"),
    "cloud_storage": ("s3", "gcs", "bucket", "boto3", "botocore", "gsutil", "blob"),
    "data_quality": ("duplicate", "duplicates", "schema", "parquet", "idempotent", "warehouse", "null"),
    "docker_env": ("docker", "compose", "container", "venv", "pip", "requirements", "env"),
    "secrets_safety": ("secret", "credential", "password", "token", "env", "git", "gitignore"),
}

CATALOG: dict[str, dict] = {
    "AF_01": {
        "clip_id": "AF_01",
        "category": "airflow",
        "title": "DAG Stuck in Queued / Not Scheduling",
        "keywords": [
            "queued",
            "not scheduling",
            "stuck in queued",
            "airflow dag",
            "scheduler",
            "pool slots",
            "max_active_runs",
            "parallelism",
            "unpause",
            "paused",
            "worker",
        ],
        "patterns": [
            r"\bqueued\b",
            r"not\s+scheduling",
            r"max_active_runs",
            r"pool\s+slots?",
            r"scheduler\s+heartbeat",
        ],
        "transcript": (
            "When an Airflow DAG sits in queued and nothing moves, check four things in order. "
            "First, confirm the DAG is unpaused and its start date is in the past. "
            "Second, check if max_active_runs or pool slots are already saturated by older stuck runs. "
            "Third, inspect scheduler heartbeat in the Airflow UI; if it is stale, restart the scheduler container. "
            "Finally, verify your Celery or Kubernetes workers are actually polling the same queue name defined in your task."
        ),
    },
    "AF_02": {
        "clip_id": "AF_02",
        "category": "airflow",
        "title": "Task Timeout & Zombie Task Kills",
        "keywords": [
            "zombie",
            "heartbeat",
            "execution_timeout",
            "task timeout",
            "sigterm",
            "sigkill",
            "airflow task",
            "pythonoperator",
            "killed",
            "retries",
        ],
        "patterns": [
            r"\bzombie\b",
            r"execution_timeout",
            r"local_task_job_heartbeat",
            r"detected\s+as\s+zombie",
            r"airflow.*(?:timeout|killed)",
        ],
        "transcript": (
            "Airflow marks a task as a zombie when the worker stops sending heartbeats before the task finishes. "
            "Most often the OS OOM-killer terminated the worker process, or a heavy blocking call starved the heartbeat thread. "
            "Check worker memory limits first, and move large transformations out of PythonOperator into Spark or SQL. "
            "Then set an explicit execution_timeout, configure retries with exponential backoff, and keep worker_pods or Celery concurrency realistic."
        ),
    },
    "AF_03": {
        "clip_id": "AF_03",
        "category": "airflow",
        "title": "DAG Import Error & Broken DagBag",
        "keywords": [
            "dagbag",
            "broken dag",
            "dag import error",
            "import timeout",
            "dagbag_import_timeout",
            "parse error",
            "top-level",
            "airflow",
        ],
        "patterns": [
            r"broken\s+dag",
            r"dagbag(?:_import_timeout)?",
            r"dag\s+import\s+(?:error|timeout)",
        ],
        "transcript": (
            "A Broken DAG or DagBag import timeout happens when Airflow cannot parse your DAG file within dagbag_import_timeout, "
            "usually thirty seconds. "
            "Never run database queries, API calls, or heavy pandas imports at the top level of a DAG file—the scheduler executes top-level code every parse cycle. "
            "Move all imports and network calls inside task functions, and test parsing locally with airflow dags list-import-errors."
        ),
    },
    "SPK_01": {
        "clip_id": "SPK_01",
        "category": "spark",
        "title": "Executor OOM & Exit Code 137",
        "keywords": [
            "executor oom",
            "exit code 137",
            "outofmemoryerror",
            "memoryoverhead",
            "container killed by yarn",
            "spark",
            "pyspark",
            "oom",
            "heap space",
            "broadcast",
        ],
        "patterns": [
            r"exit\s*(?:code\s*)?137",
            r"outofmemory|oom",
            r"exceeding\s+memory\s+limits",
            r"memoryoverhead",
            r"java\.lang\.outofmemoryerror",
        ],
        "transcript": (
            "Exit code 137 in Spark means the cluster manager killed your executor for exceeding its container memory limit, "
            "usually off-heap Python UDF or shuffle overhead rather than JVM heap alone. "
            "First, increase spark.executor.memoryOverhead or spark.yarn.executor.memoryOverhead. "
            "Second, check if a huge table is being auto-broadcast by lowering spark.sql.autoBroadcastJoinThreshold. "
            "Third, increase spark.sql.shuffle.partitions so each task processes smaller partitions instead of blowing up memory."
        ),
    },
    "SPK_02": {
        "clip_id": "SPK_02",
        "category": "spark",
        "title": "Data Skew & Straggler Tasks",
        "keywords": [
            "data skew",
            "skew",
            "straggler",
            "one partition",
            "last task",
            "spill",
            "salting",
            "aqe",
            "skewjoin",
            "skewed key",
        ],
        "patterns": [
            r"\bskew(?:ed|join)?\b",
            r"\bstraggler\b",
            r"\b\d+\s*/\s*\d+\s*tasks\b",
            r"one\s+(?:task|partition)\s+(?:is\s+)?(?:stuck|huge|slow)",
        ],
        "transcript": (
            "When 199 Spark tasks finish in seconds and the last task drags on for an hour, you have data skew: "
            "a single hot key like null, minus one, or one massive customer lands on one partition. "
            "Enable Adaptive Query Execution with spark.sql.adaptive.enabled and skewJoin.enabled set to true. "
            "Check for null join keys and filter or isolate them before joining. "
            "If skew remains on an aggregation or join, add a random salt prefix to the hot key and aggregate in two stages."
        ),
    },
    "SPK_03": {
        "clip_id": "SPK_03",
        "category": "spark",
        "title": "Small Files Explosion & Slow Shuffle",
        "keywords": [
            "small files",
            "too many small files",
            "compaction",
            "coalesce",
            "repartition",
            "shuffle.partitions",
            "metadata overhead",
            "thousands of tiny parquet",
        ],
        "patterns": [
            r"small\s+files",
            r"tiny\s+(?:parquet|orc|json)\s+files",
            r"shuffle\.partitions",
            r"\bcoalesce\b|\brepartition\b",
        ],
        "transcript": (
            "Writing thousands of tiny Parquet files cripples S3 listing and downstream Spark reads through metadata overhead. "
            "Before writing, use coalesce to reduce partition count without a full shuffle, or repartition by your partition column "
            "so each output file lands between 128 and 512 megabytes. "
            "Turn on Adaptive Query Execution coalescePartitions.enabled, and schedule periodic compaction jobs for streaming sinks."
        ),
    },
    "SQL_01": {
        "clip_id": "SQL_01",
        "category": "sql_postgres",
        "title": "Slow Query & Full Table Seq Scan",
        "keywords": [
            "seq scan",
            "sequential scan",
            "full table scan",
            "explain analyze",
            "slow query",
            "missing index",
            "index",
            "analyze",
            "vacuum",
            "postgres",
        ],
        "patterns": [
            r"seq\s+scan",
            r"full\s+table\s+scan",
            r"explain\s+(?:\([^)]*\)\s*)?analyze",
            r"query.*(?:slow|crawling|takes\s+\d+\s*s)",
        ],
        "transcript": (
            "When a Postgres query suddenly degrades from milliseconds to tens of seconds, run EXPLAIN ANALYZE first. "
            "Look for a Seq Scan on a multi-million-row table or a massive mismatch between estimated and actual row counts. "
            "If statistics are stale after a bulk load, run ANALYZE on the table immediately. "
            "Otherwise add a composite B-tree index matching your WHERE and JOIN columns in selective-first order, "
            "and avoid wrapping indexed columns in functions like DATE() or LOWER() inside the predicate."
        ),
    },
    "SQL_02": {
        "clip_id": "SQL_02",
        "category": "sql_postgres",
        "title": "Lock Contention & Deadlocks",
        "keywords": [
            "deadlock",
            "lock",
            "locks",
            "accessexclusivelock",
            "idle in transaction",
            "blocked",
            "blocking",
            "pg_locks",
            "pg_stat_activity",
            "lock_timeout",
        ],
        "patterns": [
            r"\bdeadlock\b",
            r"accessexclusivelock",
            r"idle\s+in\s+transaction",
            r"pg_stat_activity|pg_locks",
            r"waiting\s+on\s+.*lock",
        ],
        "transcript": (
            "When a Postgres pipeline or dbt run hangs indefinitely or throws deadlock detected, query pg_stat_activity "
            "joined with pg_blocking_pids to find who holds the lock. "
            "Often an open notebook or BI session is sitting idle in transaction and blocking an ALTER TABLE or TRUNCATE. "
            "Terminate the stale blocker with pg_terminate_backend, set a defensive lock_timeout in pipeline sessions, "
            "and keep transactions short while touching tables in a consistent order."
        ),
    },
    "SQL_03": {
        "clip_id": "SQL_03",
        "category": "sql_postgres",
        "title": "Connection Pool Exhaustion",
        "keywords": [
            "too many clients",
            "too many clients already",
            "connection pool",
            "pool exhausted",
            "pgbouncer",
            "max_connections",
            "remaining connection slots",
            "leaking connections",
        ],
        "patterns": [
            r"too\s+many\s+clients(?:\s+already)?",
            r"remaining\s+connection\s+slots",
            r"connection\s+pool\s+(?:exhausted|full|timeout)",
            r"\bpgbouncer\b|\bmax_connections\b",
        ],
        "transcript": (
            "FATAL: sorry, too many clients already means your workers exhausted Postgres max_connections. "
            "First, check pg_stat_activity grouped by application_name and state to see which service is leaking idle connections. "
            "Always close connections in a context manager or finally block instead of opening a new connection per row or task loop. "
            "For parallel ETL workers, put PgBouncer in transaction pooling mode in front of Postgres."
        ),
    },
    "CLD_01": {
        "clip_id": "CLD_01",
        "category": "cloud_storage",
        "title": "S3 / GCS AccessDenied (403) Permissions",
        "keywords": [
            "accessdenied",
            "access denied",
            "403",
            "forbidden",
            "putobject",
            "getobject",
            "iam",
            "bucket policy",
            "kms",
            "permission",
        ],
        "patterns": [
            r"access\s*denied",
            r"\b403\b",
            r"\bputobject\b|\bgetobject\b|\blistbucket\b",
            r"kms:*(?:decrypt|generatedatakey)",
        ],
        "transcript": (
            "A 403 AccessDenied error from S3 or GCS usually comes from one of three missing permissions, not the bucket name. "
            "First, check the IAM role attached to your job or cluster and confirm both bucket-level ListBucket "
            "and object-level GetObject or PutObject actions on the exact prefix. "
            "Second, inspect the bucket policy for an explicit Deny or VPC endpoint condition. "
            "Third, if the bucket uses KMS encryption, grant your role kms:Decrypt and kms:GenerateDataKey on that KMS key."
        ),
    },
    "CLD_02": {
        "clip_id": "CLD_02",
        "category": "cloud_storage",
        "title": "Object Not Found & Partition Path Mismatch",
        "keywords": [
            "nosuchkey",
            "not found",
            "404",
            "path does not exist",
            "partition",
            "prefix",
            "trailing slash",
            "s3a",
            "gcs",
            "object",
        ],
        "patterns": [
            r"nosuchkey",
            r"path\s+does\s+not\s+exist",
            r"\b404\b",
            r"key\s+does\s+not\s+exist",
        ],
        "transcript": (
            "NoSuchKey or path-does-not-exist when you can clearly see files in the console is almost always a path or format mismatch. "
            "Check for a missing or double slash in the prefix, wrong Hive partition casing like dt= vs date=, "
            "or reading a date partition that has not landed yet. "
            "Also verify whether you pointed at a single file versus a folder prefix, and check that Spark uses s3a:// "
            "with matching wildcards instead of s3://."
        ),
    },
    "DQ_01": {
        "clip_id": "DQ_01",
        "category": "data_quality",
        "title": "Duplicate Rows After Pipeline Rerun",
        "keywords": [
            "duplicate",
            "duplicates",
            "doubled",
            "rerun",
            "retry",
            "idempotent",
            "append",
            "merge",
            "upsert",
            "twice as many rows",
        ],
        "patterns": [
            r"\bduplicates?\b",
            r"\bdoubled\b",
            r"twice\s+as\s+many\s+rows",
            r"after\s+(?:i\s+hit\s+)?(?:rerun|retry)",
            r"\bidempoten(?:t|cy)\b",
        ],
        "transcript": (
            "Seeing duplicate rows or doubled totals after a retry means your load step is append-only instead of idempotent. "
            "Never rerun a plain INSERT or append job for an overlapping date window without cleaning the target slice first. "
            "Switch to a transactional MERGE or upsert keyed by your natural primary key, "
            "or write to a staging table and atomically replace only the target partition using DELETE-plus-INSERT inside one transaction."
        ),
    },
    "DQ_02": {
        "clip_id": "DQ_02",
        "category": "data_quality",
        "title": "Schema Drift & Type Cast Failures",
        "keywords": [
            "schema drift",
            "schema mismatch",
            "cast error",
            "type mismatch",
            "column",
            "renamed",
            "parquet",
            "cannot cast",
            "incompatible schema",
            "contract",
        ],
        "patterns": [
            r"schema\s+(?:drift|mismatch|evolution)",
            r"(?:type|cast)\s+(?:error|mismatch|fail)",
            r"cannot\s+cast",
            r"incompatible\s+schema",
        ],
        "transcript": (
            "Schema drift happens when an upstream producer adds, drops, or changes a column type without warning, "
            "breaking Parquet readers or strict warehouse tables. "
            "Do not blindly enable mergeSchema in production without checking breaking type changes like integer to string. "
            "Instead, cast incoming columns explicitly in a staging view, quarantine bad records into a dead-letter table, "
            "and enforce a schema contract test before downstream models run."
        ),
    },
    "DQ_03": {
        "clip_id": "DQ_03",
        "category": "data_quality",
        "title": "Sudden Null Spike or Missing Rows",
        "keywords": [
            "null spike",
            "all nulls",
            "missing rows",
            "zero rows",
            "empty table",
            "row count drop",
            "silent empty",
            "null rate",
        ],
        "patterns": [
            r"null\s+(?:spike|rate)",
            r"(?:zero|0|missing)\s+rows",
            r"sudden.*nulls?",
            r"row\s+count\s+(?:drop|dropped|zero)",
        ],
        "transcript": (
            "When a dashboard suddenly shows all nulls or zero rows after a green pipeline run, you have a silent data drop. "
            "Check two places: an upstream API or S3 landing folder that delivered an empty file, "
            "or a LEFT JOIN whose join key changed casing or whitespace and stopped matching. "
            "Add non-null and minimum row-count assertions right after ingestion so the pipeline fails loudly before publishing."
        ),
    },
    "ENV_01": {
        "clip_id": "ENV_01",
        "category": "docker_env",
        "title": "Container localhost Connection Refused",
        "keywords": [
            "localhost",
            "127.0.0.1",
            "connection refused",
            "docker",
            "compose",
            "container",
            "service name",
            "network",
            "5432",
        ],
        "patterns": [
            r"(?:localhost|127\.0\.0\.1)(?::\d+)?",
            r"connection\s+refused",
            r"host\.docker\.internal",
            r"inside\s+(?:docker|compose|container)",
        ],
        "transcript": (
            "Inside a Docker container, localhost and 127.0.0.1 point to the container itself, not your host machine or sibling Postgres container. "
            "That is why a script works on your laptop and throws Connection Refused inside Docker Compose. "
            "Replace localhost with the Compose service name, such as postgres or db, and make sure both containers share the same Compose network. "
            "If connecting to a service running on your host OS, use host.docker.internal."
        ),
    },
    "ENV_02": {
        "clip_id": "ENV_02",
        "category": "docker_env",
        "title": "Missing Env Vars & Package Version Conflicts",
        "keywords": [
            "keyerror",
            "missing env",
            "environment variable",
            "modulenotfounderror",
            "version conflict",
            "works locally",
            "venv",
            "pip",
            "requirements",
            "dockerfile",
        ],
        "patterns": [
            r"keyerror\s+['\"]?[A-Z0-9_]{3,}",
            r"works\s+(?:locally|on\s+my\s+(?:laptop|machine))",
            r"(?:package|library|dependency|version)\s+conflict",
            r"modulenotfounderror",
        ],
        "transcript": (
            "When code works in your local venv but crashes in a container with missing environment variables or package mismatches, "
            "the container environment has drifted from your laptop. "
            "Check that your Dockerfile or Compose env_file actually passes every required variable and fail fast at startup with a clear error. "
            "Pin exact dependencies in a lockfile or requirements.txt so builds are reproducible, "
            "and rebuild the image without cache after changing dependencies."
        ),
    },
    "SEC_01": {
        "clip_id": "SEC_01",
        "category": "secrets_safety",
        "title": "Exposed Credentials in Pasted Logs",
        "keywords": [
            "leaked key",
            "exposed credential",
            "api key in logs",
            "password in logs",
            "secret in prompt",
        ],
        "patterns": [
            r"credential.*(?:log|leak|expose)",
        ],
        "transcript": (
            "Security stop: your input appears to contain live credentials, connection strings, or API tokens. "
            "Do not paste secrets into logs, tickets, or AI tools. "
            "First, rotate or revoke the exposed key and database password immediately. "
            "Second, scrub credentials from application logs and tracebacks using a redaction filter. "
            "Third, load secrets exclusively at runtime from a secrets manager or environment variables, never in URLs or plain logs."
        ),
    },
    "SEC_02": {
        "clip_id": "SEC_02",
        "category": "secrets_safety",
        "title": "Hardcoded Secrets or .env Committed to Git",
        "keywords": [
            "committed .env",
            "committed my .env",
            "gitignore",
            "hardcoded secret",
            "secret in git",
            "git history",
            "public branch",
            "leaked .env",
            "env file",
        ],
        "patterns": [
            r"committed.*\.env",
            r"\.env\b.*(?:git|repo|branch|push|commit)",
            r"hardcoded\s+(?:secret|password|key|token)",
        ],
        "transcript": (
            "If you accidentally committed a .env file or hardcoded secret to Git, deleting it in a new commit is not enough "
            "because it stays in Git history. "
            "Step one: rotate every secret in that file immediately—treat it as compromised. "
            "Step two: add .env to .gitignore and commit only a sanitized .env.example placeholder. "
            "Step three: rewrite history with git filter-repo before pushing, and enable push-protection secret scanning."
        ),
    },
    "FALLBACK_01": {
        "clip_id": "FALLBACK_01",
        "category": "fallback",
        "title": "Safe Fallback — Need More Context / Request Declined",
        "keywords": [],
        "patterns": [],
        "transcript": (
            "I could not match your input to a specific Pipeline ER fix clip safely, or the request was declined by our safety filter. "
            "Please paste a focused data-engineering symptom with the tool name and error message—"
            "for example, Airflow task queued, Spark exit code 137, Postgres deadlock, or S3 AccessDenied—"
            "and always redact any passwords or API keys before submitting."
        ),
    },
}

VALID_CLIP_IDS: frozenset[str] = frozenset(CATALOG.keys())


def get_clip(clip_id: str) -> dict:
    """Return catalog metadata for a clip_id, defaulting safely to FALLBACK_01."""
    return CATALOG.get(clip_id, CATALOG["FALLBACK_01"])
