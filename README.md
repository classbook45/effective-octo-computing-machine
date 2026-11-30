# ADB FROM PHONE 💀🔥

Power level: 1236635635645465454554% (fictional meme meter).

Two-app Android diagnostics project:
- Android companion: Kotlin + Jetpack Compose; real USB attach/detach inventory for peripherals hosted by Android.
- iPad host: SwiftUI dashboard and honest transport capability reporting.
- CI: Android build/tests, iOS Simulator build, artifacts, and prerelease on successful main builds.

## USB reality check
A USB-C cable and charging indication do not prove data access. Public iPadOS APIs do not provide a general-purpose interface for arbitrary USB host endpoints, so this repository does not claim that the iPad app can directly speak the Android ADB USB interface. Wireless ADB over a user-authorized network is the practical next transport to implement.

The Android companion detects USB attach/detach inventory for devices the Android tablet itself hosts. It is not a replacement for Android's system adbd.

## Build
Android: open android-companion in Android Studio, or run gradle testDebugUnitTest assembleDebug from that directory.
iPad: install XcodeGen, run xcodegen generate in ios-host, then build the ADBFromPhone scheme for iOS Simulator.

The CI iOS artifact is a Simulator build, not a signed installable iPad IPA. Device signing requires Apple signing credentials and provisioning.

## Safety
No automatic bootloader unlock, partition flashing, userdata wipe, or privileged command execution. Bootloader status is informational only. OEM unlocking enabled is not proof that the bootloader is unlocked.

Memes are presentation only. Device state, errors, and command output remain factual. THE CABLE HAS ENTERED THE CHAT.