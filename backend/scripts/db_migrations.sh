#!/bin/bash
# Database migration helper scripts

# Apply all pending migrations
alias db-upgrade="docker exec language_learning_backend alembic upgrade head"

# Rollback one migration
alias db-downgrade="docker exec language_learning_backend alembic downgrade -1"

# Show current revision
alias db-current="docker exec language_learning_backend alembic current"

# Show migration history
alias db-history="docker exec language_learning_backend alembic history"

# Create a new migration
db-migrate() {
    docker exec language_learning_backend alembic revision --autogenerate -m "$1"
}

# Stamp database to a specific revision (without running migrations)
db-stamp() {
    docker exec language_learning_backend alembic stamp "$1"
}

# Show SQL for a migration without running it
db-sql() {
    docker exec language_learning_backend alembic upgrade "$1" --sql
}

# Reset database to a specific revision
db-reset() {
    docker exec language_learning_backend alembic downgrade "$1"
}

echo "Database migration commands loaded!"
echo "Commands:"
echo "  db-upgrade         - Apply all pending migrations"
echo "  db-downgrade       - Rollback last migration"
echo "  db-current         - Show current revision"
echo "  db-history         - Show migration history"
echo "  db-migrate 'msg'   - Create new migration"
echo "  db-stamp <rev>     - Mark database at revision"
echo "  db-sql <rev>       - Show SQL for migration"
echo "  db-reset <rev>     - Reset to specific revision"
