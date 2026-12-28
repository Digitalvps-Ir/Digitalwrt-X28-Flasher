# Digitalwrt X28 Flasher 0.8.3

Public Windows x64 installer and portable ZIP, and Linux x86_64 Debian package. Verify each package with the matching `SHA256SUMS-*.txt`. The Windows installer remains unsigned. No macOS package is published.

## Changes since 0.8.2

- Check whether a backup folder can actually be resumed **before** the USB power-on sequence. A sealed folder, unfinished legacy capture without chip identity, malformed identity, or mismatched snapshot selection now produces an immediate explanation.
- The desktop no longer labels an incompatible partial folder as resumable. It keeps the folder selected so the user can see the reason and choose a new location.
- Preserve the explicit **Allow an incomplete backup** choice through the desktop preflight and the command-line backup. A degraded capture can continue only with that option enabled.
- Add synthetic tests for preflight, desktop state and the API. No physical modem was reset or reflashed for this release.
