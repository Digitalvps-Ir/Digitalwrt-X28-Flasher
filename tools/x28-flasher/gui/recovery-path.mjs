/* Read-only decisions for the overview. No step authorizes a flash or a retry. */
export function recoveryStep(st, diagnostics) {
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
    title: "Prepare the listener before power",
    detail: "Check the direct USB data cable and stable modem power. Start read-only identification first; connect power only at the ready prompt. The COM number is not fixed.",
    action: "connect", label: "Identify again",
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
    title: "Back up this unit",
    detail: "Capture and verify the full board before writing. NAND size and read speed determine the time.",
    screen: "backup", label: "Open backup",
  };
  return {
    title: "Review the recovery source",
    detail: "A completed backup folder is listed. Verify it belongs to this unit, then choose a signed image or build from its backup. The app checks compatibility before any write.",
    screen: "build", label: "Choose firmware image",
  };
}
