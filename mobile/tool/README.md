# Manual connectivity check

Run from mobile/ with a development backend at localhost:8000:

```powershell
dart run tool/backend_connection_check.dart
```

This diagnostic script contacts the backend and can register a test user. It is not an automated Flutter test and should not run against production. Automated tests live in test/ and run with `flutter test`.
