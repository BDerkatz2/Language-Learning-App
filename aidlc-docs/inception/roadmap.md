# Language Learning App — AIDLC assessment and roadmap

Date: September 10, 2026. Phase: Inception. Status: proposed roadmap, ready for product review.

## Scope and conclusion

The user requested assessment and roadmap prioritization. This is a static review of the supplied Flutter/FastAPI project, not a runtime certification or comprehensive security audit. No application files were changed, external services called, or tests run. Project documents were treated as evidence to check, not new user instructions. No existing AIDLC workflow was found in the inspected project files.

The project has substantial backend, mobile service, infrastructure, and documentation scaffolding. Its main constraint is integration: active UI flows still simulate important behavior while service implementations exist separately. Prioritize a working learner journey before expanding feature breadth. The documentation's 82% integration figure is not a reliable measure of usable product completion.

## Evidence from the current code

Paths below are relative to the supplied Language Learning App directory.

| Finding | Evidence | Implication |
|---|---|---|
| Active login is simulated | `mobile/lib/main.dart` selects `AppRouter`; `mobile/lib/core/router/app_router.dart` defines a local boolean auth provider and `_login()` sets it after a delay | Login UI does not prove backend authentication. A separate service-backed provider exists in `core/providers/auth_provider.dart` but this router does not use it |
| Startup always chooses onboarding | `core/router/app_router.dart`, `SplashScreen._navigate()` | Returning-user routing needs real session and onboarding state |
| Onboarding reports success without persistence | `features/onboarding/screens/onboarding_flow.dart:57`: request and service call commented out; delay substitutes for save | Learner preferences cannot be trusted to survive a restart through this flow |
| Writing feedback is fabricated | `features/writing/writing_practice_screen.dart:61`: fixed scores/corrections; Spanish prompt hardcoded | Existing `core/services/writing_service.dart` and authenticated backend `/writing/analyze` need UI integration and response-contract verification |
| Speech and listening are unfinished | `features/speech/speech_practice_screen.dart:98` substitutes mock analysis; listening screen has null audio URL and playback TODO | Backend capabilities do not establish working microphone-to-feedback or listening experiences |
| Profile displays mock state | `features/profile/profile_screen.dart` declares mock user data and has persistence TODOs | Profile and learning-language selection need a shared source of truth |
| Moderation authorization is missing at the route | `backend/app/api/v1/endpoints/audio_library.py:211`: approve endpoint has no user/admin dependency; router registration adds none | Treat as a release blocker; verify full middleware behavior and protect moderation with explicit role checks |
| Adaptive content has placeholders | `backend/app/services/content_generation_service.py:310,338,349` | Actual progress and SRS wiring need verification before adaptive-learning claims |
| Tooling exists but execution is unverified | Backend test suites and GitHub workflows exist; only `backend_connection_test.dart` found under `mobile/test`; dependencies include disabled packages/generator | Establish actual build/test baseline. Existing test files and CI configuration are not evidence of passing checks |

Flutter, Dart, and Python executables were found on PATH. Docker was not found on PATH in this shell; whether it is installed elsewhere is unknown. Installed versions and service credentials were not validated.

## Prioritized units of work

Order reflects dependencies and learner value, not a time estimate. Split each unit into short implementation cycles after the baseline establishes effort.

