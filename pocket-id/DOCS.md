# Pocket ID Home Assistant App guide

This app is experimental while Pocket ID v3 is still upstream development. Its OCI watcher checks the preferred `ghcr.io/pocket-id/pocket-id:v3` tag and accepts it only when the image version label confirms major version 3. It falls back to `next` otherwise. The selected source commit and image digest are pinned directly in the Dockerfile and recorded in each generated changelog entry. Build arguments and their defaults live in the Dockerfile so there is one build configuration to maintain. The app version alone does not prove which Pocket ID server version is embedded.

## Configuration

The form shows the Log group, Application URL, the TRUST_PROXY switch, the MaxMind GeoLite2 group, OIDC client icon library URL, Migration group, and custom environment variables. Database, storage, TLS, FIDO, cluster, integration, and other upstream settings are hidden from the form and can be set through custom environment variables.

Set Application URL to the public URL where clients reach Pocket ID, without a trailing slash. Use HTTPS for passkeys and public OIDC clients. Configure the reverse proxy to preserve host and forwarded-protocol information. The TRUST_PROXY switch is off by default. When enabled, it trusts forwarded client-IP headers from any source. For a restricted proxy CIDR list, keep the switch on and add `TRUST_PROXY` with the CIDRs under custom environment variables.

MaxMind GeoLite2 settings support a license key or key file, database path, custom download URL, and Cloudflare location headers. The Log group contains level, JSON formatting, database query parameters, and the SQLite warning acknowledgement.

If no `ENCRYPTION_KEY` or `ENCRYPTION_KEY_FILE` custom environment variable is set, the app generates a random key and stores it in the persistent app data folder. Back up this key with the database. Existing Pocket ID data requires the same original key; a different key can make encrypted data unusable.

The app runs rootless with PUID 1000 and PGID 1000 by default. Set either through custom environment variables to use a different non-root ID from 1 through 65535. Bootstrap validates the IDs, prepares the persistent data and staged secrets, sets ownership, and starts the server through su-exec. Filesystem ownership changes are refused when the data tree contains a symlink.

On update from the previous full-form build, the app normalizes saved settings on first start. It moves settings into the new Log, MaxMind, and Migration groups, transfers non-default hidden upstream settings into custom environment variables, and removes retired option keys. If this migration fails, Pocket ID does not start with a partially converted configuration.

## Storage and ports

The Supervisor app configuration mount is available inside the container at `/config`. Depending on Supervisor version, its host path is under `/app_configs/<slug>` or `/addon_configs/<slug>`. Pocket ID stores its database, uploads, generated key, migration record, and snapshots under `/config/pocket-id`.

The default database setting points to a directory, not a database filename. Pocket ID creates `pocket-id.db` and `francis.db` inside it. Cache files default to `/run/pocket-id/cache` and are disposable.

Home Assistant ingress and optional direct HTTP access use the proxy on container port 5594. The app deliberately leaves `ingress_entry` unset so the Supervisor uses its canonical root URL; setting it to `/` duplicates the trailing slash already present in the generated ingress URL. No host port is published by default. If direct host access is needed, map container port `5594/tcp` to a free host port in the app network settings. The proxy forwards to Pocket ID's private listener on container port 1411. The optional Francis cluster listener uses `1414/udp`; it is also unpublished by default and can independently use host port 5594/UDP if needed.

For imported v2 SQLite databases, the startup schema-repair step also checks the v3.12 migrations for `clients.token_signing_alg` and `apis.access_token_signing_alg`. It only adds a missing field when the v2 migration marker already records that migration as applied, and creates a verified snapshot before making the change.

Pocket ID's frontend does not natively support a dynamic subpath. The build therefore sets a checked SvelteKit ingress-base placeholder, and the proxy replaces it with Home Assistant's `X-Forwarded-Prefix` (falling back to `X-Ingress-Path` for older Supervisor versions). The app declares Home Assistant 2026.12.0 as its minimum version because earlier releases pass client-supplied `X-Forwarded-Prefix` values through unchanged. The proxy also rebases root-relative API calls, navigation, redirects, cookies, static HTML, CSS, and the web manifest. For ingress responses only, the proxy adds `'self'` to Pocket ID's frame-ancestors policy so Home Assistant can display the app in its same-origin panel; direct responses retain Pocket ID's original framing policy. Direct access through the optional 5594/TCP mapping uses the same proxy with an empty base path.

The optional Francis cluster listener uses UDP port 1414. TLS certificate and key files are copied into a private runtime directory before the app drops privileges. Use container paths that exist, such as a path under `/ssl`.

## Migrating from einschmidt's Pocket ID v2 add-on

The migration reads a Supervisor backup, not another app's private config mount.

