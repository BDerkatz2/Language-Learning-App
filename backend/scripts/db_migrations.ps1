# Database Migration Helper Scripts (PowerShell)

# Apply all pending migrations
function Invoke-DbUpgrade {
    docker exec language_learning_backend alembic upgrade head
}

# Rollback one migration
function Invoke-DbDowngrade {
    docker exec language_learning_backend alembic downgrade -1
}

# Show current revision
function Get-DbCurrent {
    docker exec language_learning_backend alembic current
}

# Show migration history
function Get-DbHistory {
    docker exec language_learning_backend alembic history --verbose
}

# Create a new migration
function New-DbMigration {
    param(
        [Parameter(Mandatory=$true)]
        [string]$Message
    )
    docker exec language_learning_backend alembic revision --autogenerate -m $Message
}

# Stamp database to a specific revision (without running migrations)
function Set-DbStamp {
    param(
        [Parameter(Mandatory=$true)]
        [string]$Revision
    )
    docker exec language_learning_backend alembic stamp $Revision
}

# Show SQL for a migration without running it
function Get-DbSql {
    param(
        [Parameter(Mandatory=$true)]
        [string]$Revision
    )
    docker exec language_learning_backend alembic upgrade $Revision --sql
}

# Reset database to a specific revision
function Invoke-DbReset {
    param(
        [Parameter(Mandatory=$true)]
        [string]$Revision
    )
    docker exec language_learning_backend alembic downgrade $Revision
}

# Show available commands
function Show-DbCommands {
    Write-Host "`nDatabase Migration Commands:" -ForegroundColor Cyan
    Write-Host "  Invoke-DbUpgrade              - Apply all pending migrations"
    Write-Host "  Invoke-DbDowngrade            - Rollback last migration"
    Write-Host "  Get-DbCurrent                 - Show current revision"
    Write-Host "  Get-DbHistory                 - Show migration history"
    Write-Host "  New-DbMigration 'message'     - Create new migration"
    Write-Host "  Set-DbStamp <revision>        - Mark database at revision"
    Write-Host "  Get-DbSql <revision>          - Show SQL for migration"
    Write-Host "  Invoke-DbReset <revision>     - Reset to specific revision"
    Write-Host ""
}

# Set aliases for shorter commands
Set-Alias -Name db-upgrade -Value Invoke-DbUpgrade
Set-Alias -Name db-downgrade -Value Invoke-DbDowngrade
Set-Alias -Name db-current -Value Get-DbCurrent
Set-Alias -Name db-history -Value Get-DbHistory
Set-Alias -Name db-migrate -Value New-DbMigration
Set-Alias -Name db-stamp -Value Set-DbStamp
Set-Alias -Name db-sql -Value Get-DbSql
Set-Alias -Name db-reset -Value Invoke-DbReset
Set-Alias -Name db-help -Value Show-DbCommands

Write-Host "Database migration commands loaded!" -ForegroundColor Green
Show-DbCommands
