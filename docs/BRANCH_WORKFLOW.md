# Branch Workflow

This repository uses a lightweight Git workflow to keep the app stable while allowing parallel feature development.

## Branch Structure

- `main` - Production-ready branch. Only stable, tested releases should be merged here.
- `develop` - Active integration branch for ongoing work and feature testing.
- `feature/*` - Feature branches for new work. Example: `feature/tone-visualization`.
- `hotfix/*` - Urgent fixes for production issues. Example: `hotfix/auth-login-bug`.
- `release/*` - Optional branch for preparing a release candidate before merging to `main`.

## Workflow

1. Start from `develop` for new work.
2. Create a `feature/*` branch with a clear, task-based name.
3. Make focused commits and keep the branch small.
4. Open a pull request back into `develop` when the work is validated.
5. Merge to `main` only after release readiness checks are complete.
6. Use `hotfix/*` branches for urgent fixes that need to bypass normal feature flow.

## Recommended Commands

```bash
# Start new work
git checkout develop
git pull origin develop
git checkout -b feature/my-feature

# Commit and push
git add .
git commit -m "Add my feature"
git push -u origin feature/my-feature

# Merge into develop after PR review
git checkout develop
git pull origin develop
git merge --no-ff feature/my-feature
git push origin develop
```

## Branch Hygiene

- Keep branch names descriptive and lowercase.
- Delete merged feature branches after integration.
- Never push directly to `main` for ongoing development.
- Use pull requests for review before merging into `develop` or `main`.
