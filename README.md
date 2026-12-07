# Pocket ID for Home Assistant

[![Stage: Experimental](https://img.shields.io/badge/Stage-Experimental-orange?style=for-the-badge)](https://github.com/seb5594/Home-Assistant-Pocket-ID-App)
[![Architectures](https://img.shields.io/badge/Arch-amd64%20%7C%20aarch64%20%7C%20armv7%20%7C%20armhf%20%7C%20i386-blue?style=for-the-badge)](https://github.com/seb5594/Home-Assistant-Pocket-ID-App)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green?style=for-the-badge)](LICENSE)

This experimental Home Assistant app builds Pocket ID from its pinned upstream source on Sebastian's Alpine Home Assistant base image. It supports amd64, aarch64, armv7, armhf and i386, runs Pocket ID as a non-root user, and keeps app data in the Supervisor-managed config mount.

The watcher prefers ghcr.io/pocket-id/pocket-id:v3 only when its OCI version label confirms major version 3. If the tag is missing or points to another major, it uses ghcr.io/pocket-id/pocket-id:next and records the image digest and exact upstream commit. The first implementation includes the v2 Supervisor backup importer. A compatibility check prevents an older server build from starting against a newer legacy database.

## Install

1. In Home Assistant, open Settings → Apps → App Store → menu → Repositories. On older releases, open Settings → Add-ons → Add-on Store.
2. Add this repository:

       https://github.com/seb5594/Home-Assistant-Pocket-ID-App

3. Install Pocket ID, set the public https URL in app_url, then start the app.
4. Open the public URL and complete Pocket ID's initial setup. Passkeys require a secure origin.

See the [English app guide](pocket-id/DOCS.md) or [German app guide](pocket-id/DOCS.de.md) for reverse proxy, migration, snapshots and configuration details.

## Migrating from einschmidt's v2 add-on

1. Stop the old add-on and create a Home Assistant Supervisor backup that includes its add-on data.
2. Keep the old add-on and backup until the new app has been checked.
3. Install this app. On its first start, it searches the read-only /backup mount. Set migration_backup if more than one matching Pocket ID backup exists; set migration_backup_password for an encrypted backup.
4. The importer validates the SQLite databases and key, then copies the data without changing the source backup.
5. If the selected upstream server is older than the server version recorded in the backup, startup stops safely. Wait for a compatible upstream image, or review the database downgrade risk before enabling allow_downgrade.

The app does not search private Supervisor folders or copy data directly from another app's config directory. A Supervisor backup is required for this migration path.

## Updates and recovery

The daily workflow tracks the selected upstream image digest and source revision, adds upstream commit messages to the changelog, and creates a date-based experimental release. Before an app version change, startup writes and verifies a SQLite online snapshot and copies uploads and the encryption key. The latest ten snapshots are retained in the app config folder.

To restore a snapshot, set restore_snapshot to its exact folder name under /config/pocket-id/.snapshots and start the app. The current data folder is moved aside before the verified snapshot is activated.

## Validation

    python -m pip install -r .github/dev/requirements-dev.txt
    python -m pytest -q .github/tests

The shared hass-workflows engine also validates the Home Assistant app manifest, translations, shell scripts, Dockerfile and each declared architecture before publishing.

## Links

- [seb5594 on GitHub](https://github.com/seb5594)
- [Support my work](https://paypal.me/seb5594)
- [Home Assistant Hub](https://github.com/seb5594/Home-Assistant-Hub)

Made with ♥ in Germany 🇩🇪
