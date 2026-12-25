#!/usr/bin/env python3
"""Automatically bump `version:` in haru-*/umbrel-app.yml on Renovate PRs.

When a Renovate PR updates image tags/digests in haru-<app>/docker-compose.yml:
  - If the primary image tag changed to a newer semver/version string, update
    `version:` in umbrel-app.yml to match (stripping any leading `v` or `release-`).
  - Otherwise (digest-only update, floating tag like :latest/:edge, or sidecar
    DB/helper image bump), increment a `-N` revision suffix on `version:`.
"""

import os
import re
import subprocess
import sys

import yaml

IGNORED_SIDECARS = (
    "postgres",
    "pgvector",
    "mariadb",
    "mysql",
    "redis",
    "busybox",
    "alpine/openssl",
)


def extract_tag(image: str) -> str | None:
    no_digest = image.split("@", 1)[0]
    if ":" not in no_digest:
        return None
    repo, tag = no_digest.rsplit(":", 1)
    if any(tok in repo for tok in IGNORED_SIDECARS):
        return None
    return tag


def normalize_version_tag(tag: str) -> str | None:
    if tag.lower() in ("latest", "edge", "nightly", "main", "master"):
        return None
    cleaned = re.sub(r"^(?:v|release-)", "", tag)
    if re.match(r"^\d+\.\d+", cleaned):
        return cleaned
    return None


def bump_suffix(version: str) -> str:
    m = re.match(r"^(.*)-(\d+)$", version)
    if m:
        return f"{m.group(1)}-{int(m.group(2)) + 1}"
    return f"{version}-1"


def main() -> int:
    base_ref = os.environ.get("BASE_REF", "origin/main")
    changed_raw = subprocess.check_output(
        ["git", "diff", "--name-only", f"{base_ref}...HEAD"],
        text=True,
    )
    changed = {line.strip() for line in changed_raw.splitlines() if line.strip()}
    compose_apps = sorted(
        {
            p.split("/", 1)[0]
            for p in changed
            if p.startswith("haru-") and p.endswith("/docker-compose.yml")
        }
    )

    updated: list[str] = []
    for app in compose_apps:
        manifest_path = f"{app}/umbrel-app.yml"
        compose_path = f"{app}/docker-compose.yml"
        if not (os.path.isfile(manifest_path) and os.path.isfile(compose_path)):
            continue

        # Skip if this PR already bumped version: in umbrel-app.yml
        if manifest_path in changed:
            mdiff = subprocess.check_output(
                ["git", "diff", f"{base_ref}...HEAD", "--", manifest_path],
                text=True,
            )
            if any(line.startswith("+version:") for line in mdiff.splitlines()):
                print(f"{app}: version already bumped in PR, skipping.")
                continue

        # Inspect changed image lines in docker-compose.yml
        cdiff = subprocess.check_output(
            ["git", "diff", f"{base_ref}...HEAD", "--", compose_path],
            text=True,
        )
        new_version_tag: str | None = None
        for line in cdiff.splitlines():
            if not line.startswith("+") or line.startswith("+++"):
                continue
            m = re.match(r"^\+\s*image:\s*['\"]?([^\s'\"]+)", line)
            if not m:
                continue
            tag = extract_tag(m.group(1))
            if not tag:
                continue
            norm = normalize_version_tag(tag)
            if norm:
                new_version_tag = norm
                break

        with open(manifest_path, "r", encoding="utf-8") as f:
            txt = f.read()
        vm = re.search(r'^(version:\s*"?)([^\n"]+)("?\s*)$', txt, flags=re.M)
        if not vm:
            print(f"WARN: no version line found in {manifest_path}", file=sys.stderr)
            continue

        old_ver = vm.group(2)
        if new_version_tag and new_version_tag != old_ver and not old_ver.startswith(f"{new_version_tag}-"):
            new_ver = new_version_tag
        else:
            new_ver = bump_suffix(old_ver)

        new_txt = txt[: vm.start()] + f'version: "{new_ver}"' + txt[vm.end() :]
        # Keep releaseNotes fresh so Umbrel users see a clear update summary & upstream releases link
        parsed = yaml.safe_load(new_txt) or {}
        repo_url = (parsed.get("repo") or "").rstrip("/")
        if repo_url:
            note_text = f"Updated to {new_ver}. See upstream release notes at {repo_url}/releases."
        else:
            note_text = f"Updated to {new_ver}."
        rnm = re.search(r"^releaseNotes:.*(?:\n[ \t]+.*)*", new_txt, flags=re.M)
        if rnm:
            new_txt = new_txt[: rnm.start()] + f"releaseNotes: >-\n  {note_text}" + new_txt[rnm.end() :]
        with open(manifest_path, "w", encoding="utf-8") as f:
            f.write(new_txt)

        # Sanity check resulting YAML
        yaml.safe_load(new_txt)
        print(f"Bumped {app}: {old_ver} -> {new_ver}")
        updated.append(manifest_path)

    if updated:
        print(f"Updated {len(updated)} manifest(s).")
    else:
        print("No manifests needed bumping.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
