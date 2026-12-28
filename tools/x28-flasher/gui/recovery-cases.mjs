/* Evidence boundaries for an unbootable X28. These are guidance, never write authorization. */
export const RECOVERY_CASES = Object.freeze([
  {
    signal: "No MediaTek serial port in the watch",
    route: "Check direct data cable, power and host USB/driver access. A driverless USB device can be missed by this watch; do not infer a damaged preloader from this result alone.",
  },
  {
    signal: "Port appears, handshake fails",
    route: "Arm the listener before applying power, inspect the host/backend error and follow changing port numbers. No flash write has been reached.",
  },
  {
    signal: "DA reached, NAND read fails",
    route: "Keep the session and capture the exact error. Try a read-only named-partition check. An incomplete read is evidence, not a backup that authorizes writing.",
  },
  {
    signal: "NAND readable, misc agrees, tries below five",
    route: "Back up this unit completely. A guarded write to its selected rootfs may be possible with a compatible, known-good source and exact read-back. A backup taken after the failure may contain the same broken rootfs.",
  },
  {
    signal: "misc ambiguous or try budget exhausted",
    route: "Preserve the backup and boot record. If an OS boots, the SSH boot-order route can be reviewed. Without a running OS, this release has no verified off-device misc repair.",
  },
  {
    signal: "Preloader transport unavailable after host checks",
    route: "No NAND command can run. X28 BROM keys and test-point pads are not validated here; identify the exact board and obtain hardware evidence before any board-level intervention.",
  },
  {
    signal: "A write stops or loses acknowledgement",
    route: "Keep the run record and power state for review. Do not retry, switch slots or reboot automatically. An unacknowledged misc write is not a successful write even if a later read matches old bytes.",
  },
]);
