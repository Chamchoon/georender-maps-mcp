"""Open-source MCP Server for GeoRender (Agent-Native Map Video Engine).

Connects Claude Desktop, Claude Code, Cursor, OpenClaw, or any MCP-compatible
AI agent to the GeoRender FastAPI / x402 server.

Environment variables:
  GEORENDER_BASE_URL   Base URL of your GeoRender server (default: https://bots-server.tailde527d.ts.net)
  X402_PAYMENT_HEADER  Optional pre-signed x402 payment header (for autonomous agents)
"""

from __future__ import annotations

import json
import os
from typing import Annotated, Any, Dict, List, Literal, Optional

import httpx
from pydantic import Field

try:
    from mcp.server.mcpserver import MCPServer as _MCPServer  # mcp 2.x
except ImportError:
    from mcp.server.fastmcp import FastMCP as _MCPServer  # mcp 1.x

from mcp.types import ToolAnnotations

BASE_URL = os.getenv("GEORENDER_BASE_URL", "https://bots-server.tailde527d.ts.net").rstrip("/")

_READ_ONLY_ANNOTATIONS = ToolAnnotations(
    readOnlyHint=True,
    destructiveHint=False,
    idempotentHint=True,
    openWorldHint=True,
)

_PAID_RENDER_ANNOTATIONS = ToolAnnotations(
    readOnlyHint=False,
    destructiveHint=False,
    idempotentHint=False,
    openWorldHint=True,
)

mcp = _MCPServer(
    "georender-maps",
    instructions=(
        "GeoRender renders deterministic 1080p 30fps broadcast, news, commercial logistics, and historical (1493-2026) "
        "animated map MP4 videos across 6 visual terrains (satellite default, dark_slate, esri_ocean, blueprint_cyan, "
        "atlas_relief, warm_editorial). Recommended call order: (1) call list_map_catalog and search_era_countries (free) "
        "to look up valid eras, rigs, themes, and exact country names; (2) for custom scenes, call get_director_spec (free); "
        "(3) call preview_map_styles or preview_storyboard (free) to visually verify framing before spending USDC; "
        "(4) call render_map_preset ($0.35 USDC via x402) or render_director_scene ($0.45 USDC via x402) to render the final MP4."
    ),
)


def _request(
    method: str,
    path: str,
    payload: Optional[Dict[str, Any]] = None,
    payment_header: Optional[str] = None,
) -> Dict[str, Any]:
    headers: Dict[str, str] = {"Accept": "application/json"}
    sig = (payment_header or os.getenv("X402_PAYMENT_HEADER", "")).strip()
    if sig:
        headers["X-PAYMENT"] = sig
        headers["PAYMENT-SIGNATURE"] = sig

    with httpx.Client(timeout=110.0) as client:
        resp = client.request(method, f"{BASE_URL}{path}", json=payload, headers=headers)
        if resp.status_code == 402:
            try:
                challenge = resp.json()
            except Exception:
                challenge = {"raw": resp.text}
            return {
                "payment_required": True,
                "status_code": 402,
                "x402_challenge": challenge,
                "headers": {
                    k: v
                    for k, v in resp.headers.items()
                    if "payment" in k.lower() or "402" in k.lower()
                },
                "hint": "Sign the x402 Base Mainnet (eip155:8453) USDC authorization and retry with payment_header set.",
            }
        resp.raise_for_status()
        return resp.json()


@mcp.tool(annotations=_READ_ONLY_ANNOTATIONS)
def list_map_catalog() -> str:
    """List supported map eras (1493-2026), 6 terrains, 8 visual themes, top-down animated rigs, and presets.

    Use this free read-only tool first to discover valid values for `year`, `terrain`, `theme`, `rig_id`, `aspect`, and `lang`
    before calling any preview or render tool. Do not use this to search country names inside a specific year — use
    `search_era_countries` for country/capital lookup. Makes a single read-only GET request with no charges or side effects.
    """
    return json.dumps(_request("GET", "/v1/catalog"), indent=2)


