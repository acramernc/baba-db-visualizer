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

`local.duckdb` is gitignored. `connect_local()` opens it read-only, so a notebook and other
processes can use it at the same time. To change data, close every other connection and use
`connect_local(read_only=False)`, which locks the file until you close it. Changes stay
local, and the next `copy_to_local()` overwrites them. Close all connections
(`local.close()`) before refreshing. Views are saved as tables, and keys and indexes are
not copied.

The first connection downloads DuckDB's `mysql` extension, so it needs internet access.

## Visualization

Plotly and NetworkX are in `requirements.txt`, with pandas and NumPy to carry query
results into them (`local.sql(...).df()`). The last cells of `explore.ipynb` show a bar
chart, a network graph and two line charts of voice minutes per person (running total and
weekly), drawn from the local copy.
