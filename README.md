# Haru's Umbrel Community App Store

> [!NOTE]
> Haru's Umbrel Community App Store — personal community app store, not supported for public use.

This repository is a personal community app store for [umbrelOS](https://umbrel.com).

## Included Apps

- **Recyclarr (`haru-recyclarr`)**: Automatically synchronizes TRaSH Guides quality profiles, custom formats, and media naming conventions to Sonarr and Radarr.
- **qBittorrent VPN (`haru-qbittorrent-vpn`)**: qBittorrent + FlareSolverr routed exclusively through Gluetun WireGuard VPN (Surfshark) with a strict kill-switch.
- **Unpackerr (`haru-unpackerr`)**: Automated archive extraction daemon for Sonarr and Radarr torrent downloads.
- **Bifrost (`haru-bifrost`)**: Lightweight Go AI Gateway & LLM fallback router across Gemini, local Ollama models, and cloud model providers.
- **Supermemory (`haru-supermemory`)**: Self-hosted semantic memory and knowledge graph system for contextual AI recall.
- **Rakazo (`haru-rakazo`)**: Autonomous AI teammates platform with secure container sandboxes, tool use, and passkey SSO.
- **Authentik (`haru-authentik`)**: Open-source identity provider and SSO/OIDC service for self-hosted applications.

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
