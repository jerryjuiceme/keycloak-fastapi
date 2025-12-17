"""on_update_create

Revision ID: f39aab3aad7f
Revises: 741898c5932b
Create Date: 2025-12-17 18:35:28.694551

"""

from pathlib import Path
from typing import Sequence, Union

from alembic import op, context
import sqlalchemy as sa  # type: ignore


# revision identifiers, used by Alembic.
revision: str = "f39aab3aad7f"
down_revision: Union[str, Sequence[str], None] = "741898c5932b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

uuid_v7_functions = (
    Path(
        context.config.get_section_option(  # type: ignore
            "extra",
            "functions.dir",
        )
    )
    / "on_update"
)


def upgrade() -> None:
    op.execute(
        (uuid_v7_functions / "upgrade.sql").read_text(),
    )


def downgrade() -> None:
    op.execute(
        (uuid_v7_functions / "downgrade.sql").read_text(),
    )
