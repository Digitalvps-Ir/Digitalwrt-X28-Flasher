# Recovery when the X28 OS does not boot

The modem may show only its power light while the MediaTek USB preloader and Download Agent still work. In that case the desktop application can identify the unit, capture NAND, and perform a guarded rootfs write without OpenWrt, vendor firmware or SSH running. A healthy modem need not be reset or reflashed to test this workflow.

| Observation | Next step | Write permitted by the guided path? |
| :-- | :-- | :-- |
| MediaTek USB port changes number or appears briefly | Arm Identify before connecting modem power; review the port watch | Only after identification and all guards |
| DA reached, NAND table query fails | Keep that USB session; inspect named-partition reads | Only after a complete verified backup |
| No prior backup, NAND readable | Capture a complete backup tied to this unit's chip identity | After verification and image compatibility checks |
| Snapshot or unfinished backup only | Resume the same unit's backup if its identity is recorded; otherwise start a new full backup | No |
| Required partition remains unreadable | Preserve logs and partial evidence; investigate the NAND fault | No |
| Stored boot selection unreadable or ambiguous | Inspect `misc` read and preserve a backup; do not guess a slot | No |
| No MediaTek USB arrival during a completed watch | Check direct data cable, power, host USB access and driver state | No |
| Preloader or DA never accessible | Obtain unit-specific hardware evidence for an entry path | No software-only NAND access |

## Guided desktop flow

1. On **Overview** or **Install OpenWrt**, select **The modem powers on but its OS does not boot**.
2. Connect a direct USB data cable while modem power is off. Start **Identify device**, wait for **USB listener ready — power on now**, then connect modem power. The app searches USB IDs rather than assuming a fixed COM number.
3. Check that the device identity and stored boot selection were read in the current USB session. The stored selection is a boot-record value, **not** proof that an OS is running.
4. Use **Device backup** to capture the entire readable NAND. Keep the backup on a drive with adequate free space. A five-partition snapshot does not satisfy the rootfs write guard. An old partial backup without a recorded chip identity cannot be resumed safely.
5. Select an image verified for this unit's chain, or restore a rootfs from its own complete backup. On the flash page, the no-boot guide offers only the stored boot slot. Review the exact target and typed confirmation. Wait for the write and read-back comparison.

This procedure changes only the chosen rootfs partition. It does **not** change the boot selector in `misc`. The main **Boot slots** screen needs a running modem and SSH. The separate low-level USB `misc` writer is experimental and has no successful X28 hardware acceptance evidence, so it is not used to turn a failed no-boot case into a claimed recovery. X28 BROM or test-point entry is not documented and validated by this project. See the upstream [recovery notes](https://github.com/mralinp/zlt-x28-openwrt/blob/main/docs/RECOVERY.md).

## Evidence boundary

Software tests can validate the decision path, identity checks, packaging and read-back logic. They cannot establish that a specific damaged board exposes preloader USB, that its NAND remains readable, or that a new USB `misc` write works. This release was not tested by reflashing the owner's working recovered modem.
