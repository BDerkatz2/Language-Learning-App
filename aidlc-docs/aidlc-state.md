# AIDLC state

Updated: September 11, 2026.

User approved the roadmap and repository reconciliation. Active branch: `aidlc/baseline`, based on `ea95bed`. Current unit: reproducible baseline. Backend checks pass; APK verification and remote publication remain blocked.

Completed:

- Restored local Flutter/backend source missing from GitHub. Fixed the broad `lib/` ignore rule that excluded the Flutter implementation.
- Added isolated mobile auth tests and moved the manual network probe out of test discovery.
- Added backend test schema isolation and signed tokens; repaired content generation, review metadata persistence, and model registration.
- Repaired the empty initial migration and added omitted lesson/vocabulary fields. Verified upgrade, downgrade to base, re-upgrade, and all 26 mapped tables/columns on a disposable database.
- Verified 22 backend tests and 3 mobile tests. Recorded 47 direct dependency versions; pinned bcrypt to the version compatible with the existing passlib backend.
- Added validation-only CI and explicit build-time Firebase configuration. Private local Firebase files were not imported.

Remaining:

1. Android debug build reaches compilation but fails with AccessDeniedException on a JAR in the workspace Gradle cache. Serial/in-process compilation did not resolve it. No APK was produced.
2. GitHub credentials are unavailable to this session; branch push and PR creation are not complete.
3. Analyzer inventory: 8 warnings and 47 informational notices, no analyzer errors. CI currently reports these nonfatally while rejecting errors.

Next: publish the review branch after GitHub authentication and obtain an Android build result in CI or an unrestricted developer shell. Then start the identity unit: connect the active router to the service-backed provider and verify real login/session restoration/logout. The active UI still simulates login; passing provider tests do not mean end-to-end authentication is implemented.

See construction/baseline/results.md and the repository's backend/BASELINE.md and mobile/CONFIGURATION.md. The original OneDrive copy was not updated with the latest fixes; the Git checkout is the working development source.