1. Stop the old add-on and create a Home Assistant backup that includes its add-on data and saved settings.
2. Keep the old add-on and backup until the new app has been checked.
3. Before the first start, leave **Migration → Migrate legacy Pocket ID add-on backup** enabled. It searches the read-only `/backup` mount for the old Pocket ID backup. Turn the switch off to skip import and start fresh.
4. If exactly one matching add-on backup is found, the app selects it automatically. If several are found, enter the exact file name in **Migration → Legacy backup file name**.
5. Enter the exact Pocket ID server version from the old add-on logs in **Migration → Source Pocket ID server version** (for example `v2.19.3`). The Supervisor backup records the add-on package version, not the embedded Pocket ID server version, so the app will not guess it.
6. For an encrypted backup, enter its password in **Migration → Legacy backup password**. If the backup does not include the old encryption key, add the original key as `ENCRYPTION_KEY` or `ENCRYPTION_KEY_FILE` under custom environment variables.
7. Start the app and read its logs. The importer decrypts the inner add-on TAR when needed, rejects ambiguous, corrupt, oversized, or unsafe paths, verifies SQLite, and stages the data before an atomic install. It never removes or edits the source backup.

The importer carries across `pocket-id.db`, `francis.db` when present, SQLite WAL/SHM sidecars, uploads, and the legacy encryption key. It reads old settings from Supervisor's saved app metadata/options file and maps `APP_URL`, `TRUST_PROXY`/`TRUST_PROXY_LIST`, `MAXMIND_LICENSE_KEY`, and `log_level`. A saved `!secret` reference remains a reference. Existing non-default settings on the new app keep priority. Settings are persisted through the app's self-only Supervisor options API; if this fails after the data import, startup stops and retries only the settings step on the next start.

For the configuration shown in the migration example, `APP_URL` becomes Application URL, `TRUST_PROXY: true` with an empty `TRUST_PROXY_LIST` enables the switch, `log_level: info` remains at its default, and `MAXMIND_LICENSE_KEY: !secret maxmind_key` stays a secret reference in MaxMind GeoLite2. The secret must also exist in Home Assistant's `secrets.yaml`.

Before import, the app checks the source version and the capabilities of the exact pinned upstream source. When that source contains Pocket ID's official v2-to-v3 database upgrader, a v2 database is staged unchanged and that verified upstream tool performs the schema conversion on first startup. This path is enabled only on `amd64` and `aarch64`, the architectures with pinned upstream upgrade-tool checksums. On other architectures, or when the source does not contain that upgrader, startup stops before extraction and leaves the backup untouched. Missing or invalid source versions also stop import. The app logs migration stages and reports periodic progress for large imports; passwords and option values are never logged. It does not offer a database downgrade override. If no matching backup exists, the app starts a fresh installation. It does not scan `/app_configs` or `/addon_configs` for another app's private data. The migration switch applies before the first start; existing app data is never overwritten by a backup import.

After the upstream upgrade, startup checks the migrated SQLite schema against its recorded migration version. If Pocket ID's official API signing-column migration is marked applied but the column is missing, the app creates a verified snapshot and applies only that additive column repair. Unknown layouts stop startup without changing the database.

## Snapshots and restore

On the first start with an existing database, and before each app version change, bootstrap creates a SQLite online backup. Each snapshot contains the databases, uploads, encryption key, and required migration/version metadata. SQLite is checked before and after the backup. A snapshot failure stops app startup before the version marker is advanced. The latest ten verified snapshots are retained.

To restore a snapshot, enter its exact folder name under `/config/pocket-id/.snapshots` in **Migration → Restore snapshot** and start the app. The selected snapshot is checked again. The current data directory is renamed to a timestamped quarantine folder before the restored directory is swapped into place. A selection is applied only once; choose another snapshot name to perform another restore. Keep the quarantine folder until the restored instance is verified.

Home Assistant backups also include the mapped app config volume. Keep an external Supervisor backup before migration or manual restore; internal snapshots are an additional recovery path.

## Custom environment variables

Add one environment variable per entry. Examples:

```yaml
custom_env_vars:
  - name: TRUSTED_PLATFORM
    value: CF-Connecting-IP
  - name: PUID
    value: "1001"
  - name: FUTURE_TIMEOUT
    value: 30s
```

Use the [Pocket ID environment variable reference](https://pocket-id.org/docs/configuration/environment-variables) to find supported names. Names must be valid uppercase environment variable names and unique. Custom values cannot replace settings managed by the app, except `TRUST_PROXY`: turn its switch on before supplying a CIDR list. `PROXY_PROTOCOL` and `TRUSTED_PLATFORM` remain unset by default, so Pocket ID uses its own defaults. Values may be strings, numbers, or booleans. Invalid entries stop bootstrap before Pocket ID starts. Secret values can use Home Assistant `!secret` references or upstream file aliases where available; file contents are staged in a private runtime directory.

## Branding and upstream changes

The official Pocket ID logo and rounded icon are distributed as PNG assets. The frontend build applies a checked patch to the upstream Svelte root layout and fails when expected anchors are missing, preventing an upstream layout change from silently removing or duplicating the footer. The footer appears on the public landing page and authenticated dashboard and links to:

- Application developed by seb5594 (Sebastian Schmidt), linked to the GitHub profile.
- Support my work ☕🍺, linked to PayPal.
- Made with ♥ in Germany 🇩🇪.
- Home Assistant App made with ♥ in Germany 🇩🇪, linked to Home-Assistant-Hub.

The daily workflow reads the registry manifest and image config, checks the v3 OCI version label, resolves the exact source SHA, and compares it with the last processed image. It uses Europe/Berlin for date-based versions: the first release of a day has no build suffix, the second ends in `.1`, and later builds increment from there. If a build fails after recording the source commit, the workflow retries the same unreleased version instead of creating version drift.
