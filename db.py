"""DuckDB connection to MySQL, using credentials from secrets.toml."""

import tomllib
from pathlib import Path

import duckdb

SECRETS_PATH = Path(__file__).with_name("secrets.toml")
LOCAL_PATH = Path(__file__).with_name("local.duckdb")
REQUIRED_KEYS = ("host", "port", "database", "user", "password")


def load_mysql_config(path=SECRETS_PATH):
    """Return the [mysql] table from the secrets file."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Copy secrets.example.toml to secrets.toml and fill it in."
        )
    with path.open("rb") as f:
        config = tomllib.load(f).get("mysql", {})
    missing = [key for key in REQUIRED_KEYS if key not in config]
    if missing:
        raise KeyError(f"Missing from [mysql] in {path.name}: {', '.join(missing)}")
    return config


def _quote(value):
    """Quote a value as a SQL string literal."""
    return "'" + str(value).replace("'", "''") + "'"


def connect(alias="mysql_db", read_only=True, secrets_path=SECRETS_PATH):
    """Open an in-memory DuckDB connection with the MySQL database attached.

    Tables are then available as <alias>.<table>. The connection is read-only
    unless read_only=False is passed.
    """
    config = load_mysql_config(secrets_path)

    con = duckdb.connect()
    con.execute("INSTALL mysql")
    con.execute("LOAD mysql")

    # A temporary secret lives only in memory, and keeps the password out of
    # the ATTACH string.
    con.execute(
        f"""
        CREATE SECRET mysql_secret (
            TYPE mysql,
            HOST {_quote(config["host"])},
            PORT {int(config["port"])},
            DATABASE {_quote(config["database"])},
            USER {_quote(config["user"])},
            PASSWORD {_quote(config["password"])}
        )
        """
    )

    options = "TYPE mysql, SECRET mysql_secret"
    if read_only:
        options += ", READ_ONLY"
    con.execute(f'ATTACH \'\' AS "{alias}" ({options})')
    return con


def _identifier(name):
    """Quote a name as a SQL identifier."""
    return '"' + name.replace('"', '""') + '"'


def copy_to_local(path=LOCAL_PATH, secrets_path=SECRETS_PATH):
    """Copy every table and view of the MySQL database into a local DuckDB file.

    Each run replaces the file, discarding any local changes. Views are saved as
    tables; keys and indexes are not copied. Returns {table_name: row_count}.
    """
    path = Path(path)
    schema = load_mysql_config(secrets_path)["database"]
    # Build beside the target, so a failed run leaves the previous copy intact.
    partial = path.with_name(path.name + ".partial")
    partial.unlink(missing_ok=True)

    counts = {}
    with connect(secrets_path=secrets_path) as con:
        con.execute(f"ATTACH {_quote(partial)} AS snapshot")
        tables = con.execute(
            """
            SELECT table_name FROM information_schema.tables
            WHERE table_catalog = 'mysql_db' AND table_schema = ?
            ORDER BY table_name
            """,
            [schema],
        ).fetchall()
        if not tables:
            raise RuntimeError(f"No tables found in MySQL database {schema!r}")
        for (table,) in tables:
            target = f"snapshot.main.{_identifier(table)}"
            source = f"mysql_db.{_identifier(schema)}.{_identifier(table)}"
            con.execute(f"CREATE TABLE {target} AS SELECT * FROM {source}")
            counts[table] = con.execute(f"SELECT count(*) FROM {target}").fetchone()[0]
        con.execute("DETACH snapshot")

    partial.replace(path)
    return counts


def connect_local(path=LOCAL_PATH, read_only=True):
    """Open the local copy made by copy_to_local(). Tables need no prefix.

    Read-only by default, so several processes can have the file open at once.
    read_only=False allows writes, but locks the file against every other process.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Run copy_to_local() first.")
    return duckdb.connect(str(path), read_only=read_only)
