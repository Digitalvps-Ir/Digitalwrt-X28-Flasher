"""DU preloader polling for the already-pinned mtkclient Port instance.

The device discovery and four-byte handshake remain mtkclient's own methods.
Repeated host errors are logged at most once per five seconds. No write or DA
transfer is retried here.
"""
import os
import time
from types import MethodType

PROFILES = ("auto", "10", "20", "50")


def selected_profile(value=None):
    value = value if value is not None else os.environ.get("X28_USB_POLL_MS", "auto")
    if str(value) not in PROFILES:
        raise ValueError("USB poll profile must be auto, 10, 20 or 50 ms")
    return str(value)


def poll_seconds(profile, elapsed):
    """Auto starts at 10 ms and backs off to 25 ms after one minute."""
    return (0.01 if elapsed < 60 else 0.025) if profile == "auto" else int(profile) / 1000


def release_failed_connection(port):
    """Drop only the host handle after a failed preloader handshake."""
    if not port.cdc.connected:
        return
    try:
        port.cdc.close()  # reset=False; never power-cycle or reset the modem
    except Exception as err:
        port.debug(f"Could not close failed USB handshake: {err}")
    finally:
        port.cdc.connected = False


def handshake(self, maxtries=None, loop=0):
    """Keep mtkclient's device search and handshake; shorten only its idle gap."""
    profile = getattr(self, "_x28_poll_profile", None) or selected_profile()
    started = getattr(self, "_x28_poll_started", time.monotonic())
    notice_at = time.monotonic() + 5
    # Preloader.init() passes 100 tries and then restarts this method. Preserve
    # roughly ten seconds per round instead of spamming a retry every second.
    if maxtries == 100:
        maxtries = max(100, round(10 / poll_seconds(profile, time.monotonic() - started)))
    tries = 0
    error_streak = 0
    last_error = None
    while not self.cdc.connected:
        if maxtries is not None and tries >= maxtries:
            break
        tries += 1
        try:
            self.cdc.connected = self.cdc.connect()
            error_streak = 0
            last_error = None
            if self.cdc.connected:
                if self.run_handshake():
                    return True
                release_failed_connection(self)
        except Exception as err:
            release_failed_connection(self)
            error_streak += 1
            if str(err) != last_error or time.monotonic() >= notice_at:
                self.warning(f"USB enumeration error: {err}")
                last_error = str(err)
                notice_at = time.monotonic() + 5
            self.debug(str(err))
        now = time.monotonic()
        if now >= notice_at:
            self.info("Still waiting for the preloader; keep the listener armed before powering the modem.")
            notice_at = now + 5
        if not self.cdc.connected:
            gap = poll_seconds(profile, now - started)
            time.sleep(max(gap, 0.05) if error_streak >= 20 else gap)
    return False


def install(port, profile=None):
    """Bind only this session's Port; do not modify the shared mtkclient installation."""
    chosen = selected_profile(profile)
    port._x28_poll_started = time.monotonic()
    port._x28_poll_profile = chosen
    port.handshake = MethodType(handshake, port)
    return chosen
