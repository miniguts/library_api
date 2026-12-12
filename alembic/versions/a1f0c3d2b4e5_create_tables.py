"""create tables

Revision ID: a1f0c3d2b4e5
Revises:
Create Date: 2026-12-12 18:50:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'a1f0c3d2b4e5'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('hashed_password', sa.String(), nullable=False),
    )
    op.create_index('ix_users_id', 'users', ['id'])
    op.create_index('ix_users_email', 'users', ['email'], unique=True)

    op.create_table(
        'books',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('author', sa.String(), nullable=False),
        sa.Column('year', sa.Integer(), nullable=True),
        sa.Column('isbn', sa.String(), nullable=True, unique=True),
        sa.Column('copies', sa.Integer(), nullable=False),
        sa.Column('description', sa.String(), nullable=True),
    )
    op.create_index('ix_books_id', 'books', ['id'])

    op.create_table(
        'readers',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('email', sa.String(), nullable=False, unique=True),
    )
    op.create_index('ix_readers_id', 'readers', ['id'])

    op.create_table(
        'borrowed_books',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('book_id', sa.Integer(), sa.ForeignKey('books.id'),
                  nullable=False),
        sa.Column('reader_id', sa.Integer(), sa.ForeignKey('readers.id'),
                  nullable=False),
        sa.Column('borrow_date', sa.DateTime(), nullable=True),
        sa.Column('return_date', sa.DateTime(), nullable=True),
        sa.UniqueConstraint('book_id', 'reader_id', 'return_date',
                            name='uq_book_reader_active'),
    )
    op.create_index('ix_borrowed_books_id', 'borrowed_books', ['id'])


def downgrade() -> None:
    op.drop_table('borrowed_books')
    op.drop_table('readers')
    op.drop_table('books')
    op.drop_table('users')
