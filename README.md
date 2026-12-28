<p align="center"><a href="README.md"><strong>English</strong></a> · <a href="README.fa.md">فارسی</a></p>

![Digitalwrt X28 Flasher recovery workflow](docs/assets/readme-hero.svg)

<h1 align="center">Digitalwrt X28 Flasher</h1>
<p align="center">A guided recovery and flashing application for the ZLT X28 DU · Windows x64 and Linux x86_64</p>

<p align="center"><a href="https://github.com/Digitalvps-Ir/Digitalwrt-X28-Flasher/releases/latest"><strong>Download the latest release</strong></a> · <a href="docs/USAGE.md">Usage guide</a> · <a href="docs/DU-RECOVERY-EVIDENCE.md">Recovery evidence</a></p>

> [!IMPORTANT]
> A working modem does not need to be reset or reflashed to test this app. Keep a complete verified backup of the **same physical unit** before a write. A failed identity check is a stop, never a prompt to bypass the guard.

## The recovery path

```mermaid
flowchart LR
    A[Discover USB device] --> B[Identify hardware]
    B --> C[Back up this unit]
    C --> D{Choose source}
    D -->|Signed release, reference chain| E[Verify image]
    D -->|Different chain| F[Build from this backup]
    F --> E
    E --> G[Confirm target and write]
    G --> H[Read back and compare]
```

The listener is armed **before** the app asks you to connect modem power. It discovers MediaTek devices by USB VID/PID on each search rather than retaining a COM number. The selectable 10/20/50 ms values are delays between searches, not guaranteed handshake times. A failed write is never retried automatically.

If the modem powers on but the OS does not boot, select **The modem powers on but its OS does not boot**. Identification and backup use USB and do not require SSH. The guided write targets only the boot slot stored in this unit's current USB read; it does not change boot order or reset its try count. A count of five or more, an unreadable slot or count, incomplete backup, or unavailable USB/DA transport stops the guided write. See [no-boot recovery](docs/NO-BOOT-RECOVERY.md).

The no-boot panel also lists the recovery route and evidence limit for each failure stage. A backup made after the failure may contain the broken rootfs; its checksum alone does not prove that it boots. A local, read-only [uncertain-write classifier](docs/NO-BOOT-RECOVERY.md#if-a-write-completion-reply-is-missing) helps interpret a fresh NAND read-back without repeating an unacknowledged write.

## Download and install

| Platform | Package | Start |
| :-- | :-- | :-- |
| Windows x64 | Installer or portable ZIP | `Digitalwrt X28 Flasher.exe` |
| Debian / Ubuntu x86_64 | `.deb` | App menu or `x28-flasher` |

Get the packages and matching `SHA256SUMS-*.txt` from the [latest release](https://github.com/Digitalvps-Ir/Digitalwrt-X28-Flasher/releases/latest). Verify the SHA-256 checksum before running a download. Keep the portable ZIP's `_internal` folder beside the executable. The Windows installer is currently unsigned. No macOS package is published.

## First use

The **Guided recovery** card on Overview suggests the next reviewable step from the current USB session and latest diagnostic stage. It distinguishes a host USB error, a successful DA handshake followed by a failed NAND table read, and a stopped transfer. A successful Identify or Backup keeps the USB session open for the next action. The card never starts a write or skips its checks. Backup checks folder compatibility and host disk capacity before opening USB, then binds a new capture to the modem's chip identity. Connection triage can be quick; a full NAND backup, image build and verified write have no fixed minutes-long completion time.

1. Keep the modem's firmware files and backups outside the application folder in a private location.
2. Connect a direct USB **data** cable to the modem, leaving modem power off. Open **Overview → Identify device**.
3. Follow the on-screen power sequence. Connect power only after **USB listener ready — power on now** appears.
4. Inspect the reported device, then capture and verify a backup before writing whenever it can be read.
5. Choose the image and target slot deliberately. Review the exact confirmation and wait for read-back verification.

Read the [full usage guide](docs/USAGE.md) before a write. An A/B slot name does not guarantee that the other slot still contains stock firmware.

## Compatibility and guardrails

| Operation | Device evidence required | What the app checks |
| :-- | :-- | :-- |
| Rootfs A/B image write | Complete verified backup of this unit | Layout, DA, backup identity and boot chain; different chains require an image built from that same backup |
| Stock SSH access on slot B | Fresh complete backup for a different chain; quick five-partition snapshot only for the reference chain | Source `rootfs_b`, live chip identity, chain, rehearsal and read-back |
| Boot order | Root SSH to the running modem | Four agreeing `misc` records, full `misc` backup and per-copy read-back over SSH |

For a different boot chain, both slot copies must match and the stock kernel must be `4.19.205`. A generic signed release image is refused on that unit; use **Build from my backup**. The main Boot order screen uses SSH and reads that unit's own `misc` record. The separate low-level USB `misc` write route is experimental and has no hardware acceptance for this release. See the [DU edition notes](docs/DU-EDITION.md).

## Inside the app

| Screen | Purpose |
| :-- | :-- |
| Overview | Device identity, USB port diagnostics and no-boot guidance |
| Device backup | Capture partitions and verify their hashes |
| Stock SSH access | Build and rehearse a key-only stock slot B overlay |
| Firmware image | Download a signed image or build one from this unit's backup |
| Install OpenWrt | Guarded rootfs write or restore with exact read-back |
| Boot slots | Read and change boot priority over SSH |
| NAND verification | Compare a partition with the saved backup |
| Serial console | Capture UART output for recovery evidence |

![Desktop preview of Digitalwrt X28 Flasher](docs/preview-digitalwrt-desktop.png)

<p align="center"><a href="docs/preview-digitalwrt-mobile.png">Mobile-width preview</a></p>

## Build and verification

The frontend lives in `tools/x28-flasher/gui/`, the local API in `tools/x28-flasher/gui.py`, and the guarded recovery tools in `tools/recovery/`. See [CONTRIBUTING.md](CONTRIBUTING.md) for development and [SECURITY.md](SECURITY.md) for reporting a vulnerability. CI runs Python and frontend tests, builds the firmware-tools container, creates the Windows and Linux packages, and smoke-tests the installed apps. These software tests cannot prove compatibility with every physical unit. The owner's recovered DU modem was not reset or reflashed for release testing.

## Credits and license

Based on [X28 Flasher by mralinp](https://github.com/mralinp/x28-flasher), with the unit-bound chain approach credited to [upstream PR #155](https://github.com/mralinp/x28-flasher/pull/155). This derivative is distributed under [GPL-3.0](LICENSE); bundled third-party components keep their own notices. The [OpenWrt firmware project](https://github.com/mralinp/zlt-x28-openwrt) is separate. Do not publish modem dumps, device identifiers, passwords or private keys in an issue.
