# Pocket ID für Home Assistant

[![Stage: Experimental](https://img.shields.io/badge/Stage-Experimental-orange?style=for-the-badge)](https://github.com/seb5594/Home-Assistant-Pocket-ID-App)
[![Architekturen](https://img.shields.io/badge/Arch-amd64%20%7C%20aarch64%20%7C%20armv7%20%7C%20armhf%20%7C%20i386-blue?style=for-the-badge)](https://github.com/seb5594/Home-Assistant-Pocket-ID-App)
[![Lizenz: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green?style=for-the-badge)](LICENSE)

Diese experimentelle Home-Assistant-App baut Pocket ID aus einem festgehaltenen Upstream-Quellstand auf Sebastians Alpine-Home-Assistant-Basisimage. Sie unterstützt amd64, aarch64, armv7, armhf und i386. Pocket ID läuft ohne Root-Rechte; die Daten liegen im von Supervisor verwalteten Konfigurations-Mount.

Der Watcher verwendet ghcr.io/pocket-id/pocket-id:v3 nur, wenn das OCI-Versionslabel tatsächlich Major-Version 3 bestätigt. Fehlt das Tag oder zeigt es auf eine andere Hauptversion, wird ghcr.io/pocket-id/pocket-id:next verwendet. Image-Digest und exakter Quell-Commit werden festgehalten. Der erste Build enthält bereits den Importer für Supervisor-Backups des alten v2-Add-ons. Eine Kompatibilitätsprüfung verhindert den Start eines älteren Servers gegen eine neuere Datenbank.

## Installation

1. In Home Assistant Einstellungen → Apps → App Store → Menü → Repositories öffnen. In älteren Versionen: Einstellungen → Add-ons → Add-on-Store.
2. Dieses Repository hinzufügen:

       https://github.com/seb5594/Home-Assistant-Pocket-ID-App

3. Pocket ID installieren, die öffentliche https-Adresse unter app_url eintragen und die App starten.
4. Die öffentliche Adresse öffnen und Pocket ID einrichten. Passkeys benötigen eine sichere Origin.

Die [deutsche App-Dokumentation](pocket-id/DOCS.de.md) erklärt Reverse Proxy, Migration, Snapshots und die Konfiguration. Die [englische Dokumentation](pocket-id/DOCS.md) ist ebenfalls verfügbar.

## Migration vom v2-Add-on von einschmidt

1. Das alte Add-on stoppen und ein Home-Assistant-Supervisor-Backup mit seinen Add-on-Daten erstellen.
2. Das alte Add-on und das Backup behalten, bis die neue App geprüft wurde.
3. Diese App installieren. Beim ersten Start sucht sie im schreibgeschützten Mount /backup. Gibt es mehrere passende Backups, migration_backup auf den exakten Dateinamen setzen. Für verschlüsselte Backups zusätzlich migration_backup_password eintragen.
4. Der Importer prüft die SQLite-Datenbanken und den Verschlüsselungsschlüssel und kopiert die Daten, ohne das Quell-Backup zu verändern.
5. Ist der ausgewählte Upstream-Server älter als die im Backup gespeicherte Serverversion, stoppt der Start sicher. Auf ein kompatibles Upstream-Image warten oder das Datenbank-Downgrade-Risiko prüfen, bevor allow_downgrade aktiviert wird.

Die App durchsucht keine privaten Supervisor-Verzeichnisse und kopiert Daten nicht direkt aus dem Konfigurationsordner eines anderen Add-ons. Für diese Migration ist ein Supervisor-Backup erforderlich.

## Updates und Wiederherstellung

Der tägliche Workflow verfolgt Image-Digest und Quell-Revision, übernimmt neue Upstream-Commit-Meldungen in den Changelog und erstellt experimentelle Datums-Releases. Vor einem Versionswechsel erzeugt der Start eine geprüfte SQLite-Online-Sicherung und kopiert Uploads sowie den Verschlüsselungsschlüssel. Die letzten zehn Snapshots bleiben im App-Konfigurationsordner erhalten.

Für eine Wiederherstellung restore_snapshot auf den exakten Ordnernamen unter /config/pocket-id/.snapshots setzen und die App starten. Der aktuelle Datenordner wird vor dem Aktivieren des geprüften Snapshots beiseitegeschoben.

## Tests

    python -m pip install -r .github/dev/requirements-dev.txt
    python -m pytest -q .github/tests

Die gemeinsame hass-workflows-Engine prüft zusätzlich App-Manifest, Übersetzungen, Shell-Skripte, Dockerfile und jede konfigurierte Architektur.

## Links

- [seb5594 auf GitHub](https://github.com/seb5594)
- [Meine Arbeit unterstützen](https://paypal.me/seb5594)
- [Home Assistant Hub](https://github.com/seb5594/Home-Assistant-Hub)

Mit ♥ in Deutschland erstellt 🇩🇪
