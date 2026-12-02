# Authentication Testing

A Geometry Dash Geode mod for testing Argon account authentication and Discord linking on Geometry Dash 2.2091 (iOS).

## Features

- **GD Auth** starts Argon authentication and discards the short-lived token after confirming success.
- **Link Discord** requests the real Argon Discord OAuth URL and opens it in the browser.
- **Discord Status** reads the linked Discord account details from Argon.

## Dependency

Uses the official Argon 2.x Geode mod API (dankmeme.argon >= 2.0.0). Argon 2.0 is a Geode mod dependency, not a CMake source-library dependency.

## Build

GitHub Actions builds the iOS arm64 Geode package using the Geode Docker build action.


## Local build auto-fixer

The iOS workflow uses a deterministic, local-only repair loop. It does not call an AI service and requires no API key.

- Runs the real Geode iOS CMake configure and compile inside the official Geode Docker image.
- Reads the compiler/configuration output after each failed attempt.
- Applies only reviewed, exact-match compatibility repairs (including the documented Argon v2 header migration and C++23 configuration when indicated).
- Reconfigures and recompiles after a successful repair.
- Allows up to 15 build attempts, but stops early if no safe known repair applies or a patch would repeat.
- Uploads the final `.geode` package only after compilation and package validation succeed.
- Uploads per-attempt logs and a JSON repair summary even when the build fails.

Unknown API mismatches are reported rather than guessed at. The fixer does not claim that arbitrary compiler errors can always be repaired automatically.
