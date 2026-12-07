# Home Assistant App: Pocket ID (v3 / Next)

> **Experimental Stage:** This app tracks the upstream `pocket-id/pocket-id` (`main` / `:next` v3) branch and receives automated daily updates whenever new upstream commits or container builds are published.

## Overview

**Pocket ID** is a simple, fast, OpenID Connect Certified™ and OAuth 2.0 Identity Provider that uses **Passkeys (WebAuthn / FIDO2)** exclusively—eliminating passwords completely.

### Key Features of This Home Assistant App
- **Multi-Architecture Alpine Build:** Runs on `amd64`, `aarch64`, `armv7`, `armhf`, and `i386` using `seb5594`'s Home Assistant Alpine base images.
- **Rootless Execution (`PUID` / `PGID`):** Drops privileges cleanly via `su-exec` and ensures proper ownership of all persistent files.
- **Dedicated Config Storage:** Automatically detects `/app_configs/<slug>` (modern Supervisor) or `/addon_configs/<slug>` (legacy Supervisor).
- **Zero-Touch Migration from v2:** Automatically detects existing installations of `einschmidt/app-pocket-id` (v2), verifies SQLite integrity, takes a pre-migration snapshot, and migrates database, uploads, and encryption keys.
- **Pre-Upgrade Fail-Safe Snapshots:** Before every version upgrade, an online SQLite backup + uploads + encryption key snapshot is saved in `.snapshots/` (keeping the last 10 snapshots).
- **100% Configurable + Custom Env Vars:** Exposes every Pocket ID v3 environment variable in the UI plus an arbitrary list of `custom_env_vars`.

---

## Quick Start

1. Set **`app_url`** to the public HTTPS URL where Pocket ID will be reached (e.g., `https://id.yourdomain.com`).
2. Leave **`encryption_key`** empty on first start to let the app automatically generate and persist a cryptographically strong 32-byte key in `.encryption_key` (or supply your own).
3. Start the app and check the log output.
4. Expose port **`1411`** via your Reverse Proxy (e.g. NPMplus, Caddy Forge, Nginx, Cloudflare Tunnel) with HTTPS enabled. Passkeys require a valid HTTPS domain!
5. Open `https://id.yourdomain.com/setup` to create your initial administrator account and register your first Passkey.

---

## Migrating from `einschmidt`'s Pocket ID (v2)

1. Stop `einschmidt`'s Pocket ID v2 add-on (do **not** uninstall it yet if you want to keep its `/addon_configs` folder in place).
2. Install **Pocket ID (Next / v3)** from `seb5594`'s repository.
3. Ensure **`auto_migrate_from_v2: true`** is enabled (default).
4. Start **Pocket ID (Next / v3)**. On first boot, the bootstrap engine will:
   - Locate your existing `pocket-id.db`, `uploads/`, and `encryption_key`.
   - Run `PRAGMA integrity_check;` on the SQLite database.
   - Create a consistent online backup into your new `/app_configs/<slug>` (or `/addon_configs/<slug>`) directory.
   - Create a safety snapshot under `.snapshots/migrated_from_v2`.
   - Automatically execute Pocket ID v3's database migrations.

---

## Custom Environment Variables (`1..N`)

If upstream Pocket ID introduces a brand-new environment variable before it is added to `config.yaml`, add it under **`custom_env_vars`**:

```yaml
custom_env_vars:
  - name: CUSTOM_FEATURE_FLAG
    value: "true"
  - name: EXTRA_OIDC_TIMEOUT
    value: "30s"
```
