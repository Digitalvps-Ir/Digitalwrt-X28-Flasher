# Digitalwrt X28 Flasher 0.7.0

Public Windows x64 installer and portable ZIP, and Linux x86_64 Debian package. macOS is not part of this release. Download the packages and matching `SHA256SUMS-*.txt` from this release and verify the checksum before running them. Keep the Windows portable `_internal` folder beside the launcher. The Windows installer is currently unsigned.

## Changes since 0.6.1

- A rootfs A/B image flash can use the boot-chain and modem-side hashes from the target unit's **complete verified backup**, rather than assuming every X28 DU matches one reference unit. Both slot copies must match, the kernel must be `4.19.205`, and the usual layout, DA, host-code, confirmation, journal and read-back checks remain. Based on [upstream PR #155](https://github.com/mralinp/x28-flasher/pull/155), with its authorship retained in this derivative.
- **Build from my backup** records the source backup's stock rootfs and chain beside its image. A unit with another chain accepts only an image bound to that same backup; a generic release download is refused. Cached stock extraction is also tied to the source rootfs hash. The failure seen on other DU units is described in [upstream issue #187](https://github.com/mralinp/x28-flasher/issues/187).
- Restore the local-image builder's container to a pinned Python 3.12 base compatible with its locked `zstandard` dependency, and add an automated container build/import check. The previous Python 3.15 mismatch is documented in [upstream issue #181](https://github.com/mralinp/x28-flasher/issues/181).
- Document exactly which operations still use reference-unit guards: `misc` slot-selector sessions and stock Root access. A compatible rootfs write does not prove those paths are compatible.

Acceptance includes unit tests, frontend tests, Windows and Linux package builds, frozen-app tests, installed-app smoke tests, firmware-tools container build/import test, and independently checked release checksums. The owner's recovered X28 DU was **not reset, reflashed or used for this release test**. Upstream PR #155 reports hardware use on separate units; it is not a hardware test of this build or every DU variant. A failed identity or compatibility check must remain a stop.

Digitalwrt X28 Flasher is derived from [mralinp/X28 Flasher](https://github.com/mralinp/x28-flasher) under GPL-3.0. Bundled third-party components retain their own provenance; this license does not itself grant rights in vendor firmware or unit-specific backups. Do not publish modem dumps, credentials, IMEI, serial numbers or diagnostic logs without reviewing them.
