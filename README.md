# Digitalwrt X28 Flasher

Digitalwrt X28 Flasher is a dedicated recovery application for the **ZLT X28 DU**. Its Windows and Linux desktop interfaces guide device identification, backup, firmware preparation, guarded flashing, boot slot management, NAND verification and serial console capture.

The DU connection path starts listening before asking you to connect modem power. It discovers MediaTek devices by USB VID/PID on each search rather than a saved COM number. The diagnostics panel records COM appearance and possible renumbering, host USB prerequisites and the last connection stage. A 10 ms polling interval is an interval between searches, not a guarantee of handshake completion.

## Download and preview

Download the Windows x64 installer or portable ZIP, or the Linux x86_64 Debian package, from the [latest release](https://github.com/Digitalvps-Ir/Digitalwrt-X28-Flasher/releases/latest). Verify each downloaded package with its platform's `SHA256SUMS-*.txt`. The portable package contains the native launcher, backend, dependencies and license notices; keep its `_internal` folder beside the launcher. No macOS package is published for this edition.

![Digitalwrt X28 Flasher desktop preview](docs/preview-digitalwrt-desktop.png)

[Mobile-width preview](docs/preview-digitalwrt-mobile.png)

## Get started

1. On Windows, run the installer or extract the portable ZIP and launch **Digitalwrt X28 Flasher.exe**. Keep the portable `_internal` directory beside the executable. On Debian/Ubuntu x86_64, install the `.deb` and launch `x28-flasher`.
2. Keep the modem's own firmware images and backups in a private location outside the application folder.
3. Connect the modem's USB data cable directly to the computer, with modem power off. Open **Overview** and choose **Identify device**.
4. Follow the on-screen power sequence. The app displays **USB listener ready — power on now** only after its listener starts.
5. Inspect the identified hardware and take a backup before a write when the device can be read.

The [DU edition guide](docs/DU-EDITION.md) explains the USB/COM diagnostics, polling profiles, limitations and validation. [Recovery evidence and release boundaries](docs/DU-RECOVERY-EVIDENCE.md) distinguish the earlier successful X28 DU repair from synthetic release tests. The [full usage guide](docs/USAGE.md) documents the underlying recovery workflow. Use only a verified image and backup belonging to the intended physical unit.

## Device compatibility

The app checks the partition layout, download agent and backup before a write. For a unit with a different boot chain from the reference unit, a new OpenWrt image must be built with **Build from my backup** using that unit's complete verified backup. The image is bound to the backup's stock rootfs and boot chain. A generic release image is refused for that unit. The two boot-chain copies must match and the stock kernel must be `4.19.205`; a unit outside these checks is unsupported by this write path.

Boot-slot `misc` sessions and stock Root access still have reference-unit guards. A supported rootfs write does not imply these other operations are supported on the same unit. The [usage guide](docs/USAGE.md) describes the separate steps and their requirements. A failed guard is a stop, never a reason to bypass it.

## Application map

| Screen | Purpose |
| --- | --- |
| Overview | Device status, USB/COM diagnostics and workflow entry points |
| Device backup | Read and verify partitions without writing to the modem |
| Stock SSH access | Prepare guarded SSH access to the stock image in slot B |
| Firmware image | Download a signed image or build one from this unit's backup |
| Install OpenWrt | Write the selected slot with confirmation and read-back checks |
| Boot slots | Choose the next boot slot on a running, reachable modem |
| NAND verification | Read a partition and compare it with a saved backup |
| Serial console | Capture UART output for recovery evidence |

## Development and verification

The desktop frontend is in `tools/x28-flasher/gui/`, the local API in `tools/x28-flasher/gui.py`, and the DU USB diagnostics in `tools/x28-flasher/du_diagnostics.py`. The recovery connection uses the pinned mtkclient build with the DU polling adapter in `tools/recovery/du_fast_handshake.py`. The Windows launcher is in `tools/x28-flasher/native/windows.cs`.

```bash
python3 -m unittest tests.desktop.test_du_diagnostics tests.desktop.test_du_handshake tests.desktop.test_gui
node --test tests/frontend/*.test.mjs
node --check tools/x28-flasher/gui/app.mjs
```

These tests exercise local behavior and synthetic device transitions. The earlier recovery of an X28 DU is recorded separately; no working modem should be reset or reflashed merely to test a desktop release. Compatibility with another unit or host remains unverified until that owner performs a normal, guarded recovery workflow.

## Credits and license

Digitalwrt X28 Flasher is based on [X28 Flasher](https://github.com/mralinp/x28-flasher) by mralinp. The original project and this derivative are distributed under the GPL-3.0 license in [LICENSE](LICENSE). The application keeps this attribution in **About & credits** and includes the license in the portable package. The [OpenWrt firmware research](https://github.com/mralinp/zlt-x28-openwrt) is a separate upstream project.