@mcp.tool(annotations=_READ_ONLY_ANNOTATIONS)
def search_era_countries(
    year: Annotated[
        str,
        Field(description="Historical or modern map era year to query (e.g., '1493', '1789', '1914', '1936', '1950', '2026')."),
    ] = "2026",
    query: Annotated[
        str,
        Field(description="Optional case-insensitive substring filter for country or capital name (e.g., 'ottoman', 'germany', 'paris'). Leave empty to list all entities in the era."),
    ] = "",
) -> str:
    """Search exact historical entity names, capitals, centroids, and bounding boxes for a specific map year.

    Use this free read-only tool before building presets or custom scenes so historical names (e.g., 'German Reich',
    'Ottoman Empire', 'Austria-Hungary' in 1914) match cleanly. Do not use this for theme or vehicle rig discovery — use
    `list_map_catalog` instead. Returns JSON with matching country records and takes no payment.
    """
    q = f"?q={query}" if query else ""
    return json.dumps(_request("GET", f"/v1/years/{year}/countries{q}"), indent=2)


@mcp.tool(annotations=_READ_ONLY_ANNOTATIONS)
def get_director_spec() -> str:
    """Fetch the complete Markdown choreography schema (`DIRECTOR_SPEC.md`) for Pro Director scenes.

    Use this free read-only tool before calling `preview_storyboard` or `render_director_scene` whenever you need
    advanced timeline features: 3D globe dives, multi-year border morphs, SDF territorial annexations (`extensions`),
    country lifting/slicing/Voronoi shattering (`lifted_countries`), or naval/tank/plane combat (`png_items`).
    Do not call this if a simple preset (`render_map_preset`) already covers your scene. Returns Markdown text with zero charges.
    """
    with httpx.Client(timeout=20.0) as client:
        resp = client.get(f"{BASE_URL}/v1/director-spec")
        resp.raise_for_status()
        return resp.text


@mcp.tool(annotations=_READ_ONLY_ANNOTATIONS)
def preview_map_styles(
    preset: Annotated[
        Literal["spotlight", "true_size", "border_morph", "shatter", "route_operation"],
        Field(description="Preset scene template to preview."),
    ] = "spotlight",
    params: Annotated[
        Optional[Dict[str, Any]],
        Field(description="Preset-specific arguments (e.g., {'countries': ['France', 'Germany'], 'year': '2026', 'aspect': '16:9'})."),
    ] = None,
    multi_style: Annotated[
        bool,
        Field(description="When True (default), renders a 2x2 comparison grid across 4 distinct terrains & fill styles. When False, renders a single frame in `theme`."),
    ] = True,
    theme: Annotated[
        str,
        Field(description="Base visual theme used when `multi_style=False` (e.g., 'satellite_broadcast', 'dark_tactical', 'esri_commercial', 'blueprint_defense')."),
    ] = "satellite_broadcast",
    brand_seed: Annotated[
        Optional[str],
        Field(description="Optional brand identifier string or 'random' to deterministically shift colors and textures away from generic defaults."),
    ] = None,
    terrain: Annotated[
        Optional[str],
        Field(description="Optional terrain override ('satellite', 'dark_slate', 'esri_ocean', 'blueprint_cyan', 'atlas_relief', 'warm_editorial')."),
    ] = None,
    lang: Annotated[
        Literal["en", "ar"],
        Field(description="Map label language: 'en' (English) or 'ar' (Arabic RTL)."),
    ] = "en",
) -> str:
    """Render a FREE watermarked single-frame PNG or 4-terrain 2x2 style comparison sheet for a preset scene.

    Use this before `render_map_preset` to inspect framing and compare 4 distinct map terrains side-by-side at zero cost.
    Do not use this to inspect multiple timestamps of a custom Director timeline — use `preview_storyboard` for that.
    Side effects: triggers a temporary preview render on the remote GPU (~5-15s) and returns a JSON payload with `download_url`; no USDC is charged.
    """
    body = {
        "preset": preset,
        "params": params or {"countries": ["France", "Germany"], "year": "2026"},
        "multi_style": multi_style,
        "theme": theme,
        "brand_seed": brand_seed,
        "terrain": terrain,
        "lang": lang,
        "wait": True,
    }
    return json.dumps(_request("POST", "/v1/preview", payload=body), indent=2)


