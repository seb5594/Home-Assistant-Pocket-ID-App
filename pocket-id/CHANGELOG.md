# Changelog

## 3.0.0-dev.20261207.5

- Fixed startup failure caused by CRLF line endings in s6 service type files.
- Moved s6 user service registration to the current `user-bundles.d` location.
- Added checks to keep s6 metadata LF-only and validate the service bundle layout.

## 3.0.0-dev.20261207.4

- Added immediate, secret-safe progress logs for backup discovery, archive extraction, SQLite verification, settings migration, and ownership updates.
- Check the source Pocket ID server version and bundled server compatibility before importing any backup data.
- Report migration stage and periodic byte/page progress so large backups no longer look silently stalled.

## 3.0.0-dev.20261207.3

- Added a Migration switch to enable or skip importing a legacy Pocket ID add-on backup.
- Changed the default external web UI port to 5594 while Pocket ID continues listening on container port 1411.
- Updated the Home Assistant Alpine base image to 3.25.

## 3.0.0-dev.20261207.2

- Fixed saving every app option: the optional GeoLite download URL now accepts its empty default, while non-empty values are checked at startup.
- Reorganized configuration order and labels into clear groups without renaming stored options.
- Removed the confusing “1..N” wording from custom environment variables.

## 3.0.0-dev.20261207.1

- Published the tested multi-architecture GHCR image through the Supervisor `image` setting.
- Matched the registry tag to the Home Assistant app version so installs and upgrades pull the prebuilt image.

## 3.0.0-dev.20261207

- Initial experimental Home Assistant app implementation for the Pocket ID v3 development track.
- Preferred upstream image: ghcr.io/pocket-id/pocket-id:v3. The tag was unavailable at the initial registry check, so the pinned source uses ghcr.io/pocket-id/pocket-id:next.
- Initial next image metadata: v2.19.2-next, digest sha256:e7136475b2621be7bc5b69987c5237e3d149ec739e4d6cf359ded8c395aa7ef7, source commit 26d408c1a91f10b7ceb172a548ad6307951487a4.
- Added the v2 Supervisor backup importer, encrypted backup password support, SQLite and archive validation, rootless PUID/PGID startup, verified upgrade snapshots, and restore with quarantine.
- Built from pinned upstream source for amd64, aarch64, armv7, armhf and i386 on the seb5594 Alpine Home Assistant base image.
- Added current Pocket ID environment options, private staging for supported secret files, extra custom environment variables, and checked frontend footer branding.
