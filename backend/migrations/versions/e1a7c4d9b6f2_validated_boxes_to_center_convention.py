"""Convert boxes saved by the validated (YOLO) path from top-left to centre x/y.

The cropper, overlay and history all use CENTRE x/y + width/height. The validated path used to
store TOP-LEFT x/y, so its crops and overlays were offset by half a box. Only rows written by that
path are touched (they are the ones with scan_mode set); legacy Gemini-path rows were already
centre-based. Reversible; no row is deleted.
"""
from alembic import op

revision = "e1a7c4d9b6f2"
down_revision = "c9d2f7a1b3e5"
branch_labels = None
depends_on = None

_WHERE = ("WHERE scan_mode IS NOT NULL AND bounding_box_x IS NOT NULL AND bounding_box_y IS NOT NULL "
          "AND bounding_box_width IS NOT NULL AND bounding_box_height IS NOT NULL")


def upgrade():
    op.execute("UPDATE detected_chickens SET bounding_box_x = bounding_box_x + bounding_box_width / 2, "
               f"bounding_box_y = bounding_box_y + bounding_box_height / 2 {_WHERE}")


def downgrade():
    op.execute("UPDATE detected_chickens SET bounding_box_x = bounding_box_x - bounding_box_width / 2, "
               f"bounding_box_y = bounding_box_y - bounding_box_height / 2 {_WHERE}")