@mcp.tool(annotations=_READ_ONLY_ANNOTATIONS)
def preview_storyboard(
    scene: Annotated[
        Dict[str, Any],
        Field(description="Complete Pro Director `scene` JSON object matching `get_director_spec()` (`meta`, `camera`, optional `glowing`, `extensions`, `lifted_countries`, `png_items`)."),
    ],
    timestamps: Annotated[
        Optional[List[float]],
        Field(description="List of 2 to 4 timeline timestamps in seconds (e.g., [0.5, 2.0, 3.5, 5.0]) to render into a 2x2 verification grid."),
    ] = None,
    theme: Annotated[
        str,
        Field(description="Visual theme ID (e.g., 'satellite_broadcast', 'dark_tactical', 'atlas_relief_doc', 'esri_commercial')."),
    ] = "satellite_broadcast",
    brand_seed: Annotated[
        Optional[str],
        Field(description="Optional brand seed string or 'random' for deterministic custom palette & grading."),
    ] = None,
    terrain: Annotated[
        Optional[str],
        Field(description="Optional terrain override ('satellite', 'dark_slate', 'esri_ocean', 'blueprint_cyan', 'atlas_relief', 'warm_editorial')."),
    ] = None,
    aspect: Annotated[
        Optional[Literal["16:9", "9:16", "1:1"]],
        Field(description="Optional output aspect ratio override ('16:9', '9:16', or '1:1')."),
    ] = None,
    lang: Annotated[
        Literal["en", "ar"],
        Field(description="Map label language: 'en' (English) or 'ar' (Arabic RTL)."),
    ] = "en",
) -> str:
    """Render a FREE 2x2 Director Storyboard PNG across 2-4 timestamps of a custom `scene` JSON before paying.

    Use this after drafting a custom scene with `get_director_spec()` to verify timing, camera framing, annexations,
    shatter effects, and unit positions before calling `render_director_scene`. Do not use this for simple presets — use
    `preview_map_styles` instead. Returns JSON with the watermarked storyboard PNG `download_url`; takes ~8s and charges $0.
    """
    body = {
        "preset": "custom",
        "params": {"scene": scene, "aspect": aspect},
        "multi_style": False,
        "timestamps": timestamps or [0.5, 2.0, 3.5, 5.0],
        "theme": theme,
        "brand_seed": brand_seed,
        "terrain": terrain,
        "lang": lang,
        "wait": True,
    }
    return json.dumps(_request("POST", "/v1/preview", payload=body), indent=2)


@mcp.tool(annotations=_PAID_RENDER_ANNOTATIONS)
def render_map_preset(
    preset: Annotated[
        Literal["spotlight", "true-size", "border-morph", "shatter", "route-operation"],
        Field(description="Preset template to render: 'spotlight', 'true-size', 'border-morph', 'shatter', or 'route-operation'."),
    ],
    params: Annotated[
        Dict[str, Any],
        Field(description="Preset arguments dictionary (e.g., {'countries': ['France', 'Germany'], 'year': '2026'} for spotlight, or {'source_country': 'Greenland', 'target_country': 'Germany'} for true-size)."),
    ],
    theme: Annotated[
        str,
        Field(description="Visual theme ID (default 'satellite_broadcast'; call `list_map_catalog` for all 8 themes)."),
    ] = "satellite_broadcast",
    brand_seed: Annotated[
        Optional[str],
        Field(description="Optional brand seed string or 'random' for a repeatable non-generic palette and color grade."),
    ] = None,
    terrain: Annotated[
        Optional[str],
        Field(description="Optional terrain override ('satellite', 'dark_slate', 'esri_ocean', 'blueprint_cyan', 'atlas_relief', 'warm_editorial')."),
    ] = None,
    fill_style: Annotated[
        Optional[Literal["outline_wash", "solid", "risograph", "crosshatch", "cardstock"]],
        Field(description="Optional country polygon fill texture override."),
    ] = None,
    surface_texture: Annotated[
        Optional[Literal["none", "subtle_grain", "paper_tooth", "grid_tactical"]],
        Field(description="Optional map surface texture overlay."),
    ] = None,
    aspect: Annotated[
        Literal["16:9", "9:16", "1:1"],
        Field(description="Video aspect ratio: '16:9' (1920x1080), '9:16' (1080x1920), or '1:1' (1080x1080)."),
    ] = "16:9",
    lang: Annotated[
        Literal["en", "ar"],
        Field(description="Map label language: 'en' (English) or 'ar' (Arabic RTL)."),
    ] = "en",
    duration: Annotated[
        float,
        Field(description="Clip duration in seconds, between 2.0 and 15.0."),
    ] = 6.0,
    fps: Annotated[
        Literal[24, 30],
        Field(description="Output frame rate: 24 or 30 fps."),
    ] = 30,
    payment_header: Annotated[
        Optional[str],
        Field(description="Signed x402 Base Mainnet USDC payment header (`X-PAYMENT` / `PAYMENT-SIGNATURE`). Omit on the first call to receive the HTTP 402 payment challenge."),
    ] = None,
) -> str:
    """Render a clean, watermark-free 1080p animated map MP4 from a structured preset (paid via x402 Base USDC).

    Use this for quick standard scenes (`spotlight`, `true-size`, `border-morph`, `shatter`, `route-operation`) after
    checking `preview_map_styles`. Do not use this if you need custom multi-stage timelines, SDF annexations, or naval/tank
    combat — use `render_director_scene` instead. Side effects: unpaid calls return HTTP 402 ($0.35 USDC on Base Mainnet);
    paid calls render an MP4 on the GPU (~10-20s) and return `download_url`. Returns HTTP 503 before charging if the GPU is offline.
    """
    slug_map = {
        "spotlight": "/v1/presets/spotlight",
        "true_size": "/v1/presets/true-size",
        "true-size": "/v1/presets/true-size",
        "border_morph": "/v1/presets/border-morph",
        "border-morph": "/v1/presets/border-morph",
        "shatter": "/v1/presets/shatter",
        "route_operation": "/v1/presets/route-operation",
        "route-operation": "/v1/presets/route-operation",
    }
    path = slug_map.get(preset.strip().lower())
    if not path:
        return json.dumps({"error": f"Unknown preset '{preset}'. Use one of: {', '.join(slug_map.keys())}"})

    body = dict(params)
    body.update(
        {
            "theme": theme,
            "brand_seed": brand_seed,
            "terrain": terrain,
            "fill_style": fill_style,
            "surface_texture": surface_texture,
            "aspect": aspect,
            "lang": lang,
            "duration": duration,
            "fps": fps,
            "wait": True,
        }
    )
    return json.dumps(_request("POST", path, payload=body, payment_header=payment_header), indent=2)


