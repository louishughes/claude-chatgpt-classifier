"""Create the append-only triggers that guard audit tables, from a migration.

Audit tables (reviews, decision events, the purge log...) refuse updates and
deletes with a trigger. Each table module writes its triggers as SQLite
statements, and every migration that creates such a table calls
``run_triggers`` with them.

Why this tiny module still exists: it used to translate the same triggers
for PostgreSQL too (PROD-001). That proof of concept was deleted on
2026-12-13 (owner decision RS-3: the engine is SQLite only), but 0029 and the
other trigger migrations still import ``run_triggers`` from here, and
migrations are history that old databases must keep being able to run.

Talking points:
    - "Audit tables refuse edits at the database level, so even a bug in
      my own code can't quietly rewrite the history."
"""

from __future__ import annotations

from collections.abc import Iterable


def run_triggers(statements: Iterable[str]) -> None:
    """Run each SQLite trigger statement inside the current migration."""
    from alembic import op

    for statement in statements:
        op.execute(statement)
