import assert from "node:assert/strict";
import test from "node:test";
import { recoveryStep } from "../../tools/x28-flasher/gui/recovery-path.mjs";

const base = () => ({
  setup: { restart: false }, loader: { ok: true },
  info: null, info_current: false, session: null,
  build: { backups: [] }, backup_resume: false, job: null,
});

test("the guide never calls a stale, disconnected identity current", () => {
  const st = { ...base(), info: { hwcode: 2450 } };
  assert.equal(recoveryStep(st).action, "connect");
  st.info_current = true;
  assert.equal(recoveryStep(st).screen, "backup");
});

test("a failed NAND table read after DA recommends inspection, not a driver change", () => {
  const st = base();
  assert.equal(recoveryStep(st, { result: { code: "NAND_TABLE_UNAVAILABLE" } }).screen, "read");
  assert.equal(recoveryStep(st, { result: { code: "USB_BACKEND", advice: "Host error" } }).action, "du-diagnostics");
  assert.equal(recoveryStep(st, { result: { code: "DA_REACHED" } }).action, "connect");
  assert.equal(recoveryStep(st, { result: { code: "HANDSHAKE_TIMEOUT" } }).action, "du-diagnostics");
});

test("a partial backup resumes in the same folder and a running job has no competing action", () => {
  const st = { ...base(), backup_resume: true, info_current: true };
  assert.equal(recoveryStep(st).screen, "backup");
  assert.equal(recoveryStep(st, { result: { code: "TRANSFER_INTERRUPTED" } }).screen, "backup");
  st.job = { running: true };
  assert.equal(recoveryStep(st).action, undefined);
});

test("a listed backup leads to source review, never straight to writing", () => {
  const st = { ...base(), info_current: true, build: { backups: ["capture"] } };
  assert.equal(recoveryStep(st).screen, "build");
});

test("no-boot guidance captures a backup, then selects the stored slot without claiming a boot", () => {
  const st = { ...base(), info_current: true, info: { boot_slot: "b", boot_tries: 2 } };
  assert.equal(recoveryStep(st, null, { noBoot: true }).screen, "backup");
  st.build.backups = ["/verified"];
  const ready = recoveryStep(st, null, { noBoot: true });
  assert.equal(ready.screen, "flash");
  assert.match(ready.detail, /stored boot selection, not a running OS/);
  st.info.boot_tries = 5;
  assert.equal(recoveryStep(st, null, { noBoot: true }).screen, "read");
  st.info.boot_tries = 2;
  st.info.boot_slot = null;
  assert.equal(recoveryStep(st, null, { noBoot: true }).screen, "read");
  st.info_current = false;
  assert.equal(recoveryStep(st, { monitor: { no_arrival_observed: true } }, { noBoot: true }).action, "du-diagnostics");
});
