# Changelog

## 3.4.0-20261224 (2026-12-24 11:34 UTC)

- Upstream image: ghcr.io/pocket-id/pocket-id:v3 (3.4.0)
- Image digest: sha256:a8ea109244b62dec1384f70715ba6a9b1a3a155f86c6bcf8792a08915f85611d
- Source: [84a3e8319974](https://github.com/pocket-id/pocket-id/commit/84a3e831997493e93532a2af0455f6794c404ffd)

### Upstream commits
- [99dd9a2](https://github.com/pocket-id/pocket-id/commit/99dd9a2c76289690462c38959a5a172ff70bcb6f) chore: bump go to v1.27.5 (@stonith404)
- [084c846](https://github.com/pocket-id/pocket-id/commit/084c846787256cf679cc0614dd2517d14e539d73) chore: update francis to v0.4.2 (#2037) (@ItalyPaleAle)
- [e35936d](https://github.com/pocket-id/pocket-id/commit/e35936d760b88f8e0d4e3b7582df876c294eb930) feat: add optional coordinator to the Helm chart to run more than 4 replicas (#2035) (@stonith404)
- [1622513](https://github.com/pocket-id/pocket-id/commit/162251382a5083540387e690eaddc76d9209d494) fix: replicas starting together on an empty Postgres database can fail to create the built-in API (@stonith404)
- [6fd3016](https://github.com/pocket-id/pocket-id/commit/6fd30167e615365a6765e93ed2bac37778667148) ci: retry pushing the Helm chart (@stonith404)
- [6854c65](https://github.com/pocket-id/pocket-id/commit/6854c656a0e58fe6da0afa0623ced861a3e934ef) fix: wait for Postgres at startup instead of exiting while it's unreachable (@stonith404)
- [6a65c92](https://github.com/pocket-id/pocket-id/commit/6a65c92c0056a022d181963f749f033b7275c98e) refactor: disallow NULL in columns the app always sets (@stonith404)
- [26575d3](https://github.com/pocket-id/pocket-id/commit/26575d36b548aa3e4fc32199da74a17790d59979) fix: external network filter in the audit log shows no entries (@stonith404)
- [ee28dc7](https://github.com/pocket-id/pocket-id/commit/ee28dc7e01d5ad2fc89d7ffd860629c657b7785c) fix: merge patches with many members can block the database (@stonith404)
- [2cd43f6](https://github.com/pocket-id/pocket-id/commit/2cd43f6c9403f75de7e2e6d2a99999406fe6c5ee) fix: group custom claims with many values can block the database (@stonith404)
- [5583745](https://github.com/pocket-id/pocket-id/commit/558374508d012335e6fbbdc570245f1e746046c2) fix: callback URLs without a path match every path of the host (@stonith404)
- [ae8889d](https://github.com/pocket-id/pocket-id/commit/ae8889d39d5f6b5f0df42df3e1c07db35605b551) fix: limit the length of API key descriptions and the number of keys per user (@stonith404)
- [0933291](https://github.com/pocket-id/pocket-id/commit/0933291df73133b243d921fc7ec1b06abe585e28) fix: limit the length of validated lists in request bodies (@stonith404)
- [d8c237d](https://github.com/pocket-id/pocket-id/commit/d8c237d02e37f8ea4b30772deec3b2b78010983c) fix: a panic in an MCP tool ends the whole process (@stonith404)
- [fba0c2c](https://github.com/pocket-id/pocket-id/commit/fba0c2c5572b6556eb2f925038056cd1aac231a6) fix: reject JSON-RPC batches on the MCP endpoint (@stonith404)
- [7ae58dc](https://github.com/pocket-id/pocket-id/commit/7ae58dc83ce250d5031b4d15c0eb0bacabefc1b9) fix: appearance settings can inject CSS into every page (@stonith404)
- [0b2cd56](https://github.com/pocket-id/pocket-id/commit/0b2cd563db16628da52516e7c5bb44d3f0278701) fix: metadata document clients can skip the consent for Pocket ID's own API (@stonith404)
- [60f67a4](https://github.com/pocket-id/pocket-id/commit/60f67a4b767ffcea766a3cf3141374aa26b3f341) fix: a telemetry payload of many empty batches grows to a multiple of its size (@stonith404)
- [d6e6a15](https://github.com/pocket-id/pocket-id/commit/d6e6a150526fdee5a908833303298ee54f4d2c65) fix: a user can register passkeys without a limit on the CPU time it takes (@stonith404)
- [4c18032](https://github.com/pocket-id/pocket-id/commit/4c1803227b25f8d53911bee342b00837e341f8df) fix: connections that withhold their body or stay idle are never closed (@stonith404)
- [210e766](https://github.com/pocket-id/pocket-id/commit/210e7668340127ca4e5cfbe3b2ef1ad6fb80e580) fix: a user can store an unlimited number of passkeys (@stonith404)
- [217b484](https://github.com/pocket-id/pocket-id/commit/217b484b68a822694cf4bb400b392ea6e7f47d25) fix: anyone can store large pushed authorization requests (@stonith404)
- [46b6af4](https://github.com/pocket-id/pocket-id/commit/46b6af435c32f1ab7ed33a940d90e2ea897ff60b) fix: anyone can store large device authorization requests (@stonith404)
- [20b7a4b](https://github.com/pocket-id/pocket-id/commit/20b7a4b7909f991122db88b4ec8d122406d45066) fix: requests with a wrong secret for a client from v1 or v2 can use all CPU cores (@stonith404)
- [087a597](https://github.com/pocket-id/pocket-id/commit/087a5974384919b3f5c637e51e4a4fe9aff014c3) fix: a SCIM provider that fails every deletion can use up the memory (@stonith404)
- [c45ec9e](https://github.com/pocket-id/pocket-id/commit/c45ec9eb82b3c252cfc5743ad560539d2641beaa) fix: an LDAP group member outside the user filter passes its membership to a user of the same name (@stonith404)
- [089fe3e](https://github.com/pocket-id/pocket-id/commit/089fe3e2d9bd0bbb25f45454e333394287fa3bbb) fix: a SCIM provider can use up the memory with its responses to created users (@stonith404)
- [b73b5b3](https://github.com/pocket-id/pocket-id/commit/b73b5b3d4a1ab733afb0dc203f588fad5d42d76d) fix: a SCIM listing with millions of empty items takes a multiple of its size in memory (@stonith404)
- [3ed6fb1](https://github.com/pocket-id/pocket-id/commit/3ed6fb1e18e7b2b195a4bb8a880ecef342fac977) fix: signing out loads every stored token of the session's grants into memory (@stonith404)
- [299b0a7](https://github.com/pocket-id/pocket-id/commit/299b0a7d0e929dea5bea3130f4c117acdbba56cb) fix: a failed import lets the first visitor set up an admin account (@stonith404)
- [75d2e9c](https://github.com/pocket-id/pocket-id/commit/75d2e9c5088e86877c520f4f7222ff89f988f990) fix: a NUL byte in one LDAP user's name stops the sync for everyone on Postgres (@stonith404)
- [92e3383](https://github.com/pocket-id/pocket-id/commit/92e338335369c62435cb6dfea7ad130a92c1e2d5) fix: only trust proxies in private IP ranges by default in the Helm chart (@stonith404)
- [057a3bb](https://github.com/pocket-id/pocket-id/commit/057a3bb45010d43d8c832c319fc1e00013fab01e) fix: signed-in users behind the same IP share rate limits (@stonith404)
- [1ad7ba6](https://github.com/pocket-id/pocket-id/commit/1ad7ba6d05ef51e18082a9b62d4507f714b8b85f) refactor: let fosite ignore authorize parameters that were not pushed (@stonith404)
- [90dfdd6](https://github.com/pocket-id/pocket-id/commit/90dfdd6d9189145bbb70f8aab4affaacebafd639) refactor: check the size of stored authorization requests only once (@stonith404)
- [3680377](https://github.com/pocket-id/pocket-id/commit/368037772bc2660bfefd03a5ff4b58fdc043edb8) fix: a stalled request can change a client after it gained access to Pocket ID's own API (@stonith404)
- [f0a976f](https://github.com/pocket-id/pocket-id/commit/f0a976f80504f7540203f023f4ccb694acbd2391) fix: an upload can block the profile picture upload (@stonith404)
- [493a288](https://github.com/pocket-id/pocket-id/commit/493a288d9729a3cb0052665707fad5b3aa21ccb1) fix: only let login codes from an admin or the CLI add a passkey to an admin's account (@stonith404)
- [cf9b837](https://github.com/pocket-id/pocket-id/commit/cf9b837a5d64f165d2cd804a1c870a6a864dfcd2) fix: explain that write access to users can be enough to sign in as them (@stonith404)
- [457c6c0](https://github.com/pocket-id/pocket-id/commit/457c6c018ad69b67235e0b6fa73ff534addf7e12) refactor: remove dead code (@stonith404)
- [b10a2dc](https://github.com/pocket-id/pocket-id/commit/b10a2dc303d4f1991b22f624ef36dadd7713bd03) refactor: update fosite to v2 (@stonith404)
- [e67238a](https://github.com/pocket-id/pocket-id/commit/e67238a92e2b71d2a2dce00036f5faadce463183) fix: a sign-in approved on another device is reported as a login code (@stonith404)
- [1d218ba](https://github.com/pocket-id/pocket-id/commit/1d218ba3728ec51b8fb5ba11332300e23930e114) chore: update dependencies (@stonith404)
- [8c3c0a6](https://github.com/pocket-id/pocket-id/commit/8c3c0a6e496fa1080716f2f6a3c535cad9df551d) chore: update major dependencies (@stonith404)
- [02e323f](https://github.com/pocket-id/pocket-id/commit/02e323f326dca6a0a1338f6239571f792e2442e5) fix: startup doesn't wait for Postgres behind PgBouncer (@stonith404)
- [90b9e76](https://github.com/pocket-id/pocket-id/commit/90b9e7666248b95b692a06eb979bd11666f28273) fix: login codes are sent to email addresses nobody has confirmed (@stonith404)
- [f1d639a](https://github.com/pocket-id/pocket-id/commit/f1d639ad39999c2b6ac013c6d8c17b4e0fa19a16) fix: only the first federated credential of an issuer is used (@stonith404)
- [fcd3449](https://github.com/pocket-id/pocket-id/commit/fcd34491f4363608ff22d76fc4e8690ccb693cf2) chore(translations): update translations via Crowdin (@pocket-id-bot[bot])
- [84a3e83](https://github.com/pocket-id/pocket-id/commit/84a3e831997493e93532a2af0455f6794c404ffd) release: 3.4.0 (@pocket-id-bot[bot])

Migration and upgrade safeguards are maintained by this Home Assistant app.

## 3.3.0-20261220 (2026-12-20 18:28 UTC)

- Upstream image: ghcr.io/pocket-id/pocket-id:v3 (3.3.0)
- Image digest: sha256:61e663242502fd0db1207219b3837ac08e6cfa3b82c5391b22852a5fd758aa75
- Source: [38991ec3ff4b](https://github.com/pocket-id/pocket-id/commit/38991ec3ff4b1d13809b09cfa4a5f05f5c52372e)

### Upstream commits
- [afa0f63](https://github.com/pocket-id/pocket-id/commit/afa0f63f8cfb56f184e46aae21fb63e0462f43eb) feat: log more details about sent emails (@stonith404)
- [31c2e7b](https://github.com/pocket-id/pocket-id/commit/31c2e7b2fcbb74d4de867a8c9fab1f53026a78bd) fix: run the upgrade tool from /tmp first and fall back to the cache folder (@stonith404)
- [c2e0edb](https://github.com/pocket-id/pocket-id/commit/c2e0edb57b0b246f2a1d6e0fb23c462cc46fc184) feat: tell admins that login codes are off for admins when they ask for one (@stonith404)
- [f25db37](https://github.com/pocket-id/pocket-id/commit/f25db373ac155cd9605b9c6b32f208c32551f154) fix: cap the size of a passkey registration response (@stonith404)
- [bbdee9a](https://github.com/pocket-id/pocket-id/commit/bbdee9aa1eca57e3a8b316c9d5807acf1d197ac2) fix: require admin access to change CIMD clients that may use Pocket ID's API (@stonith404)
- [f8c61d2](https://github.com/pocket-id/pocket-id/commit/f8c61d27a90bd41c22802ee4c4686b69c7518f6f) fix: reject oversized RSA device keys in session binding proofs (@stonith404)
- [a1fa75a](https://github.com/pocket-id/pocket-id/commit/a1fa75a9db27f3610f90854e70063414ce888caa) fix: reject session identifiers whose user ID isn't a UUID before activating an actor (@stonith404)
- [f05337f](https://github.com/pocket-id/pocket-id/commit/f05337f00bcdd22e71a32fe0b4b53bb3dafc091f) fix: limit and clean up the rows anonymous authorization and passkey requests store (@stonith404)
- [3f871f3](https://github.com/pocket-id/pocket-id/commit/3f871f30eed28ac51e56641b862264bb79ace2df) fix: bound the memory SCIM listings and write responses can take (@stonith404)
- [10d1c56](https://github.com/pocket-id/pocket-id/commit/10d1c564a342a7b91ad82f6e275ce0cc1a3a9e48) fix: stop a running SCIM sync from stalling the changes that schedule the next one (@stonith404)
- [94cde8a](https://github.com/pocket-id/pocket-id/commit/94cde8a74f54181cba40aad6d8db7f8978b46d48) fix: keep client IDs and API resources from naming the same audience (@stonith404)
- [9027ef1](https://github.com/pocket-id/pocket-id/commit/9027ef19b6073068ee4a96493d3c572b409b7327) fix: require admin access to turn on login codes for admins (@stonith404)
- [41e4e8f](https://github.com/pocket-id/pocket-id/commit/41e4e8f5956916207d1ffdaa6556a0e2331f6c41) fix: require the SCIM token again when certificate checks are turned off (@stonith404)
- [0d63c4d](https://github.com/pocket-id/pocket-id/commit/0d63c4d33cc208afafbdbfa2900feeea5a977cb6) fix: require users:read and groups:read to choose a SCIM endpoint or start a sync (@stonith404)
- [55b7596](https://github.com/pocket-id/pocket-id/commit/55b75963e5d1362ed2089bdea7e6ac858ae6aba2) fix: keep a Cloudflare city header the audit log can't store from dropping the entry (@stonith404)
- [dd23288](https://github.com/pocket-id/pocket-id/commit/dd232887aaddecb897894cb23cd421dba4979fa6) fix: hide internal details of logo errors from the create_client tool (@stonith404)
- [9cc8049](https://github.com/pocket-id/pocket-id/commit/9cc8049b9a519f60c1b7684d3e43c9d92a1aed2c) fix: cap the length of a search_docs query (@stonith404)
- [dec4f08](https://github.com/pocket-id/pocket-id/commit/dec4f08462eed6581cb160666a838c76c830dde3) fix: compare a sign-in only with the user's recent browsers (@stonith404)
- [7ea4559](https://github.com/pocket-id/pocket-id/commit/7ea455985e6695ce691abe7adecf3f32e7f563b1) fix: match CIMD redirect URIs exactly instead of as callback URL patterns (@stonith404)
- [4bd6e8e](https://github.com/pocket-id/pocket-id/commit/4bd6e8e1d3bb2f39eef9674b13451dce0680b87d) feat: widen the feature selection sheet when the photo has room (@stonith404)
- [442c6bf](https://github.com/pocket-id/pocket-id/commit/442c6bfe1bbd304f9b1374b3a13da285c1c5e77a) fix: stop login codes from sessions without sudo mode from signing in as a later-promoted admin (@stonith404)
- [8f8451e](https://github.com/pocket-id/pocket-id/commit/8f8451ef4877f6bab0ca7725bf354a5b71d15680) fix: never follow redirects from a SCIM provider (@stonith404)
- [b8f5e79](https://github.com/pocket-id/pocket-id/commit/b8f5e7992fd3f071658cef7500f1703eb54f8f34) fix: never let a wildcard outbound host match an IPv6 literal (@stonith404)
- [8402b75](https://github.com/pocket-id/pocket-id/commit/8402b7589b7c35b5cf1ae5c036c3b26497d9f821) fix: let admins preview appearance options while the configuration is read-only (@stonith404)
- [1d43091](https://github.com/pocket-id/pocket-id/commit/1d43091dfc8dec6f79b92aa1c8ab504b0cdfb92f) fix: end a user's sessions and grants when they are disabled (@stonith404)
- [1c37d6f](https://github.com/pocket-id/pocket-id/commit/1c37d6f78848a3f876ce4591a281e9f9c9dd5c8f) fix: cap the redirect path of login code emails (@stonith404)
- [ec62def](https://github.com/pocket-id/pocket-id/commit/ec62def018f6e5c71bef9f5f961533ade03e0a9d) fix: rate-limit guessing a device flow's user code (@stonith404)
- [1256c25](https://github.com/pocket-id/pocket-id/commit/1256c25f84b0370c990ae6c95b51942f2d2cc74d) fix: accept only supported locales on sign-up and user updates (@stonith404)
- [aa7ea78](https://github.com/pocket-id/pocket-id/commit/aa7ea78305d330ba962cc0eb957d769a4502c271) fix: stop image metadata stripping from looping on huge chunk lengths on 32-bit builds (@stonith404)
- [f35f7c7](https://github.com/pocket-id/pocket-id/commit/f35f7c79647bb58c9ce80dd2ca3cd0fde9794866) feat: allow changing the resource URI of an API (@stonith404)
- [b48fcfb](https://github.com/pocket-id/pocket-id/commit/b48fcfbbd48c49498449254fae6e6c442b1a916f) fix: consume the WebAuthn challenge even when login or reauthentication fails (@stonith404)
- [0c255df](https://github.com/pocket-id/pocket-id/commit/0c255df38774a4783e7d58926908454fb251615c) fix: raise the WebAuthn ceremony timeout to 5 minutes (@stonith404)
- [d99c2be](https://github.com/pocket-id/pocket-id/commit/d99c2bee69406f8f3d8ac08ac71e48a38b66cedd) fix: allow direct connections when PROXY_PROTOCOL is set (@stonith404)
- [032e5df](https://github.com/pocket-id/pocket-id/commit/032e5df81846afd48e29849c535ce90f85728a5d) tests: stop the actor host cleanup from hanging after an early host failure (@stonith404)
- [4a1a676](https://github.com/pocket-id/pocket-id/commit/4a1a676d508e0973129bec88a1cbf0fc242c0137) chore: rename the dependabot group to reset its server-side state (@stonith404)
- [f812662](https://github.com/pocket-id/pocket-id/commit/f812662e9f97d23747cf540871efbc0b122b8fef) fix: draw the backdrop layout's scrollbar in the gap beside the content card (@stonith404)
- [5f37aa1](https://github.com/pocket-id/pocket-id/commit/5f37aa1e4151a6382b595dc45f3e5fe3e519d49a) feat: prefix generated tokens, API keys and client secrets with pid (@stonith404)
- [0338dd3](https://github.com/pocket-id/pocket-id/commit/0338dd388b1f81bbbf6fe67f55482c1f9c55a6f5) tests: expect the pid_ak_ prefix on created API keys (@stonith404)
- [cebcc8f](https://github.com/pocket-id/pocket-id/commit/cebcc8fca9f4a98d990065a77ec932c2833eb4ef) feat: show the device sign-in QR code on phones (@stonith404)
- [a6e7a1f](https://github.com/pocket-id/pocket-id/commit/a6e7a1f4be12c398be6f7435fdd46812b09574d3) chore(deps): Bump the "dependencies" group with 4 updates across multiple ecosystems (#2031) (@dependabot[bot])
- [5c23956](https://github.com/pocket-id/pocket-id/commit/5c23956b86f04e20797d2dd6581b8cfbd481f5e7) chore(translations): update translations via Crowdin (@pocket-id-bot[bot])
- [38991ec](https://github.com/pocket-id/pocket-id/commit/38991ec3ff4b1d13809b09cfa4a5f05f5c52372e) release: 3.3.0 (@pocket-id-bot[bot])

Migration and upgrade safeguards are maintained by this Home Assistant app.

## 3.2.0-20261216 (2026-12-16 22:39 UTC)

- Upstream image: ghcr.io/pocket-id/pocket-id:v3 (3.2.0)
- Image digest: sha256:991ce5abd0f42214ae9f1d988860bcf86e3bdfec0abd9c6236fcba8e3719cba1
- Source: [8747fce10691](https://github.com/pocket-id/pocket-id/commit/8747fce106914b1fd9bed746779390685b25de6d)

### Upstream commits
- [43b08a6](https://github.com/pocket-id/pocket-id/commit/43b08a694b3ae1a1194b1afc34eedad1203c4566) chore: keep translations of changed source strings in Crowdin (@stonith404)
- [18c3e43](https://github.com/pocket-id/pocket-id/commit/18c3e4374e94068aa4c5d19a6037823e68ea3f44) ci: start the Crowdin translation sync job after uploading sources (@stonith404)
- [f1b3716](https://github.com/pocket-id/pocket-id/commit/f1b3716f9732c1c74c43ff6c670649af8545f605) chore(translations): update translations via Crowdin (@pocket-id-bot[bot])
- [1021118](https://github.com/pocket-id/pocket-id/commit/10211186e9b22e9a1ef112e3f2bc43371ce48b20) fix: show the update banner only for a newer release (@stonith404)
- [20e15ec](https://github.com/pocket-id/pocket-id/commit/20e15ecce6d205e7afe3d0f311809ddc2459799c) chore: log successful email sends at debug level (@stonith404)
- [f35a1fb](https://github.com/pocket-id/pocket-id/commit/f35a1fb8a07b376d61d15e512c4adba2a870ce67) chore(translations): add Slovenian language files (@stonith404)
- [6b6dcb9](https://github.com/pocket-id/pocket-id/commit/6b6dcb91417aaff8f47f74ef9f5a254c698aa1eb) chore(translations): add Croatian language files (@stonith404)
- [7f4243e](https://github.com/pocket-id/pocket-id/commit/7f4243ea6a1bda181994afc51878f0112418332c) feat: end the session after a sign-in without staying signed in (@stonith404)
- [bdd6fa1](https://github.com/pocket-id/pocket-id/commit/bdd6fa1567de686f7d962609d20e1416c71661dd) test: reset the SCIM test server between e2e tests (@stonith404)
- [439dd9d](https://github.com/pocket-id/pocket-id/commit/439dd9dcd9b8eb866c2a383b150dc8d192f9da23) feat: add a switch to sync SCIM users without groups (@stonith404)
- [011d983](https://github.com/pocket-id/pocket-id/commit/011d983b5ba105c4ac0ea3624760c9c82a8ad93d) fix: send SCIM emails with the work type (@stonith404)
- [7126aef](https://github.com/pocket-id/pocket-id/commit/7126aef69e6d4c75c05af5e10feaa5b583d5ad3f) fix: reject API access a client can't hold instead of dropping it (@stonith404)
- [aa7a8ad](https://github.com/pocket-id/pocket-id/commit/aa7a8adf8b743de642030686a15563489639aca3) fix: passkey registration fails in Firefox on Windows (@stonith404)
- [fc4337d](https://github.com/pocket-id/pocket-id/commit/fc4337d4fd98d4567fb848a7fea223244ab76bae) fix: hide the passkey warning from users who get login codes by email (@stonith404)
- [8635a64](https://github.com/pocket-id/pocket-id/commit/8635a64ca8f9599661c83f8d08283b0736aa3988) feat: show up to 12 apps as tiles on My apps (@stonith404)
- [f78d129](https://github.com/pocket-id/pocket-id/commit/f78d129faba7bb9f29edcdcd1332050d4d998818) chore(translations): update translations via Crowdin (@pocket-id-bot[bot])
- [8747fce](https://github.com/pocket-id/pocket-id/commit/8747fce106914b1fd9bed746779390685b25de6d) release: 3.2.0 (@pocket-id-bot[bot])

Migration and upgrade safeguards are maintained by this Home Assistant app.

## 3.1.0-20261214 (2026-12-14 16:11 UTC)

- Upstream image: ghcr.io/pocket-id/pocket-id:v3 (3.1.0)
- Image digest: sha256:89d9e93bd17d938421e803efa8b36053586718e261dcb4417be010abb823d958
- Source: [399466bdc8e6](https://github.com/pocket-id/pocket-id/commit/399466bdc8e650a54f1b2078f0394a4e401ba765)

### Upstream commits
- Image/source baseline update; no additional upstream commits were reported.

Migration and upgrade safeguards are maintained by this Home Assistant app.

## 3.0.0-20261214 (2026-12-14 09:00 UTC)

- Upstream image: ghcr.io/pocket-id/pocket-id:v3 (3.1.0)
- Image digest: sha256:89d9e93bd17d938421e803efa8b36053586718e261dcb4417be010abb823d958
- Source: [399466bdc8e6](https://github.com/pocket-id/pocket-id/commit/399466bdc8e650a54f1b2078f0394a4e401ba765)

### Upstream commits
- [6614cd7](https://github.com/pocket-id/pocket-id/commit/6614cd7f0fb8db307b5da7d2714b05b10c4df29e) docs: update Screenshots in README (@stonith404)
- [6c2b9a1](https://github.com/pocket-id/pocket-id/commit/6c2b9a1b3a8decba7a0a3493a208421c0dc23b2a) ci: publish the UI package from a GitHub-hosted runner (@stonith404)
- [fa9988f](https://github.com/pocket-id/pocket-id/commit/fa9988f95d0ef17e46b9c12d17bdfd75c75e2199) chore(deps): bump voidzero-dev/vite-plus from 1.8.0 to 1.10.0 in /docker in the all-dependencies group across 1 directory (#1975) (@dependabot[bot])
- [4906404](https://github.com/pocket-id/pocket-id/commit/4906404e7ddbf417bf6e4b63a7869013faa4bf32) chore(deps): bump the all-dependencies group in /backend with 8 updates (#1974) (@dependabot[bot])
- [813240f](https://github.com/pocket-id/pocket-id/commit/813240f40055b580cf11a7c0bb35876b78c693d8) chore(deps): bump the all-dependencies group with 3 updates (#1973) (@dependabot[bot])
- [6fabc1d](https://github.com/pocket-id/pocket-id/commit/6fabc1d10404e9533f146727b08824d789ebda1e) chore(deps): bump the all-dependencies group with 17 updates (#1976) (@dependabot[bot])
- [5f5beca](https://github.com/pocket-id/pocket-id/commit/5f5becaa5b4ce6e3c5af5724fa5ace0d9728109a) fix: explain that an unpacked upgrade tool must be the original .gz file (@stonith404)
- [bf2237d](https://github.com/pocket-id/pocket-id/commit/bf2237df525990c8d2a43da03721cbcd22aba38e) fix: scale small tile corners with the corner radius setting (@stonith404)
- [96497d2](https://github.com/pocket-id/pocket-id/commit/96497d20472480043f99ae945414a0362cab35ee) feat: let people dismiss the backup passkey reminder and environment notices (@stonith404)
- [77378d3](https://github.com/pocket-id/pocket-id/commit/77378d314ad93f4d4eace1230dbd5fcfe93c7f4c) feat: fold several banners into one line that opens into the list (@stonith404)
- [9ed63af](https://github.com/pocket-id/pocket-id/commit/9ed63af60dbd0fa645aa3c0cf88f4a9ddc94e3df) fix: give upgrade tool errors a hint that matches the failure (@stonith404)
- [3885cd8](https://github.com/pocket-id/pocket-id/commit/3885cd8180ec50ab9c0658f997bf1491e31301f3) fix: show clients that only have a dark logo on My apps (@stonith404)
- [f14c997](https://github.com/pocket-id/pocket-id/commit/f14c9977325fe12ea5ffb14197c3e96eeee0ee0e) chore: upgrade francis to 0.4.0 (#1993) (@ItalyPaleAle)
- [1f349e7](https://github.com/pocket-id/pocket-id/commit/1f349e71437ec5a3b8e4bf7c0a4924c3e05a679d) fix: fall back to display name or username in the My apps greeting (#1986) (@n624-dev)
- [06e9693](https://github.com/pocket-id/pocket-id/commit/06e96937a0f5fb3910d0e175fc8dbe3092825963) feat: set application images from a URL (@stonith404)
- [2a33e42](https://github.com/pocket-id/pocket-id/commit/2a33e42e2539f32da86bb0f9f178b255d528951d) fix(frontend): remove trailing ellipses from button and action labels (#1995) (@kmendell)
- [7bd9810](https://github.com/pocket-id/pocket-id/commit/7bd98107f29547ed8ce1b05ee6a17f5b8658f6f1) fix: passkey registration fails in Firefox on macOS (@stonith404)
- [5aa9a9d](https://github.com/pocket-id/pocket-id/commit/5aa9a9de50e0dd505f0cf14365d769f78fc70563) fix: focus the primary action on every sign-in step (@stonith404)
- [7940224](https://github.com/pocket-id/pocket-id/commit/79402249c6963c76ca557993179355eca66128c1) fix: accept punycode and internationalized email addresses (@stonith404)
- [b490610](https://github.com/pocket-id/pocket-id/commit/b490610d27d1519ff33466ac422908a0e48e94ed) fix: show Active in the users table status column for active users (@stonith404)
- [9bb90b3](https://github.com/pocket-id/pocket-id/commit/9bb90b31c1176333d4c4ed3ac9fab86adc4f69a1) fix: shrink a long application name to fit instead of truncating it (@stonith404)
- [74132e7](https://github.com/pocket-id/pocket-id/commit/74132e7b286daa496abcfeb34ecada78356fa327) fix: keep custom range date inputs inside the date filter popover on iOS (#1981) (@MartinReisinger)
- [c2e871e](https://github.com/pocket-id/pocket-id/commit/c2e871efa7e3d3c885162fd41e7b7f5a50e9fc67) feat: make the pinned apps and launch URL hints on My apps dismissible (@stonith404)
- [34b8ba1](https://github.com/pocket-id/pocket-id/commit/34b8ba17fb72efc43a81449dc4c2001f9eb2c5b3) fix: hide the MCP server menu item when API keys and CIMD are disabled (@stonith404)
- [69a3775](https://github.com/pocket-id/pocket-id/commit/69a37756a4886fedc7f349bf5aa3950aaae5a601) feat: add a client_groups scope and claim source for the groups a client allows (@stonith404)
- [e871973](https://github.com/pocket-id/pocket-id/commit/e871973cc82888d5181b6b66ec7353e3e57670d0) feat: set application images and the title font from files with environment variables (@stonith404)
- [8d81716](https://github.com/pocket-id/pocket-id/commit/8d817162019db7e7d4dd11e2957f49872e56a773) feat: add passkey-endpoints JSON (#1950) (@michaelbeaumont)
- [2ad5a27](https://github.com/pocket-id/pocket-id/commit/2ad5a27443d0a44383786dc07f1e7b2c8fae5bef) chore(translations): update translations via Crowdin (@pocket-id-bot[bot])
- [399466b](https://github.com/pocket-id/pocket-id/commit/399466bdc8e650a54f1b2078f0394a4e401ba765) release: 3.1.0 (@pocket-id-bot[bot])

Migration and upgrade safeguards are maintained by this Home Assistant app.

## 3.0.0-20261211 (2026-12-11)

- Track the stable Pocket ID `v3.0.0` release.
- Remove the development suffix from the Home Assistant app version and promote the app metadata from experimental to stable.
- Simplify the Dockerfile around the upstream release tag and update Vite Plus to `1.10.0` and Go to `1.27.5`.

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
