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

The first connection downloads DuckDB's `mysql` extension, so it needs internet access.
