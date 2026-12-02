from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0002_indexes'
down_revision = '0001_init'
branch_labels = None
depends_on = None

def upgrade():
    op.create_index('ix_records_ts', 'records', ['ts'])
    op.create_index('ix_records_category', 'records', ['category'])

def downgrade():
    op.drop_index('ix_records_category', table_name='records')
    op.drop_index('ix_records_ts', table_name='records')