@mcp.tool(annotations=_PAID_RENDER_ANNOTATIONS)
def render_director_scene(
    scene: Annotated[
        Dict[str, Any],
        Field(description="Full Pro Director `scene` JSON object following `get_director_spec()` (`meta`, `camera`, `glowing`, `extensions`, `lifted_countries`, `arrows`, `cities`, `showing_cities`, `png_items`)."),
    ],
    theme: Annotated[
        str,
        Field(description="Visual theme ID (default 'satellite_broadcast'; e.g., 'dark_tactical', 'atlas_relief_doc', 'esri_commercial')."),
    ] = "satellite_broadcast",
    brand_seed: Annotated[
        Optional[str],
        Field(description="Optional brand seed string or 'random' for deterministic custom palette, grain, and grading."),
    ] = None,
    terrain: Annotated[
        Optional[str],
        Field(description="Optional terrain override ('satellite', 'dark_slate', 'esri_ocean', 'blueprint_cyan', 'atlas_relief', 'warm_editorial')."),
    ] = None,
    aspect: Annotated[
        Literal["16:9", "9:16", "1:1"],
        Field(description="Output video aspect ratio ('16:9', '9:16', or '1:1')."),
    ] = "16:9",
    lang: Annotated[
        Literal["en", "ar"],
        Field(description="Map label language: 'en' (English) or 'ar' (Arabic RTL)."),
    ] = "en",
    fps: Annotated[
        Literal[24, 30],
        Field(description="Output frame rate: 24 or 30 fps."),
    ] = 30,
    payment_header: Annotated[
        Optional[str],
        Field(description="Signed x402 Base Mainnet USDC payment header (`X-PAYMENT` / `PAYMENT-SIGNATURE`). Omit on the first call to receive the HTTP 402 payment challenge."),
    ] = None,
) -> str:
    """Render a full Pro Director custom timeline MP4 (3D globe, annexations, shatter, naval/tank/plane combat) via x402 Base USDC.

    Use this when you need multi-stage choreography that exceeds the 5 presets, ideally after validating the timeline with
    `get_director_spec()` and `preview_storyboard()`. Do not use this for simple highlights or single-country drags — use
    `render_map_preset` instead ($0.35 vs $0.45). Side effects: unpaid calls return HTTP 402 ($0.45 USDC on Base Mainnet);
    paid calls render a 1080p MP4 on the GPU (~10-25s) and return `download_url`. Returns HTTP 503 before charging if the GPU is offline.
    """
    body = {
        "scene": scene,
        "theme": theme,
        "brand_seed": brand_seed,
        "terrain": terrain,
        "aspect": aspect,
        "lang": lang,
        "fps": fps,
        "wait": True,
    }
    return json.dumps(_request("POST", "/v1/render/scene", payload=body, payment_header=payment_header), indent=2)


if __name__ == "__main__":
    mcp.run()
