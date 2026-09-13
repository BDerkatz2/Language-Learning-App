# Local configuration

Use Flutter 3.38.5 for the current baseline. From mobile/, run `flutter pub get` and `flutter test`.

The app still initializes Firebase at startup. Supply the configuration for your target platform using a local JSON file containing FIREBASE_API_KEY, FIREBASE_APP_ID, FIREBASE_MESSAGING_SENDER_ID and FIREBASE_PROJECT_ID. Optional values are FIREBASE_AUTH_DOMAIN, FIREBASE_STORAGE_BUCKET and FIREBASE_IOS_BUNDLE_ID. Copy values from your Firebase project settings or existing local generated FirebaseOptions; do not substitute another platform's app ID.

Save the file as `firebase.local.json` (ignored by Git) and run:

```powershell
flutter run --dart-define-from-file=firebase.local.json
```

API_BASE_URL can also be supplied in that JSON file. Use a backend reachable from the target device. Automated provider tests and APK compilation do not require live Firebase credentials, but starting the app does. Missing configuration fails explicitly at startup.

For Android builds, configure JAVA_HOME to your JDK and ensure the Android SDK is installed. In a restricted shell, set GRADLE_USER_HOME and ANDROID_USER_HOME to writable cache/settings directories. Build with `flutter build apk --debug`. The baseline does not publish builds or configure release signing.
