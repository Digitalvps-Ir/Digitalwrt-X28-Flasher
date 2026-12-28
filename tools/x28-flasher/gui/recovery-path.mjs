/* Read-only decisions for the overview. No step authorizes a flash or a retry. */
export function recoveryStep(st, diagnostics, { noBoot = false } = {}) {
  if (!st) return { title: "Checking the workstation", detail: "Loading the local recovery state." };
  if (st.job?.running) return {
    title: "Operation in progress",
    detail: "Keep the current session open. Follow its live log and wait for the result before starting another action.",
  };
  if (st.setup?.restart) return {
    title: "Finish tool setup", detail: "Restart the app to load the installed USB tools.", action: "restart", label: "Restart app",
  };
  if (!st.loader?.ok) return {
    title: "Select the download agent", detail: "Choose the DA_BR.bin for this hardware before opening a USB session.", action: "loader", label: "Choose DA file",
  };
  const failure = diagnostics?.result?.code;
  if (failure === "USB_BACKEND" || failure === "ACCESS_DENIED") return {
    title: "Fix host USB access first",
    detail: diagnostics.result.advice,
    action: "du-diagnostics", label: "Check USB host",
  };
  if (failure === "TRANSFER_INTERRUPTED") return {
    title: "Preserve the partial read",
    detail: st.backup_resume
      ? "Resume the same backup folder. Completed chunks stay available; a stopped write needs separate review."
      : "Keep the run log and inspect the last completed read before another operation. Do not retry a write automatically.",
    screen: st.backup_resume ? "backup" : "read", label: st.backup_resume ? "Resume backup" : "Inspect NAND",
  };
  if (failure === "NAND_TABLE_UNAVAILABLE") return {
    title: "DA reached; inspect NAND",
    detail: "The USB handshake succeeded. Keep the current connection and use a named-partition read to diagnose the NAND path.",
    screen: "read", label: "Inspect NAND",
  };
  if (failure === "HANDSHAKE_TIMEOUT") return {
    title: "USB arrived; handshake did not finish",
    detail: "Check the direct USB data cable and stable modem power. Arm the listener before connecting power. The port number is not fixed; review the port watch before another attempt.",
    action: "du-diagnostics", label: "Review USB watch",
  };
  if (noBoot && !st.info_current && diagnostics?.monitor?.no_arrival_observed) return {
    title: "No MediaTek serial port recorded",
    detail: "The watch saw no matching serial port during its recorded interval. A driverless USB device may still have arrived. Check cable, power and host access. If the preloader is damaged, X28 BROM or test-point entry needs hardware evidence; this app cannot reach NAND without a USB transport.",
    action: "du-diagnostics", label: "Review USB watch",
  };
  if (failure === "DA_REACHED" && !st.info_current) return {
    title: "Handshake reached the DA",
    detail: "The first USB stage succeeded. If the session is still connected, identification reuses it without another power cycle.",
    action: "connect", label: "Read device identity",
  };
  if (!st.info_current) return {
    title: "Identify this modem",
    detail: "The USB listener starts before the power-on prompt and follows MediaTek USB IDs when COM numbers change.",
    action: "connect", label: "Identify device",
  };
  if (st.backup_resume) return {
    title: "Resume this unit's backup",
    detail: "Use the same folder so already verified chunks are retained. The USB session stays open.",
    screen: "backup", label: "Open backup",
  };
  if (!st.build?.backups?.length) return {
    title: noBoot ? "Capture the unbootable unit over USB" : "Back up this unit",
    detail: noBoot ? "The OS need not boot for a DA backup. Capture and verify this unit's NAND before any write. If a required partition cannot be read, keep the partial evidence; it does not authorize a flash." : "Capture and verify the full board before writing. NAND size and read speed determine the time.",
    screen: "backup", label: "Open backup",
  };
  if (noBoot) {
    const slot = String(st.info?.boot_slot || "").toLowerCase();
    if (slot !== "a" && slot !== "b") return {
      title: "Boot selection is unreadable",
      detail: "Do not guess a slot or write misc. Inspect the NAND read result and preserve this unit's backup before choosing a target.",
      screen: "read", label: "Inspect NAND",
    };
    const tries = st.info?.boot_tries;
    if (!Number.isInteger(tries) || tries < 0 || tries >= 5) return {
      title: "Boot try budget is exhausted or unknown",
      detail: "The preloader may switch slots at try 6. A USB rootfs write does not reset misc or its try counter. Preserve the backup and inspect the boot record; do not treat a rootfs rewrite as a verified recovery route here.",
      screen: "read", label: "Inspect NAND",
    };
    return {
      title: `Review recovery of stored slot ${slot.toUpperCase()}`,
      detail: `The USB read reports the stored boot selection, not a running OS. It has ${tries} recorded tries; the next boot adds one. Review the verified backup and image, then explicitly confirm a write to that slot. The boot selector stays unchanged.`,
      screen: "flash", label: "Review USB recovery",
    };
  }
  return {
    title: "Review the recovery source",
    detail: "A completed backup folder is listed. Verify it belongs to this unit, then choose a signed image or build from its backup. The app checks compatibility before any write.",
    screen: "build", label: "Choose firmware image",
  };
}