| Order | Unit | Deliverable and acceptance criteria | Depends on |
|---|---|---|---|
| 0 — P0 | Reproducible baseline | Record SDK/dependency versions, run mobile analysis/build/tests and backend unit/integration checks in an isolated test environment, record failures, verify migrations on a disposable database, replace unsupported completion claims with evidence-backed status | None |
| 1 — P0 | Identity and access | Active router uses service-backed authentication; real login/register/logout and session restoration; invalid/expired sessions return to login; moderation rejects anonymous and ordinary users and accepts authorized admins | 0 |
| 2 — P1 | Persist learner setup | Language, level, and goals save through the backend; reload restores them; onboarding only succeeds after save; validation/network errors preserve input | 1 |
| 3 — P1 | First complete practice loop: writing | Submit actual text in selected language through existing client; display actual response; handle timeout/error/retry without fabricated success; verify history persists and is scoped to the user | 2 |
| 4 — P1 | Lessons and progress | Learner can select/start/complete one lesson; completion survives restart; retries cannot award duplicate XP; profile and progress agree with stored data | 3 |
| 5 — P1 | Speech and listening | On a target device, record/play/upload supported audio, return actual assessment, handle permission denial and silence, and play real listening samples; validate scoring on a small reviewed language dataset | 1–4 |
| 6 — P2 | Adaptive review and beta readiness | Connect review scheduling to actual attempts; verify due-item selection and timezone behavior; exercise account recovery, basic monitoring, deployment/rollback, and audio retention/deletion for the beta scope | 4–5 |
| Later | Expansion | Social challenges, premium features, broad language rollout, richer games, and offline sync | Evidence that the core journey works and learners benefit |

P0 means necessary foundation or release blocker. P1 means core learner value. P2 means follow-on quality or adaptation. A local development build may proceed while release blockers are being resolved; public beta should not.

Writing is proposed first because it exercises identity, preferences, the API, AI feedback, and persistence without adding device microphone dependencies. If pronunciation is the defining product promise, move speech ahead of writing after identity and setup are working.

## Proposed first construction cycle

Intent: a returning learner can sign in through the active app, restore a valid session on restart, and see the correct setup/home screen.

Stories:

1. As a learner, I can sign in with valid credentials and receive a useful error for invalid credentials.
2. As a returning learner, I resume without repeating setup when my session and saved setup are valid.
3. As a learner, logging out prevents access to my previous account's information.

Before implementation, trace `auth_service.dart`, `dio_client.dart`, backend auth dependencies, and token storage/refresh together. Decide how Firebase initialization and the backend JWT system are intended to relate; README wording alone is insufficient. Reuse existing services where viable.

Validation: provider/router tests for authenticated, unauthenticated, loading, expired-session, and logout transitions; API tests for valid/invalid credentials and token refresh; one emulator/device smoke test against an isolated backend. Include no-network and backend-failure paths. Record commands and results rather than inferring success from code presence.

Keep writing, games, and subscriptions outside this first cycle. The deliverable is a narrow, testable identity foundation.

## AIDLC workflow for subsequent work

Use Inception to validate intent, reverse-engineer the affected code, and record requirements, acceptance criteria, dependencies, and unresolved choices. Use Construction to implement each agreed unit, verify behavior, and record evidence. Use Operations to validate the chosen release environment, observability, and rollback. This follows the [AWS AI-DLC methodology](https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle/) and [adaptive workflow guidance](https://aws.amazon.com/blogs/devops/building-with-ai-dlc-using-amazon-q-developer/).

Suggested persistent project artifacts when implementation starts:

- `aidlc-docs/aidlc-state.md`: current phase, unit, completed checks, next action.
- `aidlc-docs/inception/requirements.md`: intent, scope, acceptance criteria, open questions.
- `aidlc-docs/inception/current-state.md`: verified architecture and integration gaps.
- `aidlc-docs/inception/roadmap.md`: prioritized units and dependencies.
- `aidlc-docs/construction/<unit>/`: design decisions, implementation notes, test evidence.
- `aidlc-docs/decisions.md`: user decisions and approved scope changes.

The current deliverable completes an initial assessment, not Construction. Review the prioritized scope before the next implementation cycle. Runtime baseline results may reorder the work.

## Decisions to resolve before implementation

Confirm the first target platform, initial learner language(s), and whether writing or pronunciation is the first product milestone. Determine the authoritative authentication approach from code and intended product behavior. Establish whether a usable local/test backend already exists and which AI services are configured, without putting credentials in planning documents. Define a measurable beta target such as successful onboarding and one persisted practice session on the target device.
