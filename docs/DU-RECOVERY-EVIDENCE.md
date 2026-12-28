# X28 DU recovery evidence and release boundary

This document records lessons from the owner's earlier X28 DU recovery session. The modem now boots, provides Wi-Fi, and was reported to provide cellular internet. **Do not reset or reflash that working unit to test this application.** The historical recovery is operational evidence for the design, not a byte-for-byte test of every later desktop release.

## What the recovery session established

- The damaged unit initially stopped at its power light. The Windows host showed short USB arrivals and changing COM numbers during power-on. A fixed COM selection was therefore unreliable.
- The session later reached the preloader handshake and Download Agent stage 2. That distinguished an initial USB enumeration problem from a later NAND transfer problem; a failed GPT read alone did not prove that the DA connection had failed.
- The successful recovery proceeded through a guarded NAND write and read-back, followed by a normal boot. The owner then reported Wi-Fi access and cellular internet. The current repository does not contain unit-specific NAND backups, identity data or private session logs.
- In that run, the DA accepted the full 64 MiB rootfs transfer but its completion acknowledgement timed out. A separate read-only session later captured the entire rootfs and found exact candidate bytes; `misc` still matched its prior capture. The owner then booted the image successfully. This was an observed recovery of that unit, not proof that an unacknowledged write is generally safe or that USB writes to `misc` work.
- Long rootfs reads had failed during that investigation. The recovery reader uses bounded 4 MiB pieces and preserves only fully read pieces on a failure; it does not turn a partial read into a valid backup.
- The host disk can fill before a full verified backup and its archive finish. Check destination capacity before the USB session, then bind a new capture to the live chip identity before the first partition read. Do not combine a partial folder with data from another unit.

## Design and test consequences

- Arm the USB listener before displaying the power-on instruction. Discover MediaTek devices by USB VID/PID on each search; never assume COM6, COM8 or any other number will persist.
- The selectable 10/20/50 ms values are **search delays**, not a guaranteed time to enumerate Windows USB or finish the four-byte handshake. A failed handshake releases only the host handle before another bounded search. It does not reset modem power, upload a DA again after a write, or retry a NAND write.
- Report host USB/backend errors, a reached DA and a later transfer interruption separately. Keep the connection open across read-only checks when it is healthy.
- A failed GPT/partition-table query after DA stage 2 does not undo the successful handshake. Inspect the named-partition read path in the same live session before changing drivers or power-cycling.
- The desktop guide must not instruct a power cycle after a successful Identify or Backup while that USB session remains connected. A new USB session clears the previous device identity; the overview labels a disconnected result as last observed.
- The overview recommends only the next **reviewable** step. It does not skip backup verification, typed write confirmation, chip/layout checks, or read-back. Quick host triage is not a promise that a complete 1 GiB NAND backup and write finish in minutes.
- Run synthetic transition tests, full unit tests, frozen-app tests and installed-app smoke tests without using the working modem. Verify release checksums after download. These tests prove packaging and software behavior, not universal hardware compatibility.
- For an OS that does not boot, USB Identify can report the stored boot selection and USB Backup can capture NAND without SSH. The guided flash target is limited to that stored selection and still requires a complete verified backup. A partial snapshot or a prior observation is not enough. This software guard does not establish that USB `misc` writes work, nor does it supply an undocumented BROM/test-point entry method.
- The preloader's selected-slot try counter is read from four agreeing `misc` copies. A rootfs rewrite does not reset this counter; with five recorded tries, the next boot can trigger the six-try fallback instead of starting the newly written rootfs. The no-boot guide therefore blocks an unknown count or one of five or more. A serial-port watch cannot prove that no driverless USB device enumerated.
- A finished backup proves captured bytes and unit identity, not that a rootfs captured after a failure can boot. The no-boot panel lists evidence-led routes for host, handshake, DA, NAND, boot-record and stopped-write failures. The offline uncertain-write classifier never converts a missing DA acknowledgement into a verified write.

The upstream [usage guide](https://github.com/mralinp/x28-flasher/blob/main/docs/USAGE.md) and [recovery guide](https://github.com/mralinp/zlt-x28-openwrt/blob/main/docs/RECOVERY.md) explain the supported backup and write boundaries. An [independent DU report](https://github.com/mralinp/zlt-x28-openwrt/issues/629) describes a separate unit; it is not acceptance evidence for this build.
