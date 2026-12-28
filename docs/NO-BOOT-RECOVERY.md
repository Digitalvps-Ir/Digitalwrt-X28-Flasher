# Recovery when the X28 OS does not boot

The modem may show only its power light while the MediaTek USB preloader and Download Agent still work. In that case the desktop application can identify the unit, capture NAND, and perform a guarded rootfs write without OpenWrt, vendor firmware or SSH running. A healthy modem need not be reset or reflashed to test this workflow.

| Observation | Next step | Write permitted by the guided path? |
| :-- | :-- | :-- |
| MediaTek USB port changes number or appears briefly | Arm Identify before connecting modem power; review the port watch | Only after identification and all guards |
| DA reached, NAND table query fails | Keep that USB session; inspect named-partition reads | Only after a complete verified backup |
| No prior backup, NAND readable | Capture a complete backup tied to this unit's chip identity | After verification and image compatibility checks |
| Snapshot or unfinished backup only | Resume the same unit's backup if its identity is recorded; otherwise start a new full backup | No |
| Required partition remains unreadable | Preserve logs and partial evidence; investigate the NAND fault | No |
| Full backup was captured only after the boot failure | Treat its rootfs as an integrity-checked capture, not a known-good boot image; choose a compatible known-good source | Only after all write guards |
| Stored boot selection unreadable or ambiguous | Inspect `misc` read and preserve a backup; do not guess a slot | No |
| Selected slot already has 5 or more recorded tries | Preserve the backup and inspect the boot record; the next boot may switch slots | No guided rootfs write |
| No MediaTek serial port during a completed watch | Check direct data cable, power, host USB access and driver state; a driverless USB device may not appear in this watch | No |
| Preloader or DA never accessible | Obtain unit-specific hardware evidence for an entry path | No software-only NAND access |
| A write loses its completion acknowledgement | Preserve the run and obtain a fresh read-only capture if the transport recovers; classify bytes offline | No automatic retry or reboot |

## Guided desktop flow

1. On **Overview** or **Install OpenWrt**, select **The modem powers on but its OS does not boot**.
2. Connect a direct USB data cable while modem power is off. Start **Identify device**, wait for **USB listener ready — power on now**, then connect modem power. The app searches USB IDs rather than assuming a fixed COM number.
3. Check that the device identity, stored boot selection and selected slot's try count were read in the current USB session. The stored selection is a boot-record value, **not** proof that an OS is running. The preloader adds a try on the next boot and may switch slots at 6. A count of 5 or more, or an unreadable count, stops the no-boot guide because a USB rootfs write cannot reset `misc`.
4. Use **Device backup** to capture the entire readable NAND. Keep the backup on a drive with adequate free space. A five-partition snapshot does not satisfy the rootfs write guard. An old partial backup without a recorded chip identity cannot be resumed safely.
5. Select an image verified for this unit's chain, or restore a **known-good** rootfs from its own complete backup. A backup captured after the failure may reproduce that same failure even if its hashes pass. On the flash page, the no-boot guide offers only the stored boot slot. Review the exact target and typed confirmation. Wait for the write and read-back comparison.

## If a write completion reply is missing

An absent acknowledgement leaves the result **unknown**, even after the host sent every byte. Do not retry or reboot automatically. If a separate read-only session can obtain an exact-size capture of the target, compare it offline with the original and candidate:

```text
python3 tools/recovery/classify_uncertain_write.py --target misc --original ORIGINAL.bin --candidate CANDIDATE.bin --readback FRESH-READBACK.bin
```

The tool reads only local files and reports whether the captured bytes match the original, the candidate, or neither. For `misc`, it also requires all four captured boot records to agree before reporting a byte match. **Every result remains unverified as a write** because the DA did not acknowledge it; byte equality alone does not establish a safe boot, good guards or a repeatable USB `misc` writer. A short read, mixed record or third byte state is a stop. The same tool accepts `rootfs_a` or `rootfs_b` as the target. It does not import a hardware driver or open USB.

This procedure changes only the chosen rootfs partition. It does **not** change the boot selector or try count in `misc`. The main **Boot slots** screen needs a running modem and SSH. The separate low-level USB `misc` writer is experimental and has no successful X28 hardware acceptance evidence, so it is not used to turn a failed no-boot case into a claimed recovery. X28 BROM or test-point entry is not documented and validated by this project. See the upstream [recovery notes](https://github.com/mralinp/zlt-x28-openwrt/blob/main/docs/RECOVERY.md) and [boot-flow analysis](https://github.com/mralinp/zlt-x28-openwrt/blob/main/docs/research/slot-b-reuse.md).

## Evidence boundary

Software tests can validate the decision path, identity checks, packaging and offline read-back classification. They cannot establish that a specific damaged board exposes preloader USB, that its NAND remains readable, or that a new USB `misc` write works. The expanded failure matrix is available in **Overview → OS does not boot → Failure scenarios**. This release was not tested by reflashing the owner's working recovered modem.

### Offline hardware-route simulation

Run `python3 tools/recovery/simulate_hardware_routes.py --scenario all` to exercise the guarded `misc` session engine against a synthetic 1 MiB boot record and fake Download Agent. The report models an acknowledged complete write, a complete write without acknowledgement, no change, a partial record, and a corrupt read-back. The latter four must stop with one write attempt and no automatic retry or reboot. It also distinguishes a simulated `0e8d:2000` Preloader enumeration from `0e8d:0003` BROM enumeration; a Reset-button instruction or a USB name alone does not establish a BROM handshake. The simulator makes no USB, SSH, NAND or GPIO calls and every result is marked `simulated_only` or `hardware_verified: false`.

This completes the **offline software test** for both uncertain routes, not their hardware acceptance. A separate X28 DU test board or independently reviewable capture is needed for BROM entry (board revision, USB ID and successful protocol handshake) and for USB `misc` writing (same-unit backup, DA acknowledgement, complete independent read-back of all four records and a verified boot). Do not use the working router to manufacture this evidence.
