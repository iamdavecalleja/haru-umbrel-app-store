# Haru's Umbrel Community App Store

> [!NOTE]
> Haru's Umbrel Community App Store — personal community app store, not supported for public use.

This repository is a personal community app store for [umbrelOS](https://umbrel.com).

## Included Apps

- **Apprise (`haru-apprise`)**: Centralized webhook notification router supporting Discord, ntfy, Pushover, Telegram, and 80+ services via tag-based routing.
- **Bifrost (`haru-bifrost`)**: Lightweight Go AI Gateway & LLM fallback router across Gemini, local Ollama models, and cloud model providers.
- **BookOrbit (`haru-bookorbit`)**: Self-hosted book library and reading companion with Postgres + pgvector.
- **Checkrr (`haru-checkrr`)**: Automated media file integrity checker (`ffprobe`) for Sonarr and Radarr.
- **Cleanuparr (`haru-cleanuparr`)**: Automated queue cleaner, malware blocker, and seeding manager for Sonarr, Radarr, qBittorrent, and SABnzbd.
- **Grimmory (`haru-grimmory`)**: Self-hosted library/media tool with MariaDB.
- **Helium Services (`haru-helium-services`)**: Self-hosted Helium services stack (extension proxy, uBO, nginx).
- **Kapowarr (`haru-kapowarr`)**: Comic book download manager and library automation.
- **Pocket ID (`haru-pocket-id`)**: Simple OIDC identity provider with passkey authentication.
- **qBittorrent VPN (`haru-qbittorrent-vpn`)**: qBittorrent + FlareSolverr routed exclusively through Gluetun WireGuard VPN (Surfshark) with a strict kill-switch.
- **Rakazo (`haru-rakazo`)**: Autonomous AI teammates platform with secure container sandboxes, tool use, and passkey SSO.
- **ReadMeABook (`haru-readmeabook`)**: Self-hosted audiobook and book request/management companion.
- **Recyclarr (`haru-recyclarr`)**: Automatically synchronizes TRaSH Guides quality profiles, custom formats, and media naming conventions to Sonarr and Radarr.
- **Seekarr (`haru-seekarr`)**: Headless scheduled missing and upgrade searcher for Sonarr and Radarr (no web UI, no open ports).
- **Supermemory (`haru-supermemory`)**: Self-hosted semantic memory and knowledge graph system for contextual AI recall.
- **UniFi Network MCP (`haru-unifi-network-mcp`)**: Model Context Protocol server for UniFi Network management.
- **Unpackerr (`haru-unpackerr`)**: Automated archive extraction daemon for Sonarr and Radarr torrent downloads.

## Adding to Umbrel

To install apps from this community store on your Umbrel server:

1. Open your Umbrel web dashboard (`http://umbrel.local`).
2. Navigate to **App Store**.
3. Click the three dots menu (**⋮**) in the top right corner.
4. Select **Community App Stores**.
5. Paste the GitHub repository URL:
   ```
   https://github.com/iamdavecalleja/haru-umbrel-app-store
   ```
6. Click **Add**. The store and its apps will appear in your App Store catalog.

## Keeping Apps Up to Date (Renovate + CI)

All apps in this store are monitored for upstream container updates using the **Renovate GitHub App** ([`renovate.json`](./renovate.json)) plus a validation workflow ([`.github/workflows/validate.yml`](./.github/workflows/validate.yml)).

### How it works
- Renovate automatically scans **every** `haru-*/docker-compose.yml` for new image tags and `@sha256` digests (`minimumReleaseAge: 3 days`, Dependency Dashboard enabled).
- Database **major** upgrades (`postgres`, `pgvector/pgvector`, `mariadb`, `mysql`, `redis`) are blocked from automatic PRs to prevent accidental breaking migrations.
- **Important Umbrel rule**: Umbrel only offers an update to users when `version:` in `haru-<app>/umbrel-app.yml` **changes**. On every Renovate PR that updates `docker-compose.yml`, bump `version:` in that app's `umbrel-app.yml` before merging:
  - For a new upstream version tag (e.g., `2.4.0` → `2.4.1`), set `version: "2.4.1"`.
  - For a digest-only or packaging change (e.g., `:latest` or config tweak), increment a suffix (e.g., `"0.3.0"` → `"0.3.0-1"`).
- The `Validate App Store` GitHub Action checks:
  - Required keys in every `haru-*/umbrel-app.yml`.
  - Directory name matches `id:`.
  - Zero duplicate `port:` values across the entire store.
  - Valid YAML and non-empty `services:` in every `haru-*/docker-compose.yml`.
  - Any PR that modifies `haru-<app>/docker-compose.yml` also bumps `version:` in `haru-<app>/umbrel-app.yml`.

### Checklist for Adding a New App
Future apps are **automatically picked up by Renovate and CI** with no changes to `renovate.json` or `.github/workflows/validate.yml` as long as you follow these conventions:

1. Create a directory named **`haru-<app-id>/`**.
2. Add `umbrel-app.yml` with `id: haru-<app-id>`, a unique integer `port:`, and a quoted `version: "X.Y.Z"`.
3. Add `docker-compose.yml` using standard `image:` lines (prefer versioned tags over `:latest`; Renovate will also pin digests automatically).
4. Add an icon at `haru-<app-id>/images/icon.svg` (or `icon.png`) and reference it in `umbrel-app.yml`.
5. Run locally before pushing:
   ```bash
   python3 .github/scripts/validate_store.py
   ```
6. Add the new app to **Included Apps** above.
