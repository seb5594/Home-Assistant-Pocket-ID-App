# Home Assistant App: Pocket ID (v3 / Next)

[![Stage: Experimental](https://img.shields.io/badge/Stage-Experimental-orange?style=for-the-badge)](https://github.com/seb5594/Home-Assistant-Pocket-ID-Addon)
[![Architectures](https://img.shields.io/badge/Arch-amd64%20%7C%20aarch64%20%7C%20armv7%20%7C%20armhf%20%7C%20i386-blue?style=for-the-badge)](https://github.com/seb5594/Home-Assistant-Pocket-ID-Addon)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green?style=for-the-badge)](LICENSE)

> ⚠️ **Experimental Track (v3 / `next`):** This Home Assistant App tracks the upstream `pocket-id/pocket-id` (`main` / `:next`) development branch and automatically publishes updated multi-architecture builds whenever new upstream commits or container images are released.

---

## ✨ Highlights

- **Passkey-First OIDC & OAuth 2.0 Provider:** Passwordless authentication powered by WebAuthn/FIDO2.
- **True Multi-Architecture Alpine Linux Build:** Built on top of `seb5594`'s Home Assistant Alpine base images for `amd64`, `aarch64`, `armv7`, `armhf`, and `i386` using the latest Go & Node/pnpm toolchains.
- **Rootless Execution (`PUID` & `PGID`):** Clean privilege drop via `su-exec` with automated ownership management.
- **Dedicated Supervisor Config Storage:** Automatically resolves `/app_configs/<slug>` or `/addon_configs/<slug>`.
- **Fail-Safe Migration from `einschmidt`'s v2 Add-on:** Non-destructive migration of SQLite database (with `PRAGMA integrity_check` and `.backup`), uploads, and encryption keys.
- **Pre-Upgrade Fail-Safe Snapshots:** Automatic SQLite online backups before every version bump (retaining the latest 10 snapshots).
- **100% Configurable + `1..N` Custom Environment Variables:** Every Pocket ID v3 setting in the UI plus custom key/value environment variables.

---

## 📲 Installation in Home Assistant

1. Open **Settings → Apps → App Store → ⋮ → Repositories** in Home Assistant (older versions: *Settings → Add-ons → Add-on Store*).
2. Add the repository URL:
   ```text
   https://github.com/seb5594/Home-Assistant-Pocket-ID-App
   ```
   *(Or install directly via the central catalog [`seb5594/Home-Assistant-Apps`](https://github.com/seb5594/Home-Assistant-Apps)).*
3. Install **Pocket ID (Next / v3)**, configure `app_url`, and click **Start**.

---

## 🧪 Running the Test Suite

```bash
pip install pytest pyyaml requests
pytest -v .github/tests/
```

---

## ☕ Support & Author

- **Developed by:** [seb5594 (Sebastian Schmidt)](https://github.com/seb5594)
- **Support my work:** [PayPal.me/seb5594](https://paypal.me/seb5594)
- **More Apps:** [Home-Assistant-Hub](https://github.com/seb5594/Home-Assistant-Hub)

Made with ♥ in Germany 🇩🇪
