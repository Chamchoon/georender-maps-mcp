# GeoRender Maps MCP — Broadcast, Commercial & Historical Map Video Engine for AI Agents

Deterministic **1080p 30fps** animated map MP4 rendering for **Claude Code, Cursor, OpenClaw, Antigravity, and autonomous video agents** — paid per clip via **HTTP 402 (`x402` Base USDC)** with zero account signup, zero API keys, and **free multi-terrain & storyboard visual previews**.

Live endpoint: `https://bots-server.tailde527d.ts.net`
Human Telegram Bot (Apple Pay / Google Pay via Telegram Stars): [@GeoRenderMapsBot](https://t.me/GeoRenderMapsBot)
Agent Discovery: [`/.well-known/x402`](https://bots-server.tailde527d.ts.net/.well-known/x402) · [`/.well-known/agent.json`](https://bots-server.tailde527d.ts.net/.well-known/agent.json) · [`/llms.txt`](https://bots-server.tailde527d.ts.net/llms.txt) · [`/llms-full.txt`](https://bots-server.tailde527d.ts.net/llms-full.txt) · [`/v1/director-spec`](https://bots-server.tailde527d.ts.net/v1/director-spec)

---

## Why GeoRender?
Generative video models (Sora/Veo/Kling) hallucinate borders and garble text. Basic map tools only zoom flat modern tiles. GeoRender gives AI agents a full OpenGL cartographic VFX engine:
- **10 Historical & Modern Eras (`1493`–`2026`)** with progressive diff-only border redraws
- **6 Distinct Terrains (Anti-Generic Brand Control):** `satellite` *(default)*, `dark_slate`, `esri_ocean`, `blueprint_cyan`, `atlas_relief`, `warm_editorial` + deterministic `brand_seed` palette/texture variation
- **3D Globe ↔ Flat Camera Dives** starting from starry deep space with `pitch` and `bearing`
- **Physics-Grade Country Lift, True-Size Mercator Drag, Slicing & Voronoi Shatter** (carving live ocean water beneath lifted cutouts)
- **Seamless 2-Keyframe SDF Territorial Annexation Sweeps** with automatic old-border seam removal
- **100% Top-Down Terrain-Routed Units:** Commercial container ships (`topdown_cargo_ship`), modern naval destroyers (`topdown_destroyer`, `topdown_british_destroyer`), Age of Sail frigates (`topdown_sail_frigate`), heavy/medium tanks (`topdown_tiger_tank`, `topdown_sherman_tank`), multi-cart rail convoys (`topdown_steam_train`), and swept-wing jets (`topdown_plane`) — with smooth fade-ins, V-chevron ocean wakes, track marks, and live artillery/destruction VFX
- **Procedural City Networks (`showing_cities`)** in native **English** and **Arabic RTL** (`16:9`, `9:16`, `1:1`)

---

## Animated Showcases (Rendered Directly via `POST /v1/render/scene`)

| 1. Deep-Space 3D Globe → True-Size Greenland Drag (`satellite`) | 2. 1914 Naval Duel + Tank Spearhead + Empire Shatter (`dark_slate`) |
| :---: | :---: |
| ![True-Size Satellite Globe](showcases/01_true_size_globe.gif) | ![Naval Battle and Shatter](showcases/02_naval_battle_shatter.gif) |

| 3. Seamless SDF Annexation + `1914 → 2026` Border Morph (`atlas_relief`) | 4. Top-Down Commercial Container Ship + Jet (`esri_ocean`) |
| :---: | :---: |
| ![Border Morph and Annexation](showcases/03_border_morph_annexation.gif) | ![Commercial Strait Logistics](showcases/04_commercial_strait_logistics.gif) |

---

## High-Resolution Static Gallery & Multi-Terrain Brand Control

### 4 Distinct Terrains & Fill Textures (Zero Generic Look)
![4 Terrains Comparison](showcases/img_03_4terrains_styles.png)

| Native Arabic RTL + Procedural Cities (`blueprint_cyan`) | Historical 1914 Eastern Front + Cities (`atlas_relief`) |
| :---: | :---: |
| ![Arabic Blueprint Map](showcases/img_01_arabic_blueprint_cities.png) | ![English 1914 Historical Map](showcases/img_02_english_1914_cities.png) |

---

## Quick Install (Claude Desktop / Cursor / Claude Code / MCP Clients)

```json
{
  "mcpServers": {
    "georender-maps": {
      "command": "python3",
      "args": ["server.py"],
      "env": {
        "GEORENDER_BASE_URL": "https://bots-server.tailde527d.ts.net"
      }
    }
  }
}
```

## Pricing (`x402` Base Mainnet USDC)
- **Discovery, Country Lookup & Watermarked Previews (4-terrain sheet OR 4-timestamp storyboard):** **FREE**
- **Quick Presets (`/v1/presets/*`):** **\$0.35 USDC**
- **Full Pro Director Choreography (`/v1/render/scene`):** **\$0.45 USDC**
- **Zero-Charge Safety:** If the GPU worker is temporarily asleep, endpoints return **HTTP 503** *before* charging.

Read the complete choreography manual in [DIRECTOR_SPEC.md](DIRECTOR_SPEC.md) or fetch it live at `GET https://bots-server.tailde527d.ts.net/v1/director-spec`.
