<!-- header:begin (generated from project metadata) -->
<h1 align="center">
  <img src="https://raw.githubusercontent.com/seb5594/Home-Assistant-Pocket-ID-App/dev/pocket-id/logo.png" alt="Pocket ID (Experimental v3)" width="160" height="160">
  <br>
  Pocket ID (Experimental v3)
</h1>

<p align="center">More Home Assistant apps: <a href="https://github.com/seb5594">seb5594 on GitHub</a></p>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fseb5594%2FHome-Assistant-Apps"><img src="https://img.shields.io/static/v1?label=Home%20Assistant&amp;message=Add%20app%20repository&amp;color=18BCF2&amp;logo=homeassistant&amp;logoColor=white&amp;style=for-the-badge" alt="Home Assistant" height="28"></a><br>
  <a href="https://github.com/seb5594/Home-Assistant-Pocket-ID-App/releases"><img src="https://img.shields.io/static/v1?label=app%20version&amp;message=v3.0.0-dev.20261207.3&amp;color=1877A5&amp;style=for-the-badge" alt="app version" height="28"></a><br>
  <img src="https://img.shields.io/static/v1?label=stage&amp;message=experimental&amp;color=2F855A&amp;style=flat" alt="stage" height="20">
  <img src="https://img.shields.io/static/v1?label=ingress&amp;message=enabled&amp;color=7C3AED&amp;style=flat" alt="ingress" height="20">
  <img src="https://img.shields.io/static/v1?label=arch&amp;message=amd64%20%C2%B7%20aarch64%20%C2%B7%20armv7%20%C2%B7%20armhf%20%C2%B7%20i386&amp;color=157F71&amp;style=flat" alt="arch" height="20">
  <a href="https://github.com/seb5594/home-assistant-base-multi-arch"><img src="https://img.shields.io/static/v1?label=base%20image&amp;message=3.25&amp;color=1877A5&amp;style=flat" alt="base image" height="20"></a>
  <img src="https://img.shields.io/static/v1?label=mounts&amp;message=addon_config%20%28rw%29%20%C2%B7%20backup%20%C2%B7%20ssl&amp;color=B45309&amp;style=flat" alt="mounts" height="20"><br>
  <a href="https://github.com/seb5594/Home-Assistant-Apps/stargazers"><img src="https://img.shields.io/github/stars/seb5594/Home-Assistant-Pocket-ID-App?label=stars&amp;style=flat" alt="stars" height="20"></a>
  <a href="https://github.com/seb5594/Home-Assistant-Apps/forks"><img src="https://img.shields.io/github/forks/seb5594/Home-Assistant-Pocket-ID-App?label=forks&amp;style=flat" alt="forks" height="20"></a>
  <a href="https://github.com/seb5594/Home-Assistant-Pocket-ID-App/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/seb5594/Home-Assistant-Pocket-ID-App/ci.yml?branch=dev&amp;label=checks&amp;style=flat" alt="checks" height="20"></a>
  <a href="https://github.com/seb5594/Home-Assistant-Apps/issues"><img src="https://img.shields.io/github/issues/seb5594/Home-Assistant-Pocket-ID-App?label=issues&amp;style=flat" alt="issues" height="20"></a><br>
  <a href="https://paypal.me/seb5594"><img src="https://img.shields.io/static/v1?label=Support&amp;message=PayPal&amp;color=0070BA&amp;logo=paypal&amp;logoColor=white&amp;style=for-the-badge" alt="PayPal" height="24"></a>
  <a href="https://buymeacoffee.com/seb5594"><img src="https://raw.githubusercontent.com/seb5594/Home-Assistant-Apps/473dc258f963096745aac327df54950eb9b59066/.github/assets/support-beer.svg" alt="Buy me a beer" height="24"></a><br>
  <a href="https://github.com/seb5594/Home-Assistant-Apps#license"><img src="https://img.shields.io/github/license/seb5594/Home-Assistant-Pocket-ID-App?label=license&amp;style=flat" alt="license" height="20"></a>
</p>
<!-- header:end -->

This experimental Home Assistant app builds Pocket ID from its pinned upstream source on Sebastian's Alpine Home Assistant base image. It supports amd64, aarch64, armv7, armhf and i386, runs Pocket ID as a non-root user, and keeps app data in the Supervisor-managed config mount.

