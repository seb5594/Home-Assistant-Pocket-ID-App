#!/usr/bin/env python3
"""
Upstream Watcher & Changelog Generator für Pocket ID (next / v3).

Funktionen:
1. Prüft GitHub API von `pocket-id/pocket-id` (Branch `main`) auf neue Commits
   sowie den aktuellen Docker-Manifest-Digest von `ghcr.io/pocket-id/pocket-id:next`.
2. Berechnet die nächste Add-on-Version nach exakt dem Schema:
     VERSION (3)-devDATE[.BUILD]
   wobei:
     - Erster Build des Tages (z.B. 2026-12-07): `3-dev20261207`
     - Zweiter Build desselben Tages:            `3-dev20261207.1`
     - Dritter Build desselben Tages:            `3-dev20261207.2`
3. Sammelt alle Upstream-Commit-Messages seit dem letzten gespeicherten SHA
   und schreibt sie strukturiert in `pocket-id/CHANGELOG.md`.
4. Aktualisiert `version:` in `pocket-id/config.yaml` und `.github/upstream_state.json`.
"""

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import requests
except ImportError:
    requests = None  # Erlaubt reines Unit-Testing ohne Netzwerk


VERSION_PATTERN = re.compile(r"^(\d+)-dev(\d{8})(?:\.(\d+))?$")


def compute_next_version(
    current_version: str,
    today_utc: Optional[dt.date] = None,
    major: str = "3",
) -> str:
    """
    Berechnet die Version nach dem Schema `3-devYYYYMMDD[.BUILD]`.
    - Erster Build am Tag -> `3-dev20261207` (kein Suffix)
    - Zweiter Build am selben Tag -> `3-dev20261207.1`
    - Dritter Build am selben Tag -> `3-dev20261207.2`
    """
    if today_utc is None:
        today_utc = dt.datetime.now(dt.timezone.utc).date()

    date_str = today_utc.strftime("%Y%m%d")
    base_today = f"{major}-dev{date_str}"

    match = VERSION_PATTERN.match(current_version.strip())
    if not match:
        return base_today

    prev_major, prev_date, prev_build = match.groups()
    if prev_major != major or prev_date != date_str:
        return base_today

    if prev_build is None:
        return f"{base_today}.1"

    next_build_num = int(prev_build) + 1
    return f"{base_today}.{next_build_num}"


def format_changelog_entry(
    version: str,
    commits: List[Dict[str, Any]],
    image_digest: str = "",
    upstream_repo: str = "pocket-id/pocket-id",
) -> str:
    """Erzeugt einen sauber formatierten Markdown-Abschnitt für CHANGELOG.md."""
    now_str = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"## {version} ({now_str})",
        "",
    ]
    if image_digest:
        lines.append(f"- **Upstream `:next` Digest:** `{image_digest[:24]}...`")
    lines.append(f"- **Upstream Repository:** [`{upstream_repo}`](https://github.com/{upstream_repo})")
    lines.append("")
    lines.append("### Changes since previous build")

    if not commits:
        lines.append("- Rebuilt latest `next` image / toolchain updates.")
    else:
        for c in commits:
            sha = str(c.get("sha", ""))[:7]
            commit_obj = c.get("commit", {})
            raw_msg = str(commit_obj.get("message", "")).splitlines()[0].strip()
            author = (
                (c.get("author") or {}).get("login")
                or (commit_obj.get("author") or {}).get("name")
                or "contributor"
            )
            url = c.get("html_url", f"https://github.com/{upstream_repo}/commit/{sha}")
            lines.append(f"- [`{sha}`]({url}) {raw_msg} (@{author})")

    lines.append("")
    return "\n".join(lines)


def prepend_changelog(changelog_path: Path, entry_md: str) -> None:
    if changelog_path.exists():
        existing = changelog_path.read_text(encoding="utf-8")
    else:
        existing = "# Changelog\n\n"

    if existing.startswith("# Changelog"):
        header, _, rest = existing.partition("\n")
        updated = f"{header}\n\n{entry_md}\n{rest.lstrip()}"
    else:
        updated = f"# Changelog\n\n{entry_md}\n{existing}"

    changelog_path.write_text(updated, encoding="utf-8")


def update_config_version(config_path: Path, new_version: str) -> None:
    content = config_path.read_text(encoding="utf-8")
    updated, count = re.subn(
        r'(?m)^version:\s*["\']?[^"\'\n]+["\']?\s*$',
        f'version: "{new_version}"',
        content,
        count=1,
    )
    if count == 0:
        raise RuntimeError(f"Konnte 'version:' in {config_path} nicht finden.")
    config_path.write_text(updated, encoding="utf-8")


