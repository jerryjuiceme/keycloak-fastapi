"""server_funcs_create

Revision ID: 741898c5932b
Revises:
Create Date: 2025-12-17 18:06:52.768753

"""

from pathlib import Path
from typing import Sequence, Union

from alembic import op, context
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "741898c5932b"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


uuid_v7_functions = (
    Path(
        context.config.get_section_option(  # type: ignore
            "extra",
            "functions.dir",
        )
    )
    / "uuid_v7"
)


def upgrade() -> None:
    op.execute(
        (uuid_v7_functions / "upgrade.sql").read_text(),
    )


def downgrade() -> None:
    op.execute(
        (uuid_v7_functions / "downgrade.sql").read_text(),
    )
