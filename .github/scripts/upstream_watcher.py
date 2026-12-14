#!/usr/bin/env python3
"""Select a verified Pocket ID v3 image/source and prepare a reproducible HA build."""

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

try:
    import requests
except ImportError:
    requests = None

VERSION_PATTERN = re.compile(
    r"^(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)-"
    r"(?:(?P<channel>dev)\.)?(?P<date>\d{8})(?:\.(?P<build>\d+))?$"
)
SHA_PATTERN = re.compile(r"^[0-9a-f]{40}$")
SEMVER_PATTERN = re.compile(r"(?<!\d)(\d+)\.(\d+)\.(\d+)(?:[-+].*)?$")
MANIFEST_ACCEPT = ", ".join((
    "application/vnd.oci.image.index.v1+json",
    "application/vnd.docker.distribution.manifest.list.v2+json",
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.docker.distribution.manifest.v2+json",
))


def berlin_date(now: dt.datetime | None = None) -> dt.date:
    """Use the user's local calendar day for daily versions, including DST changes."""
    timezone = ZoneInfo("Europe/Berlin")
    return (now or dt.datetime.now(timezone)).astimezone(timezone).date()


def semver_base(version: str) -> str:
    """Return the stable X.Y.Z part of a version label, if present."""
    match = SEMVER_PATTERN.search(version.removeprefix("v").strip())
    return ".".join(match.groups()) if match else ""


def compute_next_version(current_version: str, today: dt.date | None = None, major: str = "3",
                        upstream_version: str = "") -> str:
    """Return the next HA app version for today's verified upstream build.

    The app version keeps the upstream ``MAJOR.MINOR.PATCH`` and adds the
    date/build suffix used by the watcher.  Older versions of this function
    hard-coded ``3.0.0`` and therefore published a Pocket ID 3.1.0 image as
    another 3.0.0 app, which Home Assistant correctly refused as an update.
    Development/fallback image labels may not be SemVer releases; in that
    case the configured major-series version is retained.
    """
    today = today or berlin_date()
    base_version = f"{major}.0.0"
    upstream_base = semver_base(upstream_version)
    if upstream_base and upstream_base.split(".", 1)[0] == major:
        base_version = upstream_base
    base = f"{base_version}-{today:%Y%m%d}"
    match = VERSION_PATTERN.fullmatch(current_version.strip())
    if (not match or match.group("major") != major
            or f"{match.group('major')}.{match.group('minor')}.{match.group('patch')}" != base_version
            or match.group("date") != today.strftime("%Y%m%d")):
        return base
    build = match.group("build")
    # Migrate the former development spelling without creating a needless
    # second build. Existing .N suffixes remain stable across the migration.
    if match.group("channel") == "dev":
        return base if build is None else f"{base}.{build}"
    return f"{base}.{int(build or '0') + 1}"


