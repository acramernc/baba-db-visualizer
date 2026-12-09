# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Querying a MySQL database through DuckDB from a Jupyter notebook. `db.py` holds all the logic; `explore.ipynb` is the working notebook that imports it.

## Commands

Windows, Python 3.11+ (`db.py` uses `tomllib`). Use the venv's interpreter.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\jupyter lab explore.ipynb
```

There is no build step, test suite or linter. To verify a change to `db.py`, import and call it with `.venv\Scripts\python`; this uses the real MySQL server configured in `secrets.toml`.

## Architecture

Two ways to reach the data, both returning a DuckDB connection:

- **Live:** `connect()` is an in-memory DuckDB with MySQL attached as `mysql_db`, read-only by default. Tables are `mysql_db.<schema>.<table>`, and every schema on the server is visible, system ones such as `sys` included.
- **Snapshot:** `copy_to_local()` copies the one database named in `secrets.toml` into `local.duckdb`, and `connect_local()` opens it. Tables need no prefix.

Constraints on `copy_to_local()`:

- It goes through `connect()` and hardcodes the `mysql_db` alias, so changing that default breaks it.
- It builds `local.duckdb.partial` and then replaces `local.duckdb`, so a failed run keeps the previous copy. Local edits are lost on every successful run.
- The replace fails on Windows while another connection (such as a notebook kernel) holds `local.duckdb` open.
- Views become tables; keys and indexes are not copied.

The first `connect()` on a machine downloads DuckDB's `mysql` extension.

## Credentials and data

- Credentials live in the gitignored `secrets.toml`, shaped like `secrets.example.toml`. A new required key goes in `REQUIRED_KEYS` and in the example file.
- `explore.ipynb` is committed with its outputs, so check them for credentials or sensitive rows before committing.
- After editing `db.py` or `explore.ipynb` on disk, an open notebook needs a kernel restart (for `db.py`) or a reload from disk (for the notebook).
