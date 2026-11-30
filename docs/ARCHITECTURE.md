# Architecture

## Current implementation
- Android companion enumerates USB peripherals attached to the Android device in USB-host mode using Android UsbManager.
- iPad host is a SwiftUI diagnostic dashboard. It intentionally does not claim arbitrary USB endpoint access.
- No companion handshake over USB is implemented: host/device roles cannot be assumed to align.

## iPad USB limitation
ADB-over-USB requires access to the Android device's ADB interface and bulk endpoints, plus ADB transport/authentication. Public iPadOS APIs do not expose a general-purpose USB host API for arbitrary USB devices to ordinary apps. USB-C physical connectivity or charging does not remove this platform API restriction.

## Next milestone
Implement Wireless ADB pairing/connection as a separate transport after validating an ADB host implementation and platform networking constraints. Never silently label it USB.

## Safety
No bootloader unlocking, flashing, wipe, or arbitrary privileged operation is implemented.
