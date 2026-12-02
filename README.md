# Authentication Testing

A minimal Geometry Dash Geode test mod for:

- Testing Geometry Dash account authentication with Argon.
- Linking a Discord account through Argon's OAuth flow.
- Checking whether a Discord account is linked.

## iOS build

GitHub Actions builds the **iOS** Geode target on a macOS runner and uploads the resulting `.geode` package as the `authentication-testing-ios` artifact.

This is a Geode mod build, not a standalone iOS app. iOS JIT-less support depends on the installed Geode/iOS setup and the mod's runtime compatibility; the CI target alone cannot guarantee that every JIT-less environment will load it.

## Buttons

- **GD Auth** runs `argon::startAuth()`. The temporary access token is discarded and is never logged or stored.
- **Link Discord** starts Argon's Discord OAuth flow and opens the returned URL in the browser.
- **Discord Status** checks the link state using `argon::discord::getLinkState()`.

Argon dependency: `dankmeme.argon >= 2.0.0`.

## Security note

This is a client-side integration test. Do not send Argon access tokens to untrusted endpoints or store them. If a real service needs to verify a user, perform token validation on a trusted backend over HTTPS.
