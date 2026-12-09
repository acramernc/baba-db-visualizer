# baba db

Query a MySQL database through DuckDB from a Jupyter notebook.

## Setup (PowerShell)

Requires Python 3.11 or newer.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item secrets.example.toml secrets.toml
```

Fill in `secrets.toml` (gitignored), then start the notebook:

```powershell
.venv\Scripts\jupyter lab explore.ipynb
```

## Use

```python
from db import connect

con = connect()  # read-only; connect(read_only=False) to allow writes
con.sql("SELECT * FROM mysql_db.your_table LIMIT 10")
```

## Local copy

```python
from db import copy_to_local, connect_local

copy_to_local()  # snapshot MySQL into local.duckdb; rerun to refresh
local = connect_local()
local.sql("SELECT * FROM dow LIMIT 10")
```

`local.duckdb` is gitignored. Changes you make there stay local, and the next
`copy_to_local()` overwrites them. Close `local` (`local.close()`) before refreshing.
Views are saved as tables, and keys and indexes are not copied.

The first connection downloads DuckDB's `mysql` extension, so it needs internet access.
