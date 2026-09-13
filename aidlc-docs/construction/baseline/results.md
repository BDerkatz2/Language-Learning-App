# Repository baseline results

Verified September 11, 2026, on branch `aidlc/baseline`.

| Check | Result |
|---|---|
| Backend unit/integration suite | 22 passed; 530 existing deprecation warnings |
| Mobile auth-provider suite | 3 passed, isolated from Firebase and network |
| Dependency consistency | pip check passed; 47 direct dependency versions recorded in constraints-baseline.txt |
| Fresh migrations | Upgrade to head passed on a disposable PostgreSQL database |
| Rollback/re-upgrade | Downgrade to base and upgrade to head passed on that disposable database |
| Mapped schema | All 26 mapped tables and columns readable after migration |
| Test isolation cleanup | Zero test schemas and zero public tables remained in the separate unit-test database |
| Flutter analysis | 8 warnings, 47 informational notices, zero analyzer errors; default analysis command exits nonzero |
| Android APK | Not produced: Java/Kotlin compilation hits AccessDeniedException on Gradle cache JARs; serial compilation and redirected tool directories did not resolve it |
| GitHub publication | Not performed: no usable GitHub authentication in this session |

Runtime: Flutter 3.38.5, Dart 3.10.4, Python 3.11.9, PostgreSQL 17.7, JDK 21.0.8, Gradle 8.11.1.

## Scope of the change

Most added code restores the newer local application omitted from the initial GitHub commit. In particular, the old global `lib/` ignore pattern excluded the entire Flutter application. New baseline fixes include model registration, the correct language-config accessor, conversion of challenge expiry strings to database datetimes, persisted review metadata, signed fixture tokens, isolated test schemas, and corrected provider mocks. New regressions cover real password hashing, persisted metadata, and reuse of a daily challenge.

The initial Alembic revision was empty and prevented a fresh database from reaching the later revisions. It now has frozen core-table DDL. Additional migrations create the missing lessons table and vocabulary scheduling fields. Existing databases already stamped at the initial revision will not rerun it; databases created through application create_all() must have their schema/state reconciled before applying the new migrations. No existing application database was modified.

Firebase configuration now comes from build-time values rather than an ignored private generated file. Compilation and provider tests need no live credentials; running the app requires the target platform's Firebase settings. See mobile/CONFIGURATION.md.

The CI workflow checks this baseline and does not deploy or send notifications. It has not run remotely yet. Live AI service compatibility, real device behavior, full test suites outside unit/integration, and end-to-end login remain unverified. Original feature-completion claims are not release-readiness evidence.

## Android failure evidence

The final serial run reached 148 Gradle tasks, then failed at `:audio_session:compileDebugJavaWithJavac` with AccessDeniedException on `jetified-lifecycle-process-2.7.0-api.jar` in the workspace cache. Earlier attempts also encountered SDK/Kotlin cache access errors. JDK and Gradle launch successfully; the remaining error is not evidence of a successful APK or of a specific application-code defect.
