from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_init'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('role', sa.String(50), nullable=True),
    )
    op.create_table(
        'datasets',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('source', sa.String(255), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('NOW()')),
    )
    op.create_table(
        'records',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('dataset_id', sa.Integer(), sa.ForeignKey('datasets.id', ondelete='CASCADE')),
        sa.Column('ts', sa.DateTime(), nullable=False),
        sa.Column('category', sa.String(120), nullable=True),
        sa.Column('value', sa.Float(), nullable=True),
    )
    op.create_index('ix_records_dataset_id', 'records', ['dataset_id'])

def downgrade():
    op.drop_index('ix_records_dataset_id', table_name='records')
    op.drop_table('records')
    op.drop_table('datasets')
    op.drop_table('users')
