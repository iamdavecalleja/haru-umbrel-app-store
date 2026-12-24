#!/usr/bin/env python3
"""Validate all haru-* Umbrel app manifests and compose files.

On pull requests (when BASE_REF is set), also verifies that any app whose
docker-compose.yml changed also bumped `version:` in its umbrel-app.yml so
Umbrel detects and offers the update to users.
"""

import glob
import os
import subprocess
import sys
import yaml

REQUIRED_KEYS = [
    "manifestVersion",
    "id",
    "category",
    "name",
    "version",
    "tagline",
    "description",
    "developer",
    "website",
    "dependencies",
    "repo",
    "support",
    "port",
    "icon",
    "submitter",
    "submission",
]


def check_manifests() -> list[str]:
    errors: list[str] = []
    ports: dict[int, str] = {}
    app_dirs = sorted(
        d for d in glob.glob("haru-*") if os.path.isdir(d)
    )
    if not app_dirs:
        return ["No haru-* app directories found."]

    for app_dir in app_dirs:
        manifest_path = os.path.join(app_dir, "umbrel-app.yml")
        compose_path = os.path.join(app_dir, "docker-compose.yml")

        if not os.path.isfile(manifest_path):
            errors.append(f"{app_dir}: missing umbrel-app.yml")
            continue
        if not os.path.isfile(compose_path):
            errors.append(f"{app_dir}: missing docker-compose.yml")
            continue

        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                manifest = yaml.safe_load(f) or {}
        except Exception as exc:
            errors.append(f"{manifest_path}: invalid YAML ({exc})")
            continue

        missing = [k for k in REQUIRED_KEYS if k not in manifest]
        if missing:
            errors.append(f"{manifest_path}: missing required keys: {missing}")

        if manifest.get("id") != app_dir:
            errors.append(
                f"{manifest_path}: id '{manifest.get('id')}' does not match directory '{app_dir}'"
            )

        port = manifest.get("port")
        if port in ports:
            errors.append(
                f"{manifest_path}: duplicate port {port} (already used by {ports[port]})"
            )
        elif isinstance(port, int):
            ports[port] = app_dir
        else:
            errors.append(f"{manifest_path}: port must be an integer, got {port!r}")

        try:
            with open(compose_path, "r", encoding="utf-8") as f:
                compose = yaml.safe_load(f) or {}
        except Exception as exc:
            errors.append(f"{compose_path}: invalid YAML ({exc})")
            continue

        if not isinstance(compose, dict) or "services" not in compose or not compose["services"]:
            errors.append(f"{compose_path}: missing non-empty 'services' block")

    if not errors:
        print(f"OK: validated {len(app_dirs)} apps with {len(ports)} unique ports.")
    return errors


def check_version_bumps(base_ref: str) -> list[str]:
    errors: list[str] = []
    try:
        changed_raw = subprocess.check_output(
            ["git", "diff", "--name-only", f"{base_ref}...HEAD"],
            text=True,
        )
    except Exception as exc:
        print(f"WARN: skipping version bump check (git diff failed: {exc})")
        return []

    changed = {line.strip() for line in changed_raw.splitlines() if line.strip()}
    compose_apps = sorted(
        {
            p.split("/", 1)[0]
            for p in changed
            if p.startswith("haru-") and p.endswith("/docker-compose.yml")
        }
    )

    for app in compose_apps:
        manifest_path = f"{app}/umbrel-app.yml"
        if not os.path.isfile(manifest_path):
            continue
        if manifest_path not in changed:
            errors.append(
                f"{app}: docker-compose.yml changed without updating {manifest_path}. "
                "Umbrel only detects app updates when `version:` in umbrel-app.yml increases."
            )
            continue
        diff = subprocess.check_output(
            ["git", "diff", f"{base_ref}...HEAD", "--", manifest_path],
            text=True,
        )
        version_changed = any(
            line.startswith("+version:") for line in diff.splitlines()
        )
        if not version_changed:
            errors.append(
                f"{app}: {manifest_path} changed, but `version:` was not bumped. "
                "Umbrel only detects app updates when `version:` increases."
            )

    return errors


def main() -> int:
    errors = check_manifests()
    base_ref = os.environ.get("BASE_REF", "").strip()
    if base_ref:
        errors.extend(check_version_bumps(base_ref))

    if errors:
        print("Validation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
