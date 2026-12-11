# Changelog

## 3.0.0-dev.20261211 (2026-12-11 18:09 UTC)

- Upstream image: ghcr.io/pocket-id/pocket-id:v3 (3.0.0)
- Image digest: sha256:1245337d448f53626d7dad60babd8971360ffc1feef7950a49664b6ba69d7002
- Source: [f7e174fd5287](https://github.com/pocket-id/pocket-id/commit/f7e174fd528762cca9b3c0d0ff0014a170467d1d)

### Upstream commits
- [97753bf](https://github.com/pocket-id/pocket-id/commit/97753bf1421e7aee7f71d87a1b4f96c8e4cc8116) chore: stop tracking the sign-in again preview page (@stonith404)
- [9ad7d00](https://github.com/pocket-id/pocket-id/commit/9ad7d000a18c1d3ff7b82b3c8bac74b18e5f7c53) fix: run the upgrade tool from the cache folder so it works when /tmp is noexec (@stonith404)
- [d1b61ac](https://github.com/pocket-id/pocket-id/commit/d1b61acdef95d64e48d3daa89950534d9a0d425c) refactor: list groups before admin privileges when adding a user (@stonith404)
- [827afbc](https://github.com/pocket-id/pocket-id/commit/827afbcb4f2dea43782fc07f35909f81607f730f) feat: add MCP tools for custom scopes (@stonith404)
- [152ab88](https://github.com/pocket-id/pocket-id/commit/152ab883365de798f3cd1f2276dcda2d3aee01cb) feat: describe every signup option (@stonith404)
- [c56f539](https://github.com/pocket-id/pocket-id/commit/c56f53979fc5abe20e4c0061f1ebbfbc35cb8f96) refactor: drop the default groups helper text (@stonith404)
- [026d356](https://github.com/pocket-id/pocket-id/commit/026d356edd79d21ff7adbeab87ce0f7316f3c3e3) feat: return the member count of a client's and a user's groups (@stonith404)
- [7345bbe](https://github.com/pocket-id/pocket-id/commit/7345bbe50000bd017f5c8509bd1a61b0a3c7fef5) feat: list a client's allowed groups like a user's groups (@stonith404)
- [c803e18](https://github.com/pocket-id/pocket-id/commit/c803e188e0bc33d84d6f1330bb7ecbd7b9e2d3f9) docs: open forms in sheets and pickers in dialogs (@stonith404)
- [55f53df](https://github.com/pocket-id/pocket-id/commit/55f53df57a72d2b91ae55c6da4ca1a3b53f5799c) feat: restyle toasts as surface cards (@stonith404)
- [4f44b47](https://github.com/pocket-id/pocket-id/commit/4f44b47ed403204953f55a7bc59641e527df3d5a) feat: add an appearance option to turn off animations (@stonith404)
- [045f266](https://github.com/pocket-id/pocket-id/commit/045f266249931fa5bc31054b997d748c6b12eb1d) fix: merge custom claims with the same key from several groups (@stonith404)
- [fcebcb4](https://github.com/pocket-id/pocket-id/commit/fcebcb4659b985042236b2e95431800759980d9b) fix: load a user's details again after the group member counts change (@stonith404)
- [af6d15c](https://github.com/pocket-id/pocket-id/commit/af6d15c3e732330d21c0f43f7e4959202943b397) test: wait for audit log entries to settle on the shared Postgres server (@stonith404)
- [f9db38d](https://github.com/pocket-id/pocket-id/commit/f9db38dcff84777d5928e9a205a4c2a2a1532672) test: find the group removal toast by its text in the SCIM spec (@stonith404)
- [f092e6f](https://github.com/pocket-id/pocket-id/commit/f092e6f4d648736a368f4c7855540a308f272b17) fix: send the login code redirect to same-origin pages outside the app (@stonith404)
- [9bc635e](https://github.com/pocket-id/pocket-id/commit/9bc635e64ae4e64fa9a4b1084b22ac4045577d27) chore(translations): update translations via Crowdin (@pocket-id-bot[bot])
- [f7e174f](https://github.com/pocket-id/pocket-id/commit/f7e174fd528762cca9b3c0d0ff0014a170467d1d) release: 3.0.0 (@pocket-id-bot[bot])

Migration and upgrade safeguards are maintained by this Home Assistant app.

## 3.0.0-dev.20261210.8 (2026-12-10)

- Temporarily disable Home Assistant Ingress while the Pocket ID web UI is being repaired.
- Add a direct WebUI link on port 5594; the host port remains unassigned by default and can be set in the app network settings.

## 3.0.0-dev.20261210.7 (2026-12-10)

- Fix Home Assistant Ingress login responses: replace SvelteKit's build-time base placeholder in server `Location` headers with the active Supervisor ingress path.
- Preserve and rebase encoded return paths in redirect query strings while leaving unrelated query state untouched.
- Add regression coverage for ingress redirects with and without the placeholder.

## 3.0.0-dev.20261210.6 (2026-12-10)

- Fix Pocket ID's Home Assistant Ingress login navigation: resolve the initial `/login` redirect and authentication redirects through SvelteKit's configured base path so they stay inside the Ingress iframe instead of opening the Home Assistant dashboard.
- Fail the image build if the pinned upstream route code changes, and cover the patch's idempotence and expected routes with regression tests.

## 3.0.0-dev.20261210.5 (2026-12-10)

- Repair both Pocket ID v3.12 signing schema fields (`clients.token_signing_alg` and `apis.access_token_signing_alg`) when the imported-v2 database already marks their migrations applied.
- Run only the missing, source-verified ALTER statements after a recovery snapshot, in one transaction, then verify both row counts and SQLite integrity.

## 3.0.0-dev.20261210.4 (2026-12-10)

- Remove the redundant root `ingress_entry`; Supervisor already supplies the trailing slash for the app ingress URL, and appending another `/` generated a double-slash route.
- Declare Home Assistant 2026.12.0 as the minimum version because this build trusts the Supervisor-provided `X-Forwarded-Prefix` header introduced in that release.

## 3.0.0-dev.20261210.3 (2026-12-10)

- Repair the missing `apis.access_token_signing_alg` column in migrated v2 SQLite databases when the upstream migration marker already says it was applied.
- Create and verify a recovery snapshot before the repair; keep the change transactional and verify API row counts, foreign keys, and SQLite integrity.

## 3.0.0-dev.20261210.2 (2026-12-10)

- Remove the obsolete `build.yaml`; the Dockerfile now holds the build argument defaults and the upstream watcher updates its pinned source and image metadata there.
- Keep Home Assistant app metadata as the source for supported architectures while using the pinned base image default in the Dockerfile.

## 3.0.0-dev.20261210.1 (2026-12-10 14:42 UTC)

### App changes
- Fix the upstream watcher checkout for the private `hass-workflows` repository by passing `ORCHESTRATION_PAT`.
- Accept valid Home Assistant ingress prefix headers independent of the ingress peer address, and log prefix detection without exposing its token.
- Pin the Home Assistant base image and remove Go/Vite digest pins.

### Pocket ID upstream

- Upstream image: ghcr.io/pocket-id/pocket-id:next (v2.19.2-next)
- Image digest: sha256:1a3d0712ffe3c5a13e5b3b94720b57794323a9c30c4dd1966980b30cfc7a2d29
- Source: [892894932916](https://github.com/pocket-id/pocket-id/commit/892894932916aa1472f23ea4d9aae73df324fc48)

### Upstream commits
- [2fa7a8b](https://github.com/pocket-id/pocket-id/commit/2fa7a8b5a003cd457edbbe3a8051f0e59aa7a4e3) refactor: derive a separate HS256 key for each kind of internal token (#1958) (@ItalyPaleAle)
- [f1f4b79](https://github.com/pocket-id/pocket-id/commit/f1f4b7935aa0e5b3e3336be9e69903de477129cd) feat(pq): upgrade fosite to v1.9.0 (#1962) (@ItalyPaleAle)
- [df2b9ec](https://github.com/pocket-id/pocket-id/commit/df2b9eca42bace0fec08f6576ad416df13878e82) fix: show an error instead of signing out when Pocket ID is opened over insecure HTTP (@stonith404)
- [4cd64a7](https://github.com/pocket-id/pocket-id/commit/4cd64a754d1c00f6d8db47a7df3b46a27e68b423) feat: point browsers without passkey support to other ways to sign in (@stonith404)
- [b4c21b3](https://github.com/pocket-id/pocket-id/commit/b4c21b3223f17ca612ceec49d5564c65e397663f) feat!: make login codes by email opt-in or exclude admins (@stonith404)
- [ea6a62d](https://github.com/pocket-id/pocket-id/commit/ea6a62d352a3b27b0a99a45d80c12ef2d2a4937a) feat: show setting notes as a footnote with a hint or warning icon (@stonith404)
- [87bdb86](https://github.com/pocket-id/pocket-id/commit/87bdb860c63efab7d7d4728ac8174036f865d4f2) feat: show the feature selection on onboarding as setting cards beside the heading (@stonith404)
- [589e259](https://github.com/pocket-id/pocket-id/commit/589e2595e32dec8da26c4495edc1d5ccce277385) feat: let clients and APIs choose the algorithm that signs their tokens (#1960) (@stonith404)
- [6edf0d1](https://github.com/pocket-id/pocket-id/commit/6edf0d1ce9a6b29fd0c926fbf01d5c6e9ad5f984) chore: upgrade the Pocket ID upgrade tool to v3.12.0 (@stonith404)
- [8928949](https://github.com/pocket-id/pocket-id/commit/892894932916aa1472f23ea4d9aae73df324fc48) fix: make the login code tests pass in CI (@stonith404)

Migration and upgrade safeguards are maintained by this Home Assistant app.

## 3.0.0-dev.20261210 (2026-12-10 13:02 UTC)

- Fix Home Assistant 2026.12 ingress routing by recognizing the new `X-Forwarded-Prefix` header while retaining `X-Ingress-Path` compatibility.
- Trust ingress prefixes only on connections from the Supervisor, reject missing or conflicting prefixes clearly, and strip ingress headers before forwarding to Pocket ID.
- Vary rewritten responses on both ingress headers so paths cannot leak between ingress sessions.

## 3.0.0-dev.20261208.4 (2026-12-08 16:15 UTC)

- Repair the exact SQLite schema handover produced by the Pocket ID v3.10 upgrader, which marked old OIDC table names as the v3 baseline and skipped the v3.11 rename migration.
- Create and verify a recovery snapshot before applying the upstream v3.11 table and column rename in one transaction.
- Validate renamed tables, indexes, foreign keys, SQLite integrity, and row counts; unknown layouts are left untouched with a clear startup error.

## 3.0.0-dev.20261208.3 (2026-12-08 13:12 UTC)

- Upstream image: ghcr.io/pocket-id/pocket-id:next (v2.19.2-next)
- Image digest: sha256:c28efba07d9ec37b2d4f866519d71fdd4989088ed4243341796090967778d4bf
- Source: [7c74cb2cac33](https://github.com/pocket-id/pocket-id/commit/7c74cb2cac335016fbfc7e528bb22f6bccc1ff71)

### Upstream commits
- [2d65080](https://github.com/pocket-id/pocket-id/commit/2d65080773ab24ab2e7a6c14a4cea72ee1d023b0) feat!: rename OIDC clients to clients in the database, API and MCP tools (@stonith404)
- [6dbe6e0](https://github.com/pocket-id/pocket-id/commit/6dbe6e0e3236fb31db26fa90b22453c48d98b2b9) feat: call OIDC clients just clients in the UI (@stonith404)
- [f24b296](https://github.com/pocket-id/pocket-id/commit/f24b2961627d3e5a43d9877c2f1e17394656ae17) chore: upgrade the Pocket ID upgrade tool to v3.11.0 (@stonith404)
- [7c74cb2](https://github.com/pocket-id/pocket-id/commit/7c74cb2cac335016fbfc7e528bb22f6bccc1ff71) ci: publish a next Helm chart with every next image (@stonith404)

Migration and upgrade safeguards are maintained by this Home Assistant app.

## 3.0.0-dev.20261208.2 (2026-12-08 12:44 UTC)

- Fix Home Assistant Ingress for Pocket ID's root-only frontend by building SvelteKit with a checked runtime ingress-base placeholder and rebasing it from `X-Ingress-Path`.
- Rebase root-relative API calls, navigation, static HTML/CSS/manifest URLs, redirects, and cookies through the ingress proxy.
- Permit Home Assistant's same-origin iframe in ingress responses while keeping Pocket ID's original frame policy on direct requests.
- Run the ingress and optional direct web proxy on container port 5594; host port mappings for 5594/TCP and 1414/UDP are unset by default.

## 3.0.0-dev.20261208.1 (2026-12-07 23:34 UTC)

- Fix rootless startup after in-place updates: give the runtime user access to `/run/pocket-id`, staged secret files, and the cache directory.
- Check secret readability and cache writability as the configured PUID/PGID before starting Pocket ID, with a direct error instead of a restart loop.
- Use the current Home Assistant app version API, retaining the legacy API only as a compatibility fallback.

## 3.0.0-dev.20261208 (2026-12-07 23:01 UTC)

- Upstream image: ghcr.io/pocket-id/pocket-id:next (v2.19.2-next)
- Image digest: sha256:0e124bcc761f89e2956ca5755e15e93782d5ce9a8ddca7f278de4bb00c8da123
- Source: [35881c539b29](https://github.com/pocket-id/pocket-id/commit/35881c539b29259206c4bf82213c840cb8b5a79b)

### Upstream commits
- [a3054b5](https://github.com/pocket-id/pocket-id/commit/a3054b557146a91f7479b06d5d20719132812a53) chore(translations): update translations via Crowdin (@pocket-id-bot[bot])
- [32a848c](https://github.com/pocket-id/pocket-id/commit/32a848c867031061203aa760a52c26ac009b0c89) fix: hide the granted scopes after signing in with the panel layout (@stonith404)
- [eceb765](https://github.com/pocket-id/pocket-id/commit/eceb76503aa540de09259cfd596e6ce8293972a6) chore: switch whatwg-url to its new module path (@stonith404)
- [3492cd0](https://github.com/pocket-id/pocket-id/commit/3492cd0598ef83edb45ab23cd6f6fc078d897f12) fix: clarify login code, audit log and device sign-in texts and remove unused strings (@stonith404)
- [7ac5a89](https://github.com/pocket-id/pocket-id/commit/7ac5a89ffc7067e1894051150194211cfb000344) chore: update dependencies (@stonith404)
- [c75466f](https://github.com/pocket-id/pocket-id/commit/c75466f14f0d80146f77a908d77603ba32146386) chore: remove the vite peer dependency override (@stonith404)
- [984bead](https://github.com/pocket-id/pocket-id/commit/984bead61f8b596a88bbd07d2d1293e7b4c61858) refactor: reduce the frontend bundle size (@stonith404)
- [7679ec1](https://github.com/pocket-id/pocket-id/commit/7679ec184d3e82c04bc2923ed96e4a2be20b3118) fix: keep the account page working while the email is not verified yet (@stonith404)
- [ffc4fda](https://github.com/pocket-id/pocket-id/commit/ffc4fda4882d5dc4c473ff0de2211819b62238fb) chore: update major dependencies (@stonith404)
- [b76401c](https://github.com/pocket-id/pocket-id/commit/b76401c08235e2b1dcdcafc0c21111083ffc1763) fix: hide the developers tab until the email is verified (@stonith404)
- [5b21782](https://github.com/pocket-id/pocket-id/commit/5b21782146e013e79cdb4bab4a13f91cc67177cd) test: cover verifying the email from the account page (@stonith404)
- [af3aa12](https://github.com/pocket-id/pocket-id/commit/af3aa128ad2c28d7e3d6c37eb526ef71ca57c322) feat!: return API errors as RFC 9457 problem details (@stonith404)
- [c42998a](https://github.com/pocket-id/pocket-id/commit/c42998a632ef6f5ecd24d9be2562f7a39b328cde) feat: forward the audit log to a SIEM (@stonith404)
- [28e20f0](https://github.com/pocket-id/pocket-id/commit/28e20f09d0810781db1438c30a31cc22f75f5ecb) chore: upgrade the Pocket ID upgrade tool to v3.10.0 (@stonith404)
- [757f9df](https://github.com/pocket-id/pocket-id/commit/757f9df9515d81e1596017d8f2426f7208b2ae99) test: ignore the audit log stream cursor when comparing exports (@stonith404)
- [6b46c18](https://github.com/pocket-id/pocket-id/commit/6b46c18b80878c896e3b8c536e2a8e6410010bab) test: mock API errors as problem details (@stonith404)
- [5534279](https://github.com/pocket-id/pocket-id/commit/5534279bc75b020d55428c9c091954d17dd8aab0) ci: wait for Postgres to accept TCP connections (@stonith404)
- [c9dfcca](https://github.com/pocket-id/pocket-id/commit/c9dfcca25de5136ec7ef802fa89ab5cfc9f517fb) feat!: disallow insecure callback URLs by default (@stonith404)
- [6f1f01a](https://github.com/pocket-id/pocket-id/commit/6f1f01a701f756f80fcd7499dba63ee024ec5600) feat: send Strict-Transport-Security when APP_URL uses HTTPS (@stonith404)
- [51f7787](https://github.com/pocket-id/pocket-id/commit/51f7787552db25853812d0703f5730f3e2c9083d) feat: add MCP tools to list and delete signup links (@stonith404)
- [4d45b18](https://github.com/pocket-id/pocket-id/commit/4d45b1891c4022ede107ae49627415ac7ab64b53) feat: add MCP tools for the application configuration (@stonith404)
- [7a40025](https://github.com/pocket-id/pocket-id/commit/7a400255f7f8bb329d8a45ab50a4ae0ad9276175) feat: add MCP tools for OIDC claim mapping policies (@stonith404)
- [6e86e35](https://github.com/pocket-id/pocket-id/commit/6e86e3577110908beae6765950d11c0fdfed6b42) feat: add MCP tools for user sessions (@stonith404)
- [851faa4](https://github.com/pocket-id/pocket-id/commit/851faa48362a28a95682aa094cf3ab69b70ae9de) feat: add filters, locale and preferences to the MCP user tools (@stonith404)
- [270fb17](https://github.com/pocket-id/pocket-id/commit/270fb17be64eb4390cf0735ac2ade3c9f1a6df76) feat: add MCP tools for APIs, their permissions and client access (@stonith404)
- [fa4a24f](https://github.com/pocket-id/pocket-id/commit/fa4a24f9b91510e973e2c3696719701d441bb2aa) feat: add MCP tools for the allowed groups of OIDC clients and close gaps of the client tools (@stonith404)
- [0f57255](https://github.com/pocket-id/pocket-id/commit/0f57255743e51fe8a9f5a523899561c06697f0b2) feat: add MCP tools for custom claims of users and groups (@stonith404)
- [d37bdb3](https://github.com/pocket-id/pocket-id/commit/d37bdb3773b8a076fc7092c78a2f108aa6abf620) fix: reject unknown members and sort groups stably in the MCP group tools (@stonith404)
- [6bb9fcc](https://github.com/pocket-id/pocket-id/commit/6bb9fcc76961f2a0c6f9dd10f90a7888ab7ddc43) feat: filter the MCP audit log search by several events and list oldest first (@stonith404)
- [d815c57](https://github.com/pocket-id/pocket-id/commit/d815c57581ab4db5b5124762f697e50ca21caafb) feat: name the new tool areas in the MCP server instructions (@stonith404)
- [35881c5](https://github.com/pocket-id/pocket-id/commit/35881c539b29259206c4bf82213c840cb8b5a79b) docs: point the docs links at the pages of the rewritten docs (@stonith404)

### Home Assistant app fixes
- Allow v2.19.3 backup import when the pinned upstream source contains Pocket ID's official v2-to-v3 database upgrader; the stale upstream `.version` label is no longer treated as the target database version.
- Enable this migration path only on amd64 and aarch64, where upstream publishes checksum-pinned migration binaries. Unsupported legacy architectures stop before import and preserve the backup.

Migration and upgrade safeguards are maintained by this Home Assistant app.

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
