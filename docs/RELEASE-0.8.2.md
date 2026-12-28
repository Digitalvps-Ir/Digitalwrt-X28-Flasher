# Digitalwrt X28 Flasher 0.8.2

Public Windows x64 installer and portable ZIP, and Linux x86_64 Debian package. Verify each package with the matching `SHA256SUMS-*.txt`. The Windows installer remains unsigned. No macOS package is published.

## Changes since 0.8.1

- Check the destination disk before opening a USB session for a backup. The desktop app reports the required and available space inline; the command-line backup has the same gate. A standard 1,022 MiB layout needs about 2.5 GiB of free host space for verified capture and the uncompressed archive.
- Bind every new full backup to the connected modem's chip identity before the first partition read. A partially captured folder cannot be resumed with a different unit.
- Refuse to resume an unfinished legacy backup folder that lacks chip identity. Start a new folder; sealed older archives can still be read.
- Clarify when the optional second read is enabled and correct the Stock SSH access warning about live guard checks.

The low-space and cross-device cases were tested with synthetic data. The owner's working modem was not reset or reflashed for release testing. A full NAND backup, image build and verified write have no guaranteed minutes-long completion time.
