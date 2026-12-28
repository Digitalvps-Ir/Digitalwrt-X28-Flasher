import assert from "node:assert/strict";
import test from "node:test";
import { RECOVERY_CASES } from "../../tools/x28-flasher/gui/recovery-cases.mjs";

test("the offline matrix covers transport, NAND, boot record and interrupted writes without promising misc USB repair", () => {
  const guidance = RECOVERY_CASES.map(({ signal, route }) => `${signal}: ${route}`).join("\n");
  for (const stage of ["serial port", "handshake", "DA reached", "NAND readable", "misc ambiguous", "Preloader transport", "write stops"]) {
    assert.match(guidance.toLowerCase(), new RegExp(stage.toLowerCase()));
  }
  assert.match(guidance, /backup taken after the failure may contain the same broken rootfs/i);
  assert.match(guidance, /no verified off-device misc repair/i);
  assert.match(guidance, /test-point pads are not validated/i);
});