The watcher prefers ghcr.io/pocket-id/pocket-id:v3 only when its OCI version label confirms major version 3. If the tag is missing or points to another major, it uses ghcr.io/pocket-id/pocket-id:next and records the image digest and exact upstream commit. The first implementation includes the v2 Supervisor backup importer. A compatibility check prevents an older server build from starting against a newer legacy database.

## Install

1. In Home Assistant, open Settings → Apps → App Store → menu → Repositories. On older releases, open Settings → Add-ons → Add-on Store.
2. Add this repository:

       https://github.com/seb5594/Home-Assistant-Pocket-ID-App

3. Install Pocket ID, set the public https URL in Application URL, then start the app.
4. Open the public URL and complete Pocket ID's initial setup. Passkeys require a secure origin.

See the [English app guide](pocket-id/DOCS.md) or [German app guide](pocket-id/DOCS.de.md) for reverse proxy, migration, snapshots and configuration details.

## Migrating from einschmidt's v2 add-on

1. Stop the old add-on and create a Home Assistant Supervisor backup that includes its add-on data and saved settings.
2. Keep the old add-on and backup until the new app has been checked.
3. Install this app. On its first start, it searches the read-only /backup mount. In the Migration group, select the backup file if more than one matching Pocket ID backup exists and enter its password if it is encrypted.
4. Enter the exact Pocket ID server version from the old add-on logs in the Migration group. Supervisor stores the add-on package version, which is not the Pocket ID server version, so the app will not guess it.
5. The importer validates the SQLite databases and key, copies the data without changing the source backup, and maps supported settings. Existing v3 settings keep priority, and saved `!secret` references remain references.
6. If the selected upstream server is older than the source version, startup stops safely. Keep the backup and wait for a compatible v3 image.

The app does not search private Supervisor folders or copy data directly from another app's config directory. A Supervisor backup is required for this migration path.

## Updates and recovery

The daily workflow tracks the selected upstream image digest and source revision, adds upstream commit messages to the changelog, and creates a date-based experimental release. Before an app version change, startup writes and verifies a SQLite online snapshot and copies uploads and the encryption key. The latest ten snapshots are retained in the app config folder.

To restore a snapshot, enter its exact folder name under /config/pocket-id/.snapshots in the Migration group and start the app. The current data folder is moved aside before the verified snapshot is activated.

## Configuration

The form shows Log, Application URL, the TRUST_PROXY switch, MaxMind GeoLite2, the OIDC client icon library, Migration, and custom environment variables. Other upstream settings are hidden from the form and can be added under custom environment variables. PUID and PGID default to 1000; set them there if the data directory needs a different rootless owner. When updating from an earlier full-form build, the app moves non-default saved values into the new groups or custom environment variables and removes retired option keys.

## Validation

    python -m pip install -r .github/dev/requirements-dev.txt
    python -m pytest -q .github/tests

The shared hass-workflows engine also validates the Home Assistant app manifest, translations, shell scripts, Dockerfile and each declared architecture before publishing.

## Links

- [seb5594 on GitHub](https://github.com/seb5594)
- [Support my work](https://paypal.me/seb5594)
- [Home Assistant Hub](https://github.com/seb5594/Home-Assistant-Hub)

Made with ♥ in Germany 🇩🇪

<!-- support:begin (generated, shared text) -->
## Say thanks ☕

I spend a lot of my free time building these projects because I genuinely enjoy turning new Home Assistant ideas into something useful and sharing them with the community. Many of the smart home gadgets I buy end up here sooner or later – preferably local and cloud-free! As much as I enjoy it, there is still a lot of time and work behind each project.

If you like one of my projects or it makes your everyday life a little easier, a GitHub star ⭐, feedback or a hot drink for my next sleepless night would mean a lot to me. Every bit of support keeps me motivated to bring more ideas to life!

[![PayPal](https://img.shields.io/static/v1?label=Support&message=PayPal&color=0070BA&logo=paypal&logoColor=white&style=for-the-badge)](https://paypal.me/seb5594) [![Buy me a beer](https://raw.githubusercontent.com/seb5594/Home-Assistant-Apps/473dc258f963096745aac327df54950eb9b59066/.github/assets/support-beer.svg)](https://buymeacoffee.com/seb5594)
<!-- support:end -->

<!-- license:begin (generated from the license file) -->
## License

[![license](https://img.shields.io/static/v1?label=license&message=MIT&color=5B6770&style=flat)](LICENSE)

Published under the [MIT License](LICENSE).
<!-- license:end -->
