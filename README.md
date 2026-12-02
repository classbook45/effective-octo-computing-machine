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
