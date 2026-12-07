# Pocket ID Home Assistant App guide

The app is experimental while Pocket ID v3 is still upstream development. Its OCI watcher checks the preferred v3 tag and accepts it only when the image version label has major version 3. It falls back to the next tag otherwise. The selected image's source commit and digest are pinned in build.yaml and recorded in each generated changelog entry.

At the initial implementation, the v3 image tag was not available and next identified itself as v2.19.2-next. The importer is present in the first app build, but migration from a newer legacy server is intentionally blocked until the selected upstream server is compatible. Do not treat the Home Assistant app's 3.x experimental version as proof that the embedded Pocket ID server is already v3.

## Initial setup

Set app_url to the public URL where clients reach Pocket ID, without a trailing slash. Use HTTPS for passkeys and public OIDC clients. Configure the reverse proxy to preserve the host and forwarded-protocol information, then set trust_proxy to the proxy addresses that are actually trusted.

If encryption_key and encryption_key_file are empty, the app generates a random key and stores it in the persistent app data folder. Back up this key with the database. If you already have Pocket ID data, use the same original key; a different key can make encrypted data unusable.

The default app process runs with PUID 1000 and PGID 1000. Both values must be non-root IDs from 1 through 65535. Bootstrap validates them, prepares the persistent data and staged secrets, sets ownership, and starts the server through su-exec. Filesystem ownership changes are refused when the data tree contains a symlink.

## Storage and ports

The Supervisor addon_config mapping mounts the version-appropriate app config folder into the container at /config. Supervisor resolves that host path to its supported app/add-on config location, including /app_configs/<slug> on newer installations and /addon_configs/<slug> on older ones. Pocket ID stores its database, uploads, generated key, migration record and snapshots under /config/pocket-id.

The default database setting points to a directory, not a database filename. Pocket ID creates pocket-id.db and francis.db inside that directory. The cache defaults to /run/pocket-id/cache and is disposable.

Direct HTTP is published on host port 1411. Supervisor ingress uses the internal proxy on port 1412. The app's PORT setting controls the Pocket ID listener behind that proxy. If you change PORT, the ingress proxy follows it; the direct 1411 mapping and the displayed direct web URL still assume the default port. Prefer ingress or update your own network design before changing this advanced setting.

The optional Francis cluster listener uses UDP port 1414. TLS certificate/key file options are copied into a private runtime directory before the app drops privileges. Keep private-key files readable by Supervisor and provide paths that exist inside the container, such as a path under /ssl.

## Migrating from einschmidt's Pocket ID v2 add-on

This migration reads a Supervisor backup, not another app's private config mount.

1. Stop the old add-on.
2. Create and retain a full or partial Home Assistant backup that includes the old Pocket ID add-on data.
3. Install this app. Keep auto_migrate_from_v2 enabled for the first start.
4. If exactly one matching Pocket ID add-on appears in /backup, the app selects it automatically. If there are multiple matches, set migration_backup to the exact backup filename.
5. If the Supervisor backup is encrypted, set migration_backup_password. If the backup does not include the old encryption key, configure the original key in encryption_key or encryption_key_file.
6. Start the app and read its logs. The importer decrypts the inner add-on TAR when needed, rejects ambiguous, corrupt, oversized or unsafe paths, verifies SQLite, and stages the data before an atomic install. It never removes or edits the source backup.

The importer carries across pocket-id.db, francis.db when present, SQLite WAL/SHM sidecars, uploads and the legacy encryption key. It writes the source backup name and add-on version to .migration-source.json.

Before Pocket ID starts, the app compares the source add-on version with the embedded upstream version. If the upstream server is older or the version cannot be compared safely, startup stops and keeps the imported data and source backup. Wait for a compatible upstream image. You may set allow_downgrade only after independently reviewing the database compatibility risk and keeping a verified backup.

If the importer finds no matching backup, it starts a fresh installation. It does not scan /app_configs or /addon_configs, because those paths are Supervisor-managed private mounts and copying them by guessing could import the wrong app's data.

## Snapshots and restore

On the first start with an existing database, and before each app version change, bootstrap creates a SQLite online backup. Each snapshot contains the databases, uploads, encryption key and required migration/version metadata. SQLite is checked before and after the backup. A snapshot failure stops app startup before the version marker is advanced. The latest ten verified snapshots are retained.

To restore a snapshot, set restore_snapshot to the exact directory name below /config/pocket-id/.snapshots and start the app. The selected snapshot is checked again. The current data directory is renamed to a timestamped quarantine folder before the restored directory is swapped into place. The same selection is applied only once; choose a different snapshot name to perform another restore. Keep the quarantine folder until the restored instance is verified.

Home Assistant backups also include the mapped app config volume. Keep an external Supervisor backup before migration or manual restore; internal snapshots are an additional recovery path.

## Environment settings

The app exposes the current upstream environment options through the Home Assistant UI, including:

- Public/internal URLs, app environment, proxy trust, proxy protocol, trusted platform and frame ancestors.
- SQLite directory, database options, uploads, filesystem/database/S3 file storage and S3 credentials.
- TLS content or files, Unix socket settings, network binding, local IPv6 ranges and cluster settings.
- Outbound-host allow lists, FIDO metadata URLs, GeoLite/MaxMind options and Cloudflare location headers.
- Logging, audit retention, analytics, rate limiting, downgrade handling, API keys and version checks.
- Francis runtime/host settings and Home Assistant integration mode.
- PUID and PGID for rootless execution.

Secret values support upstream file aliases where available. Files are staged in a private runtime directory and are not written into generated logs. For S3, TLS, MaxMind and Francis settings, use a file option when the upstream supports it.

Additional variables can be added when upstream introduces an option that is not yet exposed:

    custom_env_vars:
      - name: FUTURE_UPSTREAM_SETTING
        value: "enabled"
      - name: FUTURE_TIMEOUT
        value: "30s"

Names must be valid uppercase environment variable names, unique, and must not replace app-managed settings. Values may be strings, numbers or booleans. Invalid entries stop bootstrap before Pocket ID starts.

## Branding and upstream changes

The official Pocket ID logo and rounded icon are distributed as PNG assets. The frontend build applies a small checked patch to the upstream Svelte root layout. It fails the build if its expected anchors are missing, so an upstream layout change cannot silently remove or duplicate the footer. The footer appears on the public landing page and authenticated dashboard and links to:

- Application developed by seb5594 (Sebastian Schmidt), linked to the GitHub profile.
- Support my work ☕🍺, linked to PayPal.
- Made with ♥ in Germany 🇩🇪.
- Home Assistant App made with ♥ in Germany 🇩🇪, linked to Home-Assistant-Hub.

The daily workflow reads the registry manifest and image config, checks the v3 OCI version label, resolves the exact source SHA, and compares it with the last processed image. It uses Europe/Berlin for date-based versions: the first release of a day has no build suffix, the second ends in .1, and later builds increment from there. If a previous build failed after the source commit was recorded, the workflow retries the same unreleased version instead of creating version drift.
