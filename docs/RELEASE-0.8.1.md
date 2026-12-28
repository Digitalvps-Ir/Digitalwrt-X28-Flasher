# Digitalwrt X28 Flasher 0.8.1

Public Windows x64 installer and portable ZIP, and Linux x86_64 Debian package. Verify each package with the matching `SHA256SUMS-*.txt`. The Windows installer remains unsigned. No macOS package is published.

## Changes since 0.8.0

- Added a read-only Guided recovery card that suggests the next step from the current session, completed backup state and latest diagnostic stage. It does not start a flash or bypass the existing confirmation and read-back checks.
- Separate a failed GPT/partition-table read **after** Download Agent connection from a handshake failure. The guide recommends inspecting the named-partition read path in the same live session.
- Remove the misleading power-cycle instruction after a successful Identify or Backup. The open USB session can be reused. A new USB session clears the previous device identity; a disconnected identity is labelled as a previous observation.
- Update the Stock SSH access warning and guides to require a complete verified backup for a different boot chain. The quick five-partition snapshot remains reference-chain only.
- Add focused tests for the guide, diagnostics and identity lifetime. No modem was connected, reset or reflashed for release testing.

Fast host triage is useful, but a full NAND backup, image build and verified write have no guaranteed completion time of a few minutes. The software still stops on a failed device, layout, image or read-back check. The experimental USB `misc` write route remains without hardware acceptance; the normal Boot slots route uses SSH on a running modem.
