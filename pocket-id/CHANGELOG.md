# Changelog

## 3.6.0-20270101

- Rebuild on Home Assistant base 3.25-2026.12.0; upstream Pocket ID 3.6.0 is unchanged.
- Restore valid footer script syntax without changing proxy behavior.

## 3.6.0-20261231 (2026-12-31 02:47 UTC)

- Upstream image: ghcr.io/pocket-id/pocket-id:v3 (3.6.0)
- Image digest: sha256:ac9641f9d6edf9f98f02aa946706206fea63ffe18e8d7c05fe142c8f03b9de21
- Source: [aae038b0e39b](https://github.com/pocket-id/pocket-id/commit/aae038b0e39bfe2f3f33d3379e999b20afb64bdd)

### Upstream commits
- [8f79287](https://github.com/pocket-id/pocket-id/commit/8f7928784f3f50e5130803fc8f71813861241fa4) docs: clean up contribution section in README (@stonith404)
- [2aa583e](https://github.com/pocket-id/pocket-id/commit/2aa583e9a9d6cd68935e5b87d40cbdb0cb16b0b6) refactor: replace deprecated Svelte `{@const}` tags with `{const}` (#2079) (@kmendell)
- [d57ebd5](https://github.com/pocket-id/pocket-id/commit/d57ebd52a92e84f43b32f44de634d3862abcfce2) chore: raise the minimum Svelte and SvelteKit versions (@stonith404)
- [a0b2af9](https://github.com/pocket-id/pocket-id/commit/a0b2af9c0c6ccd85c736c39c55bdc661d6a6572a) refactor: replace deprecated Svelte and SvelteKit syntax (@stonith404)
- [dfa0452](https://github.com/pocket-id/pocket-id/commit/dfa0452c7405072188c05b2a8bbacec5117a5e5a) refactor: modernize Go code with go fix (@stonith404)
- [9980e83](https://github.com/pocket-id/pocket-id/commit/9980e8375bd12975f3d979a46fc1bfcdfecc89c7) fix: failed page loads could crash the server (@stonith404)
- [1ed9fe8](https://github.com/pocket-id/pocket-id/commit/1ed9fe857e2472e1bf9e0e88382a44cb84285d5d) fix: unpack each frontend asset only once (@stonith404)
- [a440332](https://github.com/pocket-id/pocket-id/commit/a44033264121692856a1446ab9c5f1c73c501bca) fix: refuse form submissions from signed-out browsers too (@stonith404)
- [4b2a439](https://github.com/pocket-id/pocket-id/commit/4b2a4392ca19ec607bac8dcf2f854eedafe3a11b) fix: refuse huge RSA keys in federated client assertions (@stonith404)
- [9caac2f](https://github.com/pocket-id/pocket-id/commit/9caac2f1052f1982f6836be188953415c4fcc157) fix: logout with an outdated ID token didn't end the grant (@stonith404)
- [0e59d40](https://github.com/pocket-id/pocket-id/commit/0e59d40c667555aca29dcfb32f44eca66890a4b9) fix: name metadata document clients by their host on the sign-out page (@stonith404)
- [b39727f](https://github.com/pocket-id/pocket-id/commit/b39727ff5c333e5e145bfd943466f0c9faa80e7c) fix: adding many groups to a client could block all writes (@stonith404)
- [f30c59a](https://github.com/pocket-id/pocket-id/commit/f30c59a726ea4d139a6d9105c3d930eab49f41d6) fix: a consent revoked during sign-in was granted again without asking (@stonith404)
- [fc86950](https://github.com/pocket-id/pocket-id/commit/fc86950f369e36cab5e7bfe5ae339252ec52b798) fix: bound the stored size of every authorization request (@stonith404)
- [90c52b3](https://github.com/pocket-id/pocket-id/commit/90c52b328adcea4ed10430ec8f07112199578413) fix: refuse a grant when its session ended while the request was held open (@stonith404)
- [e64a9d3](https://github.com/pocket-id/pocket-id/commit/e64a9d3120b27f43c9d68e36d60b48e548e93780) fix: a deselected scope was granted again on the next sign-in (@stonith404)
- [6635b47](https://github.com/pocket-id/pocket-id/commit/6635b4708dac4b0fdb152483529fd7a6ef24ec27) fix: announce a session only once when a client's access is revoked (@stonith404)
- [0061245](https://github.com/pocket-id/pocket-id/commit/006124540929799fd68bb4f5120cb61a5aa4945c) fix: limit the number of sessions per user (@stonith404)
- [ca6ed02](https://github.com/pocket-id/pocket-id/commit/ca6ed02c2a76631b36a851e591d2e4f00476c0e2) fix: delete login codes before ending the sessions when signing out everywhere (@stonith404)
- [f15fdb4](https://github.com/pocket-id/pocket-id/commit/f15fdb45c657158786317e05653d0cac0970cda6) fix: leave chosen text out of sign-in emails to unconfirmed addresses (@stonith404)
- [1bc7599](https://github.com/pocket-id/pocket-id/commit/1bc75992c13ec6318c250e0cbd0ef767e5eb405d) fix: leave chosen text out of API key expiry emails to unconfirmed addresses (@stonith404)
- [8ca88ae](https://github.com/pocket-id/pocket-id/commit/8ca88ae311a74e84c29b56156e28c8b18baba3d0) fix: config:write could choose the groups and claims of new accounts (@stonith404)
- [fc0e7ac](https://github.com/pocket-id/pocket-id/commit/fc0e7acdc59aa30435666e635f75be5c7520d054) fix: limit the number of custom claims per user and group (@stonith404)
- [ac62b7b](https://github.com/pocket-id/pocket-id/commit/ac62b7b0e7a3bf0a39fe5f3f6b1c27f6c2acef58) fix: refuse overlong resource IDs from SCIM providers (@stonith404)
- [74bc668](https://github.com/pocket-id/pocket-id/commit/74bc66866b629687fa0d7ecaed92fc9526efeb04) fix: pressing Enter quickly could confirm a page that just came to the front (@stonith404)
- [0a08367](https://github.com/pocket-id/pocket-id/commit/0a083679014c6ac93d430b6b84d550c2621cb676) fix: guard the sign-out pages against double clickjacking (@stonith404)
- [2e42873](https://github.com/pocket-id/pocket-id/commit/2e4287365b1d7a87f0230c439928d0785aa6a24a) fix: drop unpacked frontend assets from memory after ten minutes (@stonith404)
- [a0f03ce](https://github.com/pocket-id/pocket-id/commit/a0f03ce6b6a69514e45cd3ab8bf2f7a820cfce95) ci/cd: refuse translations with links that the English text doesn't have (@stonith404)
- [248a153](https://github.com/pocket-id/pocket-id/commit/248a153abda9426ecc75d2db6306b96307af1f7b) fix: API keys and app tokens could turn on emailed login codes (@stonith404)
- [967b661](https://github.com/pocket-id/pocket-id/commit/967b6619fa1ea712c873303f9009e1067092abd3) feat: add ability to move to a new domain without losing passkeys (#2084) (@stonith404)
- [daaaf7a](https://github.com/pocket-id/pocket-id/commit/daaaf7a1ec6c7ed8d1de9282b4532367b0402934) test: fix session limit test on Windows (@stonith404)
- [a1cc49e](https://github.com/pocket-id/pocket-id/commit/a1cc49e23509ede657a9d0ab5df1666e178d298c) fix: client secrets of authorization requests were stored without a size limit (@stonith404)
- [0846d76](https://github.com/pocket-id/pocket-id/commit/0846d76837bfcd0e810ab437608e9bc2391aa16b) fix: an email link could verify a lookalike address on Postgres (@stonith404)
- [b9bc7e1](https://github.com/pocket-id/pocket-id/commit/b9bc7e1a7c2946699a82f63b652cadd4e4d019d6) fix: refuse grants of clients the user no longer authorizes (@stonith404)
- [d4f2882](https://github.com/pocket-id/pocket-id/commit/d4f2882086bb31102d476c8df2333b0ee0bcca5f) fix: limit the total size of custom claims per user and group (@stonith404)
- [34688b3](https://github.com/pocket-id/pocket-id/commit/34688b31f3ffc0f68b8de5310d900479d4014028) fix: refuse JPEG images that take seconds to decode (@stonith404)
- [c984011](https://github.com/pocket-id/pocket-id/commit/c984011788f7fcf0c9a89233dc461aa2b9034373) fix: canceled requests skipped the rate limit of another replica (@stonith404)
- [9277fa1](https://github.com/pocket-id/pocket-id/commit/9277fa178a55748175cb4b6b789c3253cfb76300) fix: API keys and app tokens could turn off sign-in notifications (@stonith404)
- [631c9d5](https://github.com/pocket-id/pocket-id/commit/631c9d5d08d3ecaa47962897c12f4060e0034342) fix: check max_age again when an interaction is resumed (@stonith404)
- [7cdeb55](https://github.com/pocket-id/pocket-id/commit/7cdeb554068cb087d688aac7e51b3e3c0fa168de) fix: warn that key rotation can't stop replicas with a standalone Francis runtime (@stonith404)
- [8c864d4](https://github.com/pocket-id/pocket-id/commit/8c864d4f7d0b193f06e46945f506f77514b18ef1) fix: remove every metadata chunk from PNG images (@stonith404)
- [143466b](https://github.com/pocket-id/pocket-id/commit/143466b6b7c51114ace11ece9c8fb660e9ea52b2) fix: leave the query out of traces (@stonith404)
- [b9a55fd](https://github.com/pocket-id/pocket-id/commit/b9a55fd78924f4cc2e34befd5dcbe5207d7e86c5) fix: stop waiting for clients that don't read their response (@stonith404)
- [8016b4d](https://github.com/pocket-id/pocket-id/commit/8016b4dce7319206c6730e100b0ab62ecb7b9241) fix: name metadata document clients by their host in the tab title of the sign-in page (@stonith404)
- [00fc51d](https://github.com/pocket-id/pocket-id/commit/00fc51dcc3667ad06bdafdef603ab1370bc50984) fix: label metadata document clients wherever admins pick or list clients (@stonith404)
- [bcf5675](https://github.com/pocket-id/pocket-id/commit/bcf5675e12392bf80024861a649a54e9146b33d1) fix: offer all supported image formats in the background and logo pickers (@stonith404)
- [b3e943b](https://github.com/pocket-id/pocket-id/commit/b3e943b49f02bd509a7fd869d14fd947d258a8ad) refactor: shorten the metadata document label to CIMD (@stonith404)
- [814315d](https://github.com/pocket-id/pocket-id/commit/814315de3750e417c1429872d446c23608409404) feat: add support for token exchange (RFC 8693) (@stonith404)
- [dc7598a](https://github.com/pocket-id/pocket-id/commit/dc7598a15e904f05793913ef09e05a56956e537a) fix: clean up the device code from the verification link (#2086) (@tcoenraad)
- [28d6f08](https://github.com/pocket-id/pocket-id/commit/28d6f08330d37c64fab79df9a9a611b9496caea8) feat(appearance): add squircle corners option (#2070) (@cnbrown04)
- [fadfb95](https://github.com/pocket-id/pocket-id/commit/fadfb95460bf79f8d537e7cccfcbfe5349bbaae3) fix: make QR codes easier to scan (@stonith404)
- [c886890](https://github.com/pocket-id/pocket-id/commit/c886890794f17337bcf85fd96a6d372bf24fd926) chore: update dependencies (@stonith404)
- [8c9b20d](https://github.com/pocket-id/pocket-id/commit/8c9b20d1b00269610c87fd4727a25d79d420ed43) fix: passkey registration with security keys fails in Firefox on Windows (@stonith404)
- [f553c6b](https://github.com/pocket-id/pocket-id/commit/f553c6b08468c1859fb1fc8e679df55111991fc8) feat: add link previews (@stonith404)
- [92da679](https://github.com/pocket-id/pocket-id/commit/92da679e76cd88542ca03f083e022e29a5a753c9) feat: add square logo for home screens and link previews (@stonith404)
- [3ba5cbb](https://github.com/pocket-id/pocket-id/commit/3ba5cbb52da254721708b067edbc17100c0bf92c) chore(translations): update translations via Crowdin (@pocket-id-bot[bot])
- [aae038b](https://github.com/pocket-id/pocket-id/commit/aae038b0e39bfe2f3f33d3379e999b20afb64bdd) release: 3.6.0 (@pocket-id-bot[bot])

Migration and upgrade safeguards are maintained by this Home Assistant app.

## 3.5.0-20261228 (2026-12-28 01:14 UTC)

- Upstream image: ghcr.io/pocket-id/pocket-id:v3 (3.5.0)
- Image digest: sha256:020da8d8b8c851c068fde0aa57940dd4cf85570d0970288fe6b838870b54b72b
- Source: [0721bf9a2b37](https://github.com/pocket-id/pocket-id/commit/0721bf9a2b3787dad819a307f466d6dd4bc1b00f)

### Upstream commits
- [d41e9e8](https://github.com/pocket-id/pocket-id/commit/d41e9e82b3a6398999597711834a89b971739352) fix: show new API keys on a single line (@stonith404)
- [52b55b0](https://github.com/pocket-id/pocket-id/commit/52b55b0cca2ef43ec23b6308705c80d57879cacd) fix: members of an LDAP group with an invalid name are no longer synced (#2052) (@libnewton)
- [50d7b57](https://github.com/pocket-id/pocket-id/commit/50d7b572e54e459be5c679a8b702b831e5550c89) fix: signup links can add users to any group with only users:invite (#2056) (@libnewton)
- [c1edfa7](https://github.com/pocket-id/pocket-id/commit/c1edfa7e68f53c1e675bba0655c984f0fa717ae8) fix: a user with more than 10 emails stops the SCIM sync (#2048) (@libnewton)
- [e594fcf](https://github.com/pocket-id/pocket-id/commit/e594fcf488351f1596a9ab226b0cfd9c8511db95) fix: signing out everywhere fails for users with very many grants (#2049) (@libnewton)
- [5d799dd](https://github.com/pocket-id/pocket-id/commit/5d799ddc7b898296158149990437853b5cbc8ec3) fix: a very long LDAP email stops the sync for everyone on Postgres (#2051) (@libnewton)
- [ed99006](https://github.com/pocket-id/pocket-id/commit/ed990065eded37dc1622a5bc2240f2871f4ab949) fix: an LDAP group name that is already taken stops the sync (#2053) (@libnewton)
- [f1e9be4](https://github.com/pocket-id/pocket-id/commit/f1e9be41e9d4eac8dea839bbfde2c38f9b64a2af) fix: login codes still work after signing a user out everywhere (#2058) (@libnewton)
- [642fdcc](https://github.com/pocket-id/pocket-id/commit/642fdccddfe1279edfd7263b81446bdb0f56296c) fix: the device code consent page does not mention the other device (#2059) (@libnewton)
- [d00c052](https://github.com/pocket-id/pocket-id/commit/d00c052dbd535b4f2df36893eb446e2b92d2bc29) fix: waiting device sign-ins can block other requests between replicas (#2061) (@libnewton)
- [63ec8d3](https://github.com/pocket-id/pocket-id/commit/63ec8d34d9809a0d5f6defe757648cb803c429f9) chore: add a sandbox command to see and test changes without Docker (@stonith404)
- [9499bc9](https://github.com/pocket-id/pocket-id/commit/9499bc9293b6597768aededa903118869c73cb6a) fix: LDAP sync marks an email the user entered themselves as verified (@stonith404)
- [ab81c0e](https://github.com/pocket-id/pocket-id/commit/ab81c0ecec284442f19c51d34a2289e5736d0a32) fix: apps can sign users out without asking with an ID token from another session (@stonith404)
- [c5b18c2](https://github.com/pocket-id/pocket-id/commit/c5b18c254d31d4a278694b9ab819ba0f8496402b) fix: signing a user out everywhere leaves them signed in to apps they opened without staying signed in (@stonith404)
- [3ca9807](https://github.com/pocket-id/pocket-id/commit/3ca98073d9f1e4e5bdc17cc8e9f764cf7e782d5e) fix: closing the connection while signing out can leave the session's apps signed in (@stonith404)
- [a014a4a](https://github.com/pocket-id/pocket-id/commit/a014a4a742f6d161698525fec46bcc65259089a1) fix: a U2F security key can pass as any certified model of its vendor (@stonith404)
- [0ca3a33](https://github.com/pocket-id/pocket-id/commit/0ca3a3309d1d0cfcd3a7118fbf04cacbc07319ba) fix: callback URL wildcards ignore letters, digits and underscores that follow them (@stonith404)
- [d432c92](https://github.com/pocket-id/pocket-id/commit/d432c92a3f3f5ea421b01ca3d5daf66afff9fed9) fix: the import confirmation shows the database password (@stonith404)
- [5f3daf1](https://github.com/pocket-id/pocket-id/commit/5f3daf172e1a1e8b2b26c17e5fbca0e042bba6ed) fix: a used client assertion can be replayed shortly after it expires (@stonith404)
- [e14f07f](https://github.com/pocket-id/pocket-id/commit/e14f07fcb4143ce8aff772d7429de29e56eabff2) fix: device authorization requests reveal whether an API exists (@stonith404)
- [fe6a5c5](https://github.com/pocket-id/pocket-id/commit/fe6a5c5f2a39d8140bdcbcb56833a5d5971f25e2) fix: a request held open while signing out everywhere still gets a lasting grant (@stonith404)
- [c6eb2e1](https://github.com/pocket-id/pocket-id/commit/c6eb2e1feed121d83f21b00e423f2242c5f312c4) fix: apps are not told about sign-outs when many users lose access at once (@stonith404)
- [a9fb195](https://github.com/pocket-id/pocket-id/commit/a9fb195d3a46244279b6819e2d0fc8a83e353e6d) fix: a stolen session token can bind the session to another device long after sign-in (@stonith404)
- [306ce91](https://github.com/pocket-id/pocket-id/commit/306ce9143b3302c6adddc98de8fc81fc211f4a93) fix: clients on an IPv6 link-local address bypass rate limits (@stonith404)
- [3d02f8c](https://github.com/pocket-id/pocket-id/commit/3d02f8c6441f6957d9f099cb51c3557034859d2e) fix: an invalid client IP address keeps actions out of the audit log (@stonith404)
- [74d4163](https://github.com/pocket-id/pocket-id/commit/74d416391faa94f7f931c1683e2dd3fd70c51661) fix: browser traces can claim to come from another service (@stonith404)
- [09ecffe](https://github.com/pocket-id/pocket-id/commit/09ecffefcc7436d97d6f3c3fced17576c20eba15) fix: login codes requested by email still work after they were turned off (@stonith404)
- [9795e71](https://github.com/pocket-id/pocket-id/commit/9795e71275819a0b69e17af9deacf3b733568dbb) fix: a user's audit log shows the IP address and device of the admin who changed their account (@stonith404)
- [fcf5598](https://github.com/pocket-id/pocket-id/commit/fcf5598a916937b61caa1afae9d241f069c32d2c) fix: turning on login codes by email needs no admin access while admins are included (@stonith404)
- [b87ee22](https://github.com/pocket-id/pocket-id/commit/b87ee2299aa074c905a032f3aeea1e180e35dad4) fix: a profile update with the same field in two spellings can skip the limit on username and email changes (@stonith404)
- [a695974](https://github.com/pocket-id/pocket-id/commit/a6959744a1b145e036d572dc6d967ba67ef9e4b2) fix: sessions and grants of a deleted user work again when the user is created with the same ID (@stonith404)
- [84c230c](https://github.com/pocket-id/pocket-id/commit/84c230cef83e50558c5993510fc6331d484c71dd) fix: group notes are returned to API keys that may only read users (@stonith404)
- [9974016](https://github.com/pocket-id/pocket-id/commit/997401657c33c5c6f400d4349e570ed003270ec5) fix: a group can be put back on a client with access to Pocket ID's own API while an admin removes it (@stonith404)
- [5d4d565](https://github.com/pocket-id/pocket-id/commit/5d4d5655451eb3239864bc73b22560ba0c8c1526) fix: setup requests on Postgres wait for the users table and can use up the database connections (@stonith404)
- [6556496](https://github.com/pocket-id/pocket-id/commit/6556496b3557cd1b9d09754aa2371703732eb866) fix: a metadata document client taken off the allowlist can still sign users out (@stonith404)
- [5da47af](https://github.com/pocket-id/pocket-id/commit/5da47af0290b7ef8f346fd0687b6839ce13f6181) fix: a sign-in started before a user became an admin grants admin access without the passkey (@stonith404)
- [05c30ac](https://github.com/pocket-id/pocket-id/commit/05c30acdea1f2c4b1ac738bcfc9dbe740a38c32f) fix: a metadata document client keeps skipping consent after its redirect URIs changed (@stonith404)
- [a3346c4](https://github.com/pocket-id/pocket-id/commit/a3346c4a8b6e503e17ae1d06b13c382fde012ce9) fix: signing in as another account in the sign-in-again dialog keeps the previous account's recent items (@stonith404)
- [1330fb0](https://github.com/pocket-id/pocket-id/commit/1330fb09258a5167313295cc519ffac662ec2048) fix: the device asking for a sign-in can add its own text to the approval prompt (@stonith404)
- [b8ce523](https://github.com/pocket-id/pocket-id/commit/b8ce523c0e2ce1d5e6ba258d7522847657b43f5e) fix: verification emails carry the name an unverified user chose (@stonith404)
- [49923e1](https://github.com/pocket-id/pocket-id/commit/49923e1b95010def8be8b01b0492dd2e01a8b868) ci: run the official OpenID conformance suite unattended (@stonith404)
- [ddea0d0](https://github.com/pocket-id/pocket-id/commit/ddea0d0dafcc2284bd3e7e379dae4ae7753eeed0) fix: signing out redirects to a logout callback URL the app didn't ask for (@stonith404)
- [ce65237](https://github.com/pocket-id/pocket-id/commit/ce65237c4406187d10a387b2c281f9c1b1ee7be0) refactor: build token claims from the granted scopes for every grant (@stonith404)
- [18c396c](https://github.com/pocket-id/pocket-id/commit/18c396c95401dc1c86655df853ffeddde907fbf8) chore(deps): Bump the "dependencies" group with 2 updates across multiple ecosystems (#2067) (@dependabot[bot])
- [7a299d4](https://github.com/pocket-id/pocket-id/commit/7a299d451e43573affdb66cd07de56f024ac8767) fix: apps are not told which session to end when it has expired in Pocket ID (@stonith404)
- [b17db13](https://github.com/pocket-id/pocket-id/commit/b17db13fae1cac911ad0adfad791237d3fa59f62) fix: a second LDAP group with the name of the admin group makes its members admins (@stonith404)
- [0dec7e2](https://github.com/pocket-id/pocket-id/commit/0dec7e28bb30eb210aa6d98ed8295fb3a6a1234f) fix: changing a group's allowed clients needs no write access to clients (@stonith404)
- [9679116](https://github.com/pocket-id/pocket-id/commit/9679116390e848803dc05dfedcf1b5ba5360d964) fix: certificate checks can be turned off without entering the SMTP or LDAP password again (@stonith404)
- [71af53e](https://github.com/pocket-id/pocket-id/commit/71af53e158c3bc45d8d4be2a03df64159f1ad0bc) fix: an email change requested before a user became an admin still applies without admin access (@stonith404)
- [f425b89](https://github.com/pocket-id/pocket-id/commit/f425b899ffef43f26c6767d49c1699b4d4be183f) fix: signing in fails on Postgres when the client address is not an IP address (@stonith404)
- [893b55b](https://github.com/pocket-id/pocket-id/commit/893b55baae067b8822f26fdb0db3a137e2bf600b) fix: an LDAP server that stops answering blocks all later syncs (@stonith404)
- [3ba7a45](https://github.com/pocket-id/pocket-id/commit/3ba7a455547b5a60bab0effb497008366f6044c6) fix: an encryption key rotation that failed halfway cannot be finished (@stonith404)
- [a837d51](https://github.com/pocket-id/pocket-id/commit/a837d51d86da018e8d3c6e34fbab0e8af58f06ba) fix: a hostname with special characters can pass as a trusted host and skip the address check (@stonith404)
- [ddf8cf9](https://github.com/pocket-id/pocket-id/commit/ddf8cf9aed1956b9bd2e14c785854b637b13a9ec) fix: removing an email skips the checks and the audit log entry of an email change (@stonith404)
- [6c0302c](https://github.com/pocket-id/pocket-id/commit/6c0302ca9a9d8266f8e10c0e245bc8cf28f18059) fix: disabled users get login codes by email that do not work (@stonith404)
- [d67d6fd](https://github.com/pocket-id/pocket-id/commit/d67d6fdd08f6cbbd5a122739a476a99c4791a5fd) fix: uploading a logo for a client that does not exist leaves the file behind (@stonith404)
- [1a09076](https://github.com/pocket-id/pocket-id/commit/1a0907601bc0c78b74f64d0bf4f7066c426379d3) fix: adding passkeys at the same time writes the app name to shared configuration (@stonith404)
- [9f2716f](https://github.com/pocket-id/pocket-id/commit/9f2716f0c21138d1d0464154a06e4b630d5973e4) fix: photo metadata stays in JPEG logos with padding between their segments (@stonith404)
- [258689f](https://github.com/pocket-id/pocket-id/commit/258689fc7ae0b1fca5abff49fd78caf3eb04ca7e) fix: a MaxMind license key with a trailing newline ends up in the logs (@stonith404)
- [10a8e0a](https://github.com/pocket-id/pocket-id/commit/10a8e0a0264b17725d0d7fc1e8e117fd9954bd1b) fix: signing up in a browser without passkey support locks people out (@stonith404)
- [f818a9b](https://github.com/pocket-id/pocket-id/commit/f818a9bf402ba76e50245a650f6cefbab3a7dfb2) fix: apps with offline access are not told which session to end when it has expired in Pocket ID (@stonith404)
- [e080faf](https://github.com/pocket-id/pocket-id/commit/e080faf9759bcbfea2ab1ec0bb8a114252652b0f) fix: a sign-in link of a client with a wildcard callback URL can send requests to Pocket ID with the user's session (@stonith404)
- [19b1c2b](https://github.com/pocket-id/pocket-id/commit/19b1c2b2a600752591cf8855ddc25ed70045038b) fix: client logos can be loaded from other services on the host of a self-hosted icon library (@stonith404)
- [ca5369e](https://github.com/pocket-id/pocket-id/commit/ca5369e4d83dbeded89a966c1eb3c8564c8d8cda) fix: a client blocked for an admin works again when someone without admin access adds the admin back to its group (@stonith404)
- [82a231a](https://github.com/pocket-id/pocket-id/commit/82a231a8cbbc7587186cf83ab33d58ae0233088f) fix: apps with a metadata document can't use a callback URL on Pocket ID's own host (@stonith404)
- [01b739d](https://github.com/pocket-id/pocket-id/commit/01b739d637c46abb6b879042a164da53312c7471) fix: users can work out where an admin acted from by sorting their own audit log (@stonith404)
- [567cae8](https://github.com/pocket-id/pocket-id/commit/567cae8f8708c1cdbbca438e4822a68c2a63bee9) fix: saved SMTP and LDAP passwords can be guessed without admin access (@stonith404)
- [4c8d6f5](https://github.com/pocket-id/pocket-id/commit/4c8d6f57be1196c93638cd123558949f599be394) fix: login codes created with another spelling of the user ID survive signing the user out everywhere (@stonith404)
- [dae3cf2](https://github.com/pocket-id/pocket-id/commit/dae3cf21332f2b4520bcf5c464b1ac1e2e8dbf53) fix: a user can make the export fail with a date before year 1 (@stonith404)
- [a58415e](https://github.com/pocket-id/pocket-id/commit/a58415e3c55e5b51040012b0513d73267879d5bc) fix: a stolen token of a device-bound session keeps the session from ending when unused (@stonith404)
- [c9e7057](https://github.com/pocket-id/pocket-id/commit/c9e7057065344a31c5a788ee8cdd32519708bb4a) fix: a login code still works after the user turned login codes by email off for themselves (@stonith404)
- [0d83826](https://github.com/pocket-id/pocket-id/commit/0d8382621c425732bc01f721c5d02c8bf903d252) fix: signing out a device doesn't stop a device login it approved shortly before (@stonith404)
- [85488f4](https://github.com/pocket-id/pocket-id/commit/85488f4e4cc84438f6c181ef94d6694a5666e31d) fix: a sign-in cut off by the client can suppress the new sign-in email of the next one (@stonith404)
- [392d985](https://github.com/pocket-id/pocket-id/commit/392d985a71e4ab6a7ea48656be4e6cd0659d0efc) fix: an API key that can only revoke sessions can revoke the tokens of a client (@stonith404)
- [59e8a6e](https://github.com/pocket-id/pocket-id/commit/59e8a6e1b3c9abcc2865fd56e05b0026ddcf5698) fix: a user can fill up the session storage by padding device keys (@stonith404)
- [b47a2a5](https://github.com/pocket-id/pocket-id/commit/b47a2a59d0fd16566b9d96da95c0e7ff03888b81) fix: visitors can sign up with an email address of any length (@stonith404)
- [7ae8ca7](https://github.com/pocket-id/pocket-id/commit/7ae8ca7c5b06b20a32857e0507229b6b2e0f9727) fix: sign-up links can be sent to an email address of any length (@stonith404)
- [2b2d2c1](https://github.com/pocket-id/pocket-id/commit/2b2d2c18b4b46bec81fe8baead9b3dcbe3be34a0) fix: a claim mapping preview with many scopes can keep the server busy (@stonith404)
- [591cbe6](https://github.com/pocket-id/pocket-id/commit/591cbe6763b431bebe5f1be1f97439f7f849d1ff) fix: reading users is enough to see the settings of a client through its preview (@stonith404)
- [89ee99e](https://github.com/pocket-id/pocket-id/commit/89ee99e70017f3fee51609bb3ac456915d61f513) fix: signing in again and again floods an unconfirmed email address with notifications (@stonith404)
- [07a4d8b](https://github.com/pocket-id/pocket-id/commit/07a4d8b7270f4e22e929d32dc9f3e083f50f95a8) fix: API key expiry warnings can flood an unconfirmed email address (@stonith404)
- [ab1cdd1](https://github.com/pocket-id/pocket-id/commit/ab1cdd18e57dd47df71c3e88f23ee58cb505f697) fix: a user who keeps changing their account can hold off the SCIM sync (@stonith404)
- [c9407d7](https://github.com/pocket-id/pocket-id/commit/c9407d7866fbeb9d51fe4e50f18f8fdcda3e5edd) fix: a client can have a hidden second SCIM provider that keeps receiving the directory (@stonith404)
- [9fce829](https://github.com/pocket-id/pocket-id/commit/9fce829319b3c2e22a35171e5071bcb7aa374bb3) fix: wrong client secrets can keep clients with an old secret from getting tokens (@stonith404)
- [0a92c9e](https://github.com/pocket-id/pocket-id/commit/0a92c9e834d6c307b38b67e99d53627e91552aa7) fix: a device approval held open while the user is signed out still grants access (@stonith404)
- [368a96f](https://github.com/pocket-id/pocket-id/commit/368a96fa9b9c5716ea92d82b9c96f049fdaf102d) fix: a link to someone else's sign-in request can sign a user out (@stonith404)
- [d985b3b](https://github.com/pocket-id/pocket-id/commit/d985b3bb8366e04f5f15f1c0ff848c0dd16c2977) fix: interrupted uploads of application images leave files that are never deleted (@stonith404)
- [d42a2d8](https://github.com/pocket-id/pocket-id/commit/d42a2d80c77263a06c31ea9df55a4b01215eeb2f) fix: the logo URL of a client can show other files of a host that only the server can reach (@stonith404)
- [dc0bff8](https://github.com/pocket-id/pocket-id/commit/dc0bff804b8716a6e25dd6131a04c695e89b03ff) fix: photos with a wrong file extension keep their location in public images (@stonith404)
- [2e7d167](https://github.com/pocket-id/pocket-id/commit/2e7d167022050448664b7e9eef30492b4cd95880) fix: photos that aren't perfectly formed keep their location in public images (@stonith404)
- [94f14ed](https://github.com/pocket-id/pocket-id/commit/94f14ed6172a1336364728b0d05141a7ff9534a8) fix: photos keep author, captions, previews and videos in public images (@stonith404)
- [7c18757](https://github.com/pocket-id/pocket-id/commit/7c18757321805dbde787d47cda43f34d547b74d0) fix: sessions of a user the LDAP sync deleted come back when a user is created with the same ID (@stonith404)
- [8e6b67e](https://github.com/pocket-id/pocket-id/commit/8e6b67e9e0f0de30a06fe510f8678553cb226293) refactor: detect the type of downloaded images with the mimetype library (@stonith404)
- [7e55b4f](https://github.com/pocket-id/pocket-id/commit/7e55b4f28829cbba83166f956256339e0879cc80) fix: anyone can add any number of clients through metadata documents (@stonith404)
- [c741f69](https://github.com/pocket-id/pocket-id/commit/c741f69e57bb9e31e0f93f248073e036c9447f7d) fix: HEIC images can be uploaded although most browsers don't show them (@stonith404)
- [49fa93b](https://github.com/pocket-id/pocket-id/commit/49fa93b4a3b5975d10cb00fc5d16af412cd07240) perf: keep SQLite connections open between requests (@stonith404)
- [0a7b0ee](https://github.com/pocket-id/pocket-id/commit/0a7b0eea7e332263506e0af69a1057163f9d94ef) perf: don't wait for the SQLite write lock to read claims (@stonith404)
- [1b38ffd](https://github.com/pocket-id/pocket-id/commit/1b38ffd52c7ca2b8ce2dce3dea83e1d98e3cc8c4) perf: don't load groups and custom claims to authenticate a session (@stonith404)
- [7c89e2e](https://github.com/pocket-id/pocket-id/commit/7c89e2e61458d2b0f533fa1a546ed515bcc3ce54) perf: add missing database indexes and drop redundant ones (@stonith404)
- [4a2163a](https://github.com/pocket-id/pocket-id/commit/4a2163aa80b16bf29ba3d63e2fc7782327698cb0) perf: don't read the whole audit log to list its users and clients (@stonith404)
- [1e671b4](https://github.com/pocket-id/pocket-id/commit/1e671b40e30abb5672e0bbd05a2f4fc5d7da48f4) perf: skip users and groups that didn't change in the LDAP sync (@stonith404)
- [78dd604](https://github.com/pocket-id/pocket-id/commit/78dd604cef69e5b3a03dc936c0235b885daaa584) perf: don't request LDAP profile pictures the sync ignores (@stonith404)
- [fb9ab96](https://github.com/pocket-id/pocket-id/commit/fb9ab96653799c1dcf313daac7c6e60f7a786751) perf: find SCIM users and members without searching the whole list (@stonith404)
- [b254c19](https://github.com/pocket-id/pocket-id/commit/b254c19bfb41be2c475278161ff5173ae46ea482) perf: don't load the allowed groups to serve a client logo (@stonith404)
- [58dba59](https://github.com/pocket-id/pocket-id/commit/58dba59617e753f371d101eacd621d784b29811f) perf: convert only the used column name of a list request (@stonith404)
- [ddac1b3](https://github.com/pocket-id/pocket-id/commit/ddac1b3d06ec4db9773a04b93ac0704069f09c46) perf: import database rows in batches (@stonith404)
- [180ff8e](https://github.com/pocket-id/pocket-id/commit/180ff8e070eb99751235b6934c79381781bff2b4) perf: export the database without holding it in memory (@stonith404)
- [f665762](https://github.com/pocket-id/pocket-id/commit/f665762899fc86742aa0f1968ae98e4fde2e50f1) perf: load the custom claims of a user and their groups with one query (@stonith404)
- [c634931](https://github.com/pocket-id/pocket-id/commit/c634931f5e4d5fb81ae1a7017a836084a74a9ed7) perf: store OAuth sessions without an extra transaction and JSON parsing (@stonith404)
- [c7b3a40](https://github.com/pocket-id/pocket-id/commit/c7b3a407dd96524316068e177f573299a545bcf9) perf: register only the called tool for an MCP tool call (@stonith404)
- [18ff17f](https://github.com/pocket-id/pocket-id/commit/18ff17f11ab356f5eb10d68314cbc97479d25f07) perf: reduce the size of the binary (@stonith404)
- [d4e4089](https://github.com/pocket-id/pocket-id/commit/d4e408967eab7309c1a2095a6de8676094d16b43) perf: delete old audit logs in batches (@stonith404)
- [f15c61f](https://github.com/pocket-id/pocket-id/commit/f15c61f99cfa4b42e039778ee3e831dc22ad921d) perf: record the last use of an API key at most every five minutes (@stonith404)
- [ffa2316](https://github.com/pocket-id/pocket-id/commit/ffa2316d80918247f285d331214cae442a59288c) perf: skip the SCIM sync when an LDAP sync changed nothing (@stonith404)
- [d93301f](https://github.com/pocket-id/pocket-id/commit/d93301f0ca774c45789744573ede2e43c28e5a6c) perf: skip LDAP profile pictures that did not change (@stonith404)
- [fab3233](https://github.com/pocket-id/pocket-id/commit/fab323350778f82e42d6796930e3b1b1b52f0fd3) perf: remove the AWS config loader from the binary (@stonith404)
- [a9c1395](https://github.com/pocket-id/pocket-id/commit/a9c139596c9bace40c81928c8a7c6e887f0db895) perf: import the database without holding it in memory (@stonith404)
- [111d4ac](https://github.com/pocket-id/pocket-id/commit/111d4ac3f192c79fb05f2c6cc4144fd26663867b) perf: leave the token claims out of the stored OAuth sessions (@stonith404)
- [bb7be40](https://github.com/pocket-id/pocket-id/commit/bb7be404f96e9ea155c2d4edea2a615b667c05c8) fix: keep the write-ahead log small while old audit logs are deleted (@stonith404)
- [0b84c8c](https://github.com/pocket-id/pocket-id/commit/0b84c8cbac3b247cf316bf426c75bc265a7310b6) fix: wait for a crashed instance to expire instead of exiting on start (@stonith404)
- [810083b](https://github.com/pocket-id/pocket-id/commit/810083b12f6febac3f6c38e78e876381ab01a873) perf: embed only the compressed frontend files in the binary (@stonith404)
- [035d91f](https://github.com/pocket-id/pocket-id/commit/035d91ff2088bf37d4999a119ff4ba2a31b40c15) perf: render the options of a long table filter while scrolling (@stonith404)
- [8524130](https://github.com/pocket-id/pocket-id/commit/85241302de7d82658b390eb0bab26cb3e3ddfc99) perf: load client logos only when they are about to be seen (@stonith404)
- [a95bffa](https://github.com/pocket-id/pocket-id/commit/a95bffaca9c8e8ee02ad8034474c8edeb4b112ce) perf: leave used sign-in sessions to the cleanup job (@stonith404)
- [91f7f03](https://github.com/pocket-id/pocket-id/commit/91f7f03e14666876039fab81832c5058240524fe) perf: load each client once per sign-in request (@stonith404)
- [a4e0579](https://github.com/pocket-id/pocket-id/commit/a4e05796bd418b57b407c40885c29b959e6a3ff6) perf: keep the settings data while moving between settings pages (@stonith404)
- [000f7fd](https://github.com/pocket-id/pocket-id/commit/000f7fd57ec69ddeb33b83e322377d3d31e3a659) fix: keep the keyboard focus in the sidebar after opening a page (@stonith404)
- [62523de](https://github.com/pocket-id/pocket-id/commit/62523de012128ff6cd5f2a5b72670deaca284559) fix: open clients that have duplicate callback URLs (@stonith404)
- [0534320](https://github.com/pocket-id/pocket-id/commit/053432091ef2543498ef3bdcfabf30c7af014dc1) fix: reject LDAP profile pictures that are one byte too large (@stonith404)
- [a048fec](https://github.com/pocket-id/pocket-id/commit/a048fec124258fd26d45bcf4aecbdfe9d869d968) fix: refuse duplicate callback URLs (@stonith404)
- [6125866](https://github.com/pocket-id/pocket-id/commit/6125866052a7643b0850bd06371278a2f4902677) refactor: move the image size error to the image package (@stonith404)
- [3cb7b41](https://github.com/pocket-id/pocket-id/commit/3cb7b41016dbc7cce82275e6127f896ebf511f65) feat: add a token revocation endpoint (@stonith404)
- [f4b043c](https://github.com/pocket-id/pocket-id/commit/f4b043ca4e4110d9e3ca46c0a3ab77a73b8b4c45) perf: load the members of a group in pages (@stonith404)
- [9beec54](https://github.com/pocket-id/pocket-id/commit/9beec54515d723dba7ff359871f0bb259614e6d2) ci: keep the conformance runner from interrupting the browser's requests (@stonith404)
- [8dd5f3e](https://github.com/pocket-id/pocket-id/commit/8dd5f3e51e82143de1c274a7ba0fa507b5f1be77) ci: keep the conformance runner from restarting Pocket ID (@stonith404)
- [8300569](https://github.com/pocket-id/pocket-id/commit/8300569a37ade5af7eefa4f606a97a7eb17a17e8) fix: the continue link breaks a sign-in while the client is still loading (@stonith404)
- [46781a3](https://github.com/pocket-id/pocket-id/commit/46781a33755f856ea1a6d994a7b5db97036bac02) fix: broken row lines and truncated names in tables on phones (@stonith404)
- [8bbd128](https://github.com/pocket-id/pocket-id/commit/8bbd128ddaade4d9b150c3a644d1389bff25ff17) fix: people who may not use a client can't switch to another account (@stonith404)
- [191ac75](https://github.com/pocket-id/pocket-id/commit/191ac75310b2030d8cefa31b6713d32ccded75e9) fix: requests opened before an admin is removed still run with their old access (@stonith404)
- [8802f76](https://github.com/pocket-id/pocket-id/commit/8802f76ea5918db7ce256ad61a74db40b1925d9e) fix: add a guard to prevent double clickjacking (@stonith404)
- [28cbfc6](https://github.com/pocket-id/pocket-id/commit/28cbfc6cbabe96a9faa29faf1c931cd689780b0b) chore(translations): update translations via Crowdin (@pocket-id-bot[bot])
- [0721bf9](https://github.com/pocket-id/pocket-id/commit/0721bf9a2b3787dad819a307f466d6dd4bc1b00f) release: 3.5.0 (@pocket-id-bot[bot])

Migration and upgrade safeguards are maintained by this Home Assistant app.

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