def fetch_github_commits(
    repo: str,
    branch: str,
    since_sha: str,
    token: str = "",
) -> Tuple[str, List[Dict[str, Any]]]:
    if requests is None:
        raise RuntimeError("Python-Paket 'requests' wird für GitHub API Abfragen benötigt.")

    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    # Aktuellen HEAD-Commit des Branches holen
    branch_url = f"https://api.github.com/repos/{repo}/branches/{branch}"
    r = requests.get(branch_url, headers=headers, timeout=20)
    r.raise_for_status()
    head_sha = r.json()["commit"]["sha"]

    if not since_sha:
        # Erster Lauf: letzte 15 Commits anzeigen
        commits_url = f"https://api.github.com/repos/{repo}/commits"
        cr = requests.get(commits_url, headers=headers, params={"sha": branch, "per_page": 15}, timeout=20)
        cr.raise_for_status()
        return head_sha, cr.json()

    if since_sha == head_sha:
        return head_sha, []

    compare_url = f"https://api.github.com/repos/{repo}/compare/{since_sha}...{head_sha}"
    cmp_r = requests.get(compare_url, headers=headers, timeout=20)
    if cmp_r.status_code == 200:
        return head_sha, cmp_r.json().get("commits", [])

    # Fallback bei Force-Push auf main
    commits_url = f"https://api.github.com/repos/{repo}/commits"
    cr = requests.get(commits_url, headers=headers, params={"sha": branch, "per_page": 15}, timeout=20)
    cr.raise_for_status()
    return head_sha, cr.json()


def fetch_ghcr_digest(image_ref: str) -> str:
    """Liest den aktuellen Manifest-Digest für ghcr.io/pocket-id/pocket-id:next aus."""
    if requests is None:
        return ""
    try:
        # image_ref z.B. ghcr.io/pocket-id/pocket-id:next
        without_reg = image_ref.replace("ghcr.io/", "")
        repo, tag = without_reg.split(":", 1)
        tok_r = requests.get(
            f"https://ghcr.io/token?service=ghcr.io&scope=repository:{repo}:pull",
            timeout=15,
        )
        tok_r.raise_for_status()
        token = tok_r.json().get("token", "")
        man_r = requests.head(
            f"https://ghcr.io/v2/{repo}/manifests/{tag}",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json",
            },
            timeout=15,
        )
        return man_r.headers.get("Docker-Content-Digest", "")
    except Exception:
        return ""


def set_github_output(name: str, value: str) -> None:
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            f.write(f"{name}={value}\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Watch upstream Pocket ID changes")
    parser.add_argument("--config", required=True)
    parser.add_argument("--changelog", required=True)
    parser.add_argument("--state-file", required=True)
    parser.add_argument("--upstream-repo", default="pocket-id/pocket-id")
    parser.add_argument("--upstream-branch", default="main")
    parser.add_argument("--upstream-image", default="ghcr.io/pocket-id/pocket-id:next")
    args = parser.parse_args()

    state_path = Path(args.state_file)
    state: Dict[str, Any] = {}
    if state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))

    last_sha = state.get("last_commit_sha", "")
    last_digest = state.get("last_image_digest", "")
    last_version = state.get("last_version", "3-dev20261207")
    token = os.environ.get("GITHUB_TOKEN", "")
    force = os.environ.get("FORCE_BUILD", "false").lower() == "true"

    head_sha, commits = fetch_github_commits(
        args.upstream_repo, args.upstream_branch, last_sha, token=token
    )
    current_digest = fetch_ghcr_digest(args.upstream_image)

    has_changes = (
        force
        or (head_sha != last_sha)
        or (bool(current_digest) and current_digest != last_digest)
    )

    if not has_changes:
        print("Keine neuen Upstream-Änderungen erkannt.")
        set_github_output("updated", "false")
        return 0

    new_version = compute_next_version(last_version)
    entry_md = format_changelog_entry(
        version=new_version,
        commits=commits,
        image_digest=current_digest,
        upstream_repo=args.upstream_repo,
    )

    update_config_version(Path(args.config), new_version)
    prepend_changelog(Path(args.changelog), entry_md)

    state.update(
        {
            "upstream_repo": args.upstream_repo,
            "upstream_branch": args.upstream_branch,
            "last_commit_sha": head_sha,
            "last_image_digest": current_digest or last_digest,
            "last_version": new_version,
            "last_updated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        }
    )
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    print(f"Neue Experimental-Version erstellt: {new_version} ({len(commits)} neue Commits)")
    set_github_output("updated", "true")
    set_github_output("new_version", new_version)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