def format_changelog_entry(version: str, commits: list[dict[str, Any]], image_digest: str,
                           image_ref: str, upstream_version: str, upstream_ref: str,
                           upstream_repo: str = "pocket-id/pocket-id",
                           now: dt.datetime | None = None) -> str:
    timestamp = (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [f"## {version} ({timestamp})", "",
             f"- Upstream image: {image_ref} ({upstream_version})",
             f"- Image digest: {image_digest}",
             f"- Source: [{upstream_ref[:12]}](https://github.com/{upstream_repo}/commit/{upstream_ref})",
             "", "### Upstream commits"]
    if not commits:
        lines.append("- Image/source baseline update; no additional upstream commits were reported.")
    for item in commits:
        sha = str(item.get("sha", ""))
        message = str((item.get("commit") or {}).get("message", "")).splitlines()[0].strip()
        if not SHA_PATTERN.fullmatch(sha) or not message:
            continue
        commit_author = (item.get("commit") or {}).get("author") or {}
        author = (item.get("author") or {}).get("login") or commit_author.get("name") or "upstream contributor"
        url = item.get("html_url") or f"https://github.com/{upstream_repo}/commit/{sha}"
        lines.append(f"- [{sha[:7]}]({url}) {message} (@{author})")
    lines.extend(["", "Migration and upgrade safeguards are maintained by this Home Assistant app.", ""])
    return "\n".join(lines)


def prepend_changelog(path: Path, entry: str) -> None:
    old = path.read_text(encoding="utf-8") if path.exists() else "# Changelog\n\n"
    title = entry.splitlines()[0]
    version = title.split()[1]
    if not old.startswith("# Changelog"):
        old = "# Changelog\n\n" + old
    header, _, rest = old.partition("\n")
    existing = re.search(rf"(?m)^## {re.escape(version)}(?:[ \t].*)?$", rest)
    if existing:
        next_heading = re.search(r"(?m)^## ", rest[existing.end():])
        end = existing.end() + next_heading.start() if next_heading else len(rest)
        rest = rest[:existing.start()] + entry.rstrip() + "\n\n" + rest[end:].lstrip()
        path.write_text(f"{header}\n\n{rest.rstrip()}\n", encoding="utf-8")
        return
    path.write_text(f"{header}\n\n{entry.rstrip()}\n\n{rest.lstrip()}", encoding="utf-8")


def replace_docker_arg(path: Path, name: str, value: str) -> None:
    content = path.read_text(encoding="utf-8")
    pattern = re.compile(rf"(?m)^ARG {re.escape(name)}=.*$")
    updated, count = pattern.subn(f"ARG {name}={value}", content, count=1)
    if count != 1:
        raise RuntimeError(f"Dockerfile must declare ARG {name}")
    path.write_text(updated, encoding="utf-8")


def atomic_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def image_reference_parts(image_ref: str) -> tuple[str, str, str]:
    if not image_ref.startswith("ghcr.io/") or ":" not in image_ref.rsplit("/", 1)[-1]:
        raise ValueError(f"Expected a ghcr.io image reference with tag, got {image_ref!r}")
    repo, tag = image_ref.removeprefix("ghcr.io/").rsplit(":", 1)
    if not repo or not tag or "@" in tag:
        raise ValueError(f"Invalid image reference: {image_ref!r}")
    return "ghcr.io", repo, tag


def registry_token(repo: str) -> str:
    response = requests.get("https://ghcr.io/token",
                            params={"service": "ghcr.io", "scope": f"repository:{repo}:pull"}, timeout=20)
    response.raise_for_status()
    payload = response.json()
    token = payload.get("token") or payload.get("access_token")
    if not token:
        raise RuntimeError("GHCR did not return a pull token")
    return token


def registry_get(repo: str, endpoint: str, token: str, accept: str = ""):
    headers = {"Authorization": f"Bearer {token}"}
    if accept:
        headers["Accept"] = accept
    response = requests.get(f"https://ghcr.io/v2/{repo}/{endpoint}", headers=headers, timeout=30)
    response.raise_for_status()
    return response


def fetch_image_info(image_ref: str) -> dict[str, str]:
    """Read manifest digest and linux/amd64 OCI labels without pulling image layers."""
    _, repo, tag = image_reference_parts(image_ref)
    token = registry_token(repo)
    response = registry_get(repo, f"manifests/{tag}", token, MANIFEST_ACCEPT)
    digest = response.headers.get("Docker-Content-Digest", "")
    manifest = response.json()
    if manifest.get("manifests"):
        candidates = [m for m in manifest["manifests"]
                      if (m.get("platform") or {}).get("os") == "linux"
                      and (m.get("platform") or {}).get("architecture") == "amd64"]
        if not candidates:
            raise RuntimeError(f"Image {image_ref} has no linux/amd64 manifest to inspect")
        manifest = registry_get(repo, f"manifests/{candidates[0]['digest']}", token, MANIFEST_ACCEPT).json()
    config_digest = (manifest.get("config") or {}).get("digest")
    if not config_digest:
        raise RuntimeError(f"Image {image_ref} has no image config")
    config = registry_get(repo, f"blobs/{config_digest}", token).json()
    labels = (config.get("config") or {}).get("Labels") or {}
    version = labels.get("org.opencontainers.image.version") or labels.get("io.pocket-id.upstream.version") or ""
    source_ref = labels.get("org.opencontainers.image.revision") or labels.get("io.pocket-id.upstream.revision") or ""
    version_match = re.search(r"(?:^|[^0-9])(\d+)\.\d+\.\d+", version)
    major = version_match.group(1) if version_match else ""
    if not digest.startswith("sha256:") or not SHA_PATTERN.fullmatch(source_ref):
        raise RuntimeError(f"Image {image_ref} lacks a usable OCI digest/source revision label")
    image_tag = image_ref.rsplit(":", 1)[1]
    version_tag = version.removeprefix("v")
    source_tag = (
        f"v{version_tag}"
        if re.fullmatch(r"\d+\.\d+\.\d+", version_tag)
        else image_tag
    )
    return {"image": image_ref, "digest": digest, "version": version,
            "revision": source_ref.lower(), "major": major, "source_tag": source_tag}


def select_upstream_image(preferred_image: str) -> dict[str, str]:
    """Use v3 only when its OCI version label proves major 3; otherwise try next."""
    candidates = ([preferred_image, preferred_image.rsplit(":", 1)[0] + ":next"]
                  if preferred_image.endswith(":v3") else [preferred_image])
    errors = []
    for image_ref in candidates:
        try:
            info = fetch_image_info(image_ref)
        except Exception as error:
            errors.append(f"{image_ref}: {error}")
            continue
        if image_ref.endswith(":v3") and info["major"] != "3":
            errors.append(f"{image_ref}: image version {info['version']!r} is not v3")
            continue
        if not info["version"]:
            errors.append(f"{image_ref}: OCI version label is missing")
            continue
        return info
    raise RuntimeError("No valid Pocket ID upstream image was found: " + "; ".join(errors))


def github_headers(token: str) -> dict[str, str]:
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def upstream_commits(repo: str, old_ref: str, new_ref: str, token: str = "") -> list[dict[str, Any]]:
    if old_ref and old_ref == new_ref:
        return []
    headers = github_headers(token)
    if old_ref:
        response = requests.get(f"https://api.github.com/repos/{repo}/compare/{old_ref}...{new_ref}",
                                headers=headers, timeout=30)
        response.raise_for_status()
        return response.json().get("commits", [])
    response = requests.get(f"https://api.github.com/repos/{repo}/commits/{new_ref}",
                            headers=headers, timeout=30)
    response.raise_for_status()
    return [response.json()]


def release_exists(repository: str, version: str, token: str = "") -> bool:
    response = requests.get(f"https://api.github.com/repos/{repository}/releases/tags/v{version}",
                            headers=github_headers(token), timeout=20)
    if response.status_code == 404:
        return False
    response.raise_for_status()
    return True


def write_outputs(values: dict[str, str]) -> None:
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as handle:
            for key, value in values.items():
                handle.write(f"{key}={value}\n")


def prepare_update(config_path: Path, changelog_path: Path, state_path: Path,
                   image_info: dict[str, str], upstream_repo: str, repository: str,
                   token: str = "", force: bool = False, today: dt.date | None = None) -> dict[str, str]:
    import yaml

    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    current_version = str(config["version"])
    upstream_base = semver_base(image_info.get("version", ""))
    expected_base = upstream_base if upstream_base.startswith("3.") else "3.0.0"
    current_base = current_version.split("-", 1)[0]
    same_source = (state.get("last_image_digest") == image_info["digest"]
                   and state.get("last_commit_sha") == image_info["revision"]
                   and current_base == expected_base)
    current_release = release_exists(repository, current_version, token)
    changed = force or not same_source
    needs_build = changed or not current_release
    if not needs_build:
        return {"changed": "false", "needs_build": "false", "new_version": current_version}
    if same_source and not force:
        # A previous build failed after source state was committed. Repair Dockerfile
        # defaults if necessary, then retry that exact version without version drift.
        dockerfile = config_path.parent / "Dockerfile"
        dockerfile_text = dockerfile.read_text(encoding="utf-8")
        expected_args = {
            "BUILD_VERSION": current_version,
            "UPSTREAM_TAG": image_info.get("source_tag") or image_info["image"].rsplit(":", 1)[1],
        }
        repaired = False
        for name, value in expected_args.items():
            match = re.search(rf"(?m)^ARG {re.escape(name)}=(\S+)$", dockerfile_text)
            if not match:
                raise RuntimeError(f"Dockerfile must declare ARG {name}")
            if match.group(1) != value:
                replace_docker_arg(dockerfile, name, value)
                dockerfile_text = re.sub(
                    rf"(?m)^ARG {re.escape(name)}=\S+$", f"ARG {name}={value}", dockerfile_text, count=1
                )
                repaired = True
        if repaired:
            return {"changed": "true", "needs_build": "true", "new_version": current_version}
        return {"changed": "false", "needs_build": "true", "new_version": current_version}

    if current_release:
        new_version = compute_next_version(current_version, today,
                                           upstream_version=image_info.get("version", ""))
    elif state.get("last_image_digest") and current_version == state.get("last_version"):
        new_version = compute_next_version(current_version, today,
                                           upstream_version=image_info.get("version", ""))
    else:
        new_version = current_version

    commits = upstream_commits(upstream_repo, state.get("last_commit_sha", ""), image_info["revision"], token)
    entry = format_changelog_entry(new_version, commits, image_info["digest"], image_info["image"],
                                   image_info["version"], image_info["revision"], upstream_repo)
    dockerfile = config_path.parent / "Dockerfile"
    replace_docker_arg(dockerfile, "BUILD_VERSION", new_version)
    source_tag = image_info.get("source_tag") or image_info["image"].rsplit(":", 1)[1]
    replace_docker_arg(dockerfile, "UPSTREAM_TAG", source_tag)
    config["version"] = new_version
    config["name"] = f"Pocket ID ({source_tag})"
    config_path.write_text(yaml.safe_dump(config, sort_keys=False, allow_unicode=True), encoding="utf-8")
    project_path = config_path.parent.parent / "project.json"
    if project_path.exists():
        project = json.loads(project_path.read_text(encoding="utf-8"))
        if project.get("display_name") != config["name"]:
            project["display_name"] = config["name"]
            atomic_json(project_path, project)
    prepend_changelog(changelog_path, entry)
    state.update({"upstream_repo": upstream_repo, "upstream_image": image_info["image"],
                  "last_commit_sha": image_info["revision"], "last_image_digest": image_info["digest"],
                  "last_upstream_version": image_info["version"], "last_version": new_version,
                  "last_updated": dt.datetime.now(dt.timezone.utc).isoformat()})
    atomic_json(state_path, state)
    return {"changed": "true", "needs_build": "true", "new_version": new_version}


def main() -> int:
    parser = argparse.ArgumentParser(description="Watch Pocket ID's verified v3/next image and source revision")
    parser.add_argument("--config", required=True)
    parser.add_argument("--changelog", required=True)
    parser.add_argument("--state-file", required=True)
    parser.add_argument("--upstream-repo", default="pocket-id/pocket-id")
    parser.add_argument("--upstream-image", default="ghcr.io/pocket-id/pocket-id:v3")
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY", "seb5594/Home-Assistant-Pocket-ID-App"))
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if requests is None:
        raise SystemExit("The requests package is required by the upstream watcher")
    token = os.environ.get("GITHUB_TOKEN", "")
    info = select_upstream_image(args.upstream_image)
    result = prepare_update(Path(args.config), Path(args.changelog), Path(args.state_file),
                            info, args.upstream_repo, args.repository, token,
                            force=args.force or os.environ.get("FORCE_BUILD", "false").lower() == "true")
    write_outputs(result)
    print(f"Selected {info['image']} {info['version']} at {info['revision']} ({info['digest']}).")
    print("Build required." if result["needs_build"] == "true" else "Source image is current; no retry is pending.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        print(f"Upstream watcher failed closed: {error}", file=sys.stderr)
        raise SystemExit(1)
