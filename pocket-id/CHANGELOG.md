# Changelog

## 3-beta_20261207

### Upstream Changes (`pocket-id/pocket-id` -> `main`)
- Initial `v3` (`next`) Home Assistant App release tracking `pocket-id/pocket-id` `main` branch.
- Multi-architecture Alpine build (`amd64`, `aarch64`, `armv7`, `armhf`, `i386`) with Go `1.27.3` & Node `22.14.0` / pnpm `10.6.5`.
- Fail-safe v2 -> v3 migration engine (`einschmidt/app-pocket-id` compatible).
- Automatic pre-upgrade SQLite online snapshots and rootless `PUID`/`PGID` privilege drop.
- Full Pocket ID v3 environment configuration + `1..N` `custom_env_vars`.
