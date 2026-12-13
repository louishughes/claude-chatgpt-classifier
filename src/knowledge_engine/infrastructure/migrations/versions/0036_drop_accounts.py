"""Drop the hosted-mode account tables (owner decision RS-3, 2026-12-13).

Revision ID: 0036_drop_accounts
Revises: 0035_documents
Create Date: 2026-12-13

Migration 0029 added accounts, API tokens, workspace roles and an
authorisation log for a hosted, multi-user mode. The owner decided the engine
stays a single-person local tool, so that code was deleted. This migration
removes its four tables so the database matches the code again. They were
only ever written by `ke access` and `ke api`, which nothing in the dashboard
used, so a normal workspace loses no data here.

Why a new migration instead of deleting 0029: migrations are the history of
every existing database. Old databases already ran 0029, so the way forward
is a new step that undoes it.
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision: str = "0036_drop_accounts"
down_revision: str | None = "0035_documents"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    """Drop the four tables. Their triggers are dropped with authz_events."""
    op.drop_table("authz_events")
    op.drop_table("workspace_members")
    with op.batch_alter_table("account_tokens", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_account_tokens_account_id"))
    op.drop_table("account_tokens")
    op.drop_table("accounts")


def downgrade() -> None:
    """Recreate the empty tables, exactly as 0029 made them."""
    op.create_table(
        "accounts",
        sa.Column("account_id", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=64), nullable=False),
        sa.Column("kind", sa.String(length=16), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("disabled_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("account_id"),
        sa.UniqueConstraint("name"),
    )
    op.create_table(
        "account_tokens",
        sa.Column("token_id", sa.String(length=32), nullable=False),
        sa.Column("account_id", sa.String(length=32), nullable=False),
        sa.Column("token_sha256", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("token_id"),
        sa.UniqueConstraint("token_sha256"),
    )
    with op.batch_alter_table("account_tokens", schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f("ix_account_tokens_account_id"), ["account_id"], unique=False
        )
    op.create_table(
        "workspace_members",
        sa.Column("workspace_id", sa.String(length=32), nullable=False),
        sa.Column("account_id", sa.String(length=32), nullable=False),
        sa.Column("role", sa.String(length=16), nullable=False),
        sa.Column("granted_by", sa.String(length=64), nullable=False),
        sa.Column("granted_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("workspace_id", "account_id"),
    )
    op.create_table(
        "authz_events",
        sa.Column("event_id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("account", sa.String(length=64), nullable=False),
        sa.Column("workspace_id", sa.String(length=32), nullable=True),
        sa.Column("permission", sa.String(length=16), nullable=False),
        sa.Column("resource", sa.String(length=200), nullable=False),
        sa.Column("allowed", sa.Boolean(), nullable=False),
        sa.Column("reason", sa.String(length=32), nullable=False),
        sa.PrimaryKeyConstraint("event_id"),
    )
