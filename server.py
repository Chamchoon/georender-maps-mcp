"""Open-source MCP Server for GeoRender (Agent-Native Map Video Engine).

Connects Claude Desktop, Claude Code, Cursor, OpenClaw, or any MCP-compatible
AI agent to the GeoRender FastAPI / x402 server.

Environment variables:
  GEORENDER_BASE_URL   Base URL of your GeoRender server (default: http://127.0.0.1:8787)
  X402_PAYMENT_HEADER  Optional pre-signed x402 payment header (for autonomous agents)
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional

import httpx

try:
    from mcp.server.mcpserver import MCPServer as _MCPServer  # mcp 2.x
except ImportError:
    from mcp.server.fastmcp import FastMCP as _MCPServer  # mcp 1.x

BASE_URL = os.getenv("GEORENDER_BASE_URL", "https://bots-server.tailde527d.ts.net").rstrip("/")

mcp = _MCPServer(
    "georender-maps",
    instructions=(
        "Render studio-grade 1080p 30fps animated geopolitical, news, commercial logistics, "
        "and historical (1493-2026) map MP4 videos across 6 distinct terrains (Real Satellite default, "
        "Midnight Dark Tactical, Clean Commercial Ocean, Blueprint Radar, Atlas Relief, Warm Editorial). "
        "Always call list_map_catalog or search_era_countries first, then preview_map_styles (FREE) "
        "before calling a paid render endpoint."
    ),
)


def _request(method: str, path: str, payload: Optional[Dict[str, Any]] = None, payment_header: Optional[str] = None) -> Dict[str, Any]:
    headers: Dict[str, str] = {"Accept": "application/json"}
    sig = payment_header or os.getenv("X402_PAYMENT_HEADER", "").strip()
    if sig:
        headers["X-PAYMENT"] = sig
        headers["PAYMENT-SIGNATURE"] = sig

    with httpx.Client(timeout=110.0) as client:
        resp = client.request(method, f"{BASE_URL}{path}", json=payload, headers=headers)
        if resp.status_code == 402:
            # Return structured HTTP 402 x402 challenge cleanly so agent wallets can sign and retry
            try:
                challenge = resp.json()
            except Exception:
                challenge = {"raw": resp.text}
            return {
                "payment_required": True,
                "status_code": 402,
                "x402_challenge": challenge,
                "headers": {k: v for k, v in resp.headers.items() if "payment" in k.lower() or "402" in k.lower()},
                "hint": "Sign the x402 Base USDC payment authorization and retry with payment_header set.",
            }
        resp.raise_for_status()
        return resp.json()


@mcp.tool()
def get_director_spec() -> str:
    """Fetch the complete Pro Director JSON specification (camera/globe, multi-year borders, SDF annexations, country lift/slice/shatter, terrain-routed ships/tanks/paratroopers, shapes, and brand Visual DNA)."""
    with httpx.Client(timeout=20.0) as client:
        resp = client.get(f"{BASE_URL}/v1/director-spec")
        resp.raise_for_status()
        return resp.text


@mcp.tool()
def list_map_catalog() -> str:
    """List all supported historical/modern eras (1493-2026), 6 terrains, 8 visual themes, animated rigs, and presets."""
    return json.dumps(_request("GET", "/v1/catalog"), indent=2)


@mcp.tool()
def search_era_countries(year: str = "2026", query: str = "") -> str:
    """Search exact country/empire names and capital coordinates for a historical or modern year (e.g., 1914, 1936, 2026)."""
    q = f"?q={query}" if query else ""
    return json.dumps(_request("GET", f"/v1/years/{year}/countries{q}"), indent=2)


@mcp.tool()
def preview_map_styles(
    preset: str = "spotlight",
    params: Optional[Dict[str, Any]] = None,
    multi_style: bool = True,
    theme: str = "satellite_broadcast",
    brand_seed: Optional[str] = None,
    terrain: Optional[str] = None,
    lang: str = "en",
) -> str:
    """Generate a FREE watermarked preview PNG (or 4-terrain 2x2 style confidence sheet when multi_style=True)."""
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


@mcp.tool()
def preview_storyboard(
    scene: Dict[str, Any],
    timestamps: Optional[list[float]] = None,
    theme: str = "satellite_broadcast",
    brand_seed: Optional[str] = None,
    terrain: Optional[str] = None,
    aspect: Optional[str] = None,
    lang: str = "en",
) -> str:
    """Render a FREE 2x2 Director Storyboard preview across 2-4 timestamps (e.g. [0.5, 2.2, 3.8, 5.2]) to verify complex choreography before paying for MP4 render."""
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


@mcp.tool()
def render_map_preset(
    preset: str,
    params: Dict[str, Any],
    theme: str = "satellite_broadcast",
    brand_seed: Optional[str] = None,
    terrain: Optional[str] = None,
    fill_style: Optional[str] = None,
    surface_texture: Optional[str] = None,
    aspect: str = "16:9",
    lang: str = "en",
    duration: float = 6.0,
    fps: int = 30,
    payment_header: Optional[str] = None,
) -> str:
    """Render a paid 1080p 30fps animated map MP4 via x402 Base USDC.

    preset must be one of: spotlight, true-size, border-morph, shatter, route-operation.
    Pass brand_seed='your-brand' (or 'random') for a unique anti-generic color palette & texture.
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


@mcp.tool()
def render_director_scene(
    scene: Dict[str, Any],
    theme: str = "satellite_broadcast",
    brand_seed: Optional[str] = None,
    terrain: Optional[str] = None,
    aspect: str = "16:9",
    lang: str = "en",
    fps: int = 30,
    payment_header: Optional[str] = None,
) -> str:
    """Full Pro Director Mode: render a custom map timeline JSON (annexations, lifted/sliced countries, rigs, HTTPS PNG logos, shapes, motion layers)."""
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
