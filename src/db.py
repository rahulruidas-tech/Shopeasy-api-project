"""
Database access. Every model function uses get_cursor().
"""

from contextlib import contextmanager

import psycopg2
from psycopg2.errors import (  # re-exported for controllers
    ForeignKeyViolation,
    UniqueViolation,
)
from psycopg2.extras import RealDictCursor

import src.config as config


@contextmanager
def get_cursor(commit=False):
    """Open a connection, give back a cursor whose rows are dicts.

    commit=True  -> COMMIT when the block succeeds (needed for INSERT/UPDATE/DELETE)
    any exception -> ROLLBACK, so a half-finished change is never saved
    Everything inside ONE `with` block is ONE transaction.
    """
    conn = psycopg2.connect(**config.DB)

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            yield cur
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
