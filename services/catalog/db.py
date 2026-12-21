import os
import time

from sqlalchemy import create_engine, text


def database_url():
    if os.getenv("DB_URL"):
        return os.environ["DB_URL"]
    return "postgresql+psycopg://library:{}@{}:5432/library".format(
        os.environ["DB_PASSWORD"], os.getenv("DB_HOST", "postgres"))


def connect(schema, seed=None):
    """Create the engine, then create the tables once the database answers."""
    engine = create_engine(database_url(), pool_pre_ping=True)
    for attempt in range(30):
        try:
            with engine.begin() as con:
                if engine.dialect.name == "postgresql":
                    # several pods start together, so only one may create tables at a time
                    con.execute(text("SELECT pg_advisory_xact_lock(1001)"))
                con.execute(text(schema))
                if seed:
                    seed(con)
            return engine
        except Exception:
            if attempt == 29:
                raise
            time.sleep(2)
