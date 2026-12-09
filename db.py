"""DuckDB connection to MySQL, using credentials from secrets.toml."""

import tomllib
from pathlib import Path

import duckdb

SECRETS_PATH = Path(__file__).with_name("secrets.toml")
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
