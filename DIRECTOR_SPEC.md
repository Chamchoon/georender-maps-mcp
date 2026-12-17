# GeoRender — Full Pro Director JSON Specification (`POST /v1/render/scene`)

GeoRender is an OpenGL GPU-accelerated broadcast, news, commercial, and historical cartographic video engine (30fps MP4, `16:9` / `9:16` / `1:1`, English & Arabic RTL).

Unlike generative video models (which hallucinate borders and text), GeoRender renders **100% deterministic borders across 10 eras (`1493, 1516, 1785, 1789, 1914, 1936, 1940, 1950, 2010, 2026`)**, real 16K/8K terrains, physics-driven country lifts/slices/shatters, SDF territorial annexations, strait-routed animated ships/tanks/aircraft/factories with combat VFX, native tactical vector shapes, HTTPS logo/photo overlays, and embedded 2D motion layers.

---

## 1. Visual Identity (Anti-Generic Brand Control)
Pass these top-level request fields alongside `scene`:
- **`theme`**: `satellite_broadcast` *(default)* | `dark_tactical` | `esri_commercial` | `blueprint_defense` | `atlas_relief_doc` | `topo_editorial` | `satellite_noir` | `satellite_corporate` | `auto`
- **`terrain`** *(optional override)*: `satellite` | `dark_slate` | `esri_ocean` | `blueprint_cyan` | `atlas_relief` | `warm_editorial`
- **`brand_seed`**: Any string (e.g. `"my-news-channel"`) or `"random"` — deterministically shifts palette hues, fill styles, and grading so every brand has a distinct signature look.
- **`fill_style`** *(per glowing item or request default)*: `outline_wash` | `solid` | `risograph` | `crosshatch` | `cardstock`
- **`surface_texture`**: `none` | `subtle_grain` | `paper_tooth` | `grid_tactical`

---

## 2. Core `scene` JSON Skeleton
```json
{
  "meta": { "duration": 7.0, "map_year": "1914", "resolution": [1920, 1080] },
  "camera": [ ... ],
  "glowing": [ ... ],
  "extensions": [ ... ],
  "lifted_countries": [ ... ],
  "arrows": [ ... ],
  "cities": [ ... ],
  "showing_cities": [],
  "png_items": [ ... ]
}
```
- **Duration cap:** `2.0` to `15.0` seconds.
- **Exact entity names:** Call `GET /v1/years/{year}/countries?q=...` (common aliases like `"Germany"` in `1914` auto-resolve to `"German Reich"`).

---

## 3. Camera, 3D Globe & Multi-Year Border Redraws (`camera`)
```json
"camera": [
  { "time": 0.0, "lat": 48.5, "lng": 12.0, "zoom": 3.5, "bearing": 0.0, "pitch": 0.0, "projection": "globe", "draw_borders": true },
  { "time": 3.0, "lat": 51.0, "lng": 14.0, "zoom": 4.6, "bearing": -5.0, "pitch": 14.0, "projection": "flat", "draw_borders": true, "map_year": "1936", "year_transition_duration": 1.5 },
  { "time": 7.0, "lat": 50.5, "lng": 16.0, "zoom": 5.0, "bearing": -2.0, "pitch": 16.0, "draw_borders": true }
]
```
- **`projection`**: `"flat"` or `"globe"` (smooth 3D globe dive into flat map!).
- **`map_year` on a later keyframe**: Computes a spatial diff — unchanged coastlines stay rock-solid while removed borders retract and new borders sketch live over `year_transition_duration` seconds.

---

## 4. Sequenced Country Highlights (`glowing`)
```json
{
  "country": "German Reich",
  "color": "#E63946",
  "glowing_effect": "pop_out",
  "fill_style": "outline_wash",
  "start_time": 0.3,
  "duration": 6.7,
  "anim_speed": 1.2,
  "glide": 1.0,
  "add_country_name": false
}
```
- **`glowing_effect`**: `"pop_out"` | `"expansion"` (organic ink-wash blot soak) | `"shake_pop"`.
- **Rule:** Keep `add_country_name: false` on dark/satellite terrains unless labels are explicitly needed.

---

## 5. Dynamic Territorial Annexations / Expansions (`extensions`)
Performs smooth cosine-eased SDF frontline sweeps (land frontiers OR naval beachheads), subtracting conquered territory from the defender and merging it into the attacker.
- **Directorial Rule:** Both `attacker` and `defender` MUST already be in `glowing` and settled (`start_time + 1.0 <= annexation_start`).
- **Two-Keyframe State Pattern:** First keyframe at `T_start` has `"shapes": []`; second keyframe at `T_end` supplies the polygon `waypoints` (`[[lat, lng], ...]`).
```json
"extensions": [
  { "time": 2.0, "shapes": [] },
  {
    "time": 4.5,
    "shapes": [
      {
        "id": "annex-01",
        "attacker": "German Reich",
        "defender": "France",
        "color": "#E63946",
        "glide": 1.0,
        "waypoints": [[49.76, 5.09], [49.46, 4.65], [48.88, 2.58], [49.14, 5.03], [49.55, 5.76]]
      }
    ]
  }
]
```

---

## 6. Physics-Grade Country Lift, True-Size Drag, Slicing & Voronoi Shatter (`lifted_countries`)
Detaches any country (or island `part_index` / cut half `slice_lines`), carves real ocean water underneath (`water_mode: "replace"`), and moves/rotates/curls/stretches/drops/shatters it:
```json
{
  "id": "lift_1",
  "country": "Greenland",
  "start_time": 0.6,
  "duration": 5.4,
  "lift_duration": 0.5,
  "exit_mode": "none",
  "water_mode": "replace",
  "shore_shadow": true,
  "persist_water": true,
  "appearance": "map",
  "border_color": "#FFFFFF",
  "border_width": 2.0,
  "paper_rim": false,
  "shadow_intensity": 0.55,
  "preserve_true_size": true,
  "shatter_pieces": 36,
  "shatter_spread": 1.2,
  "shatter_spin": 1.1,
  "keyframes": [
    { "time": 0.6, "lat": 72.0, "lng": -42.0, "rotation": 0.0, "scale": 1.0, "elevation": 0.0, "opacity": 1.0, "shatter": 0.0 },
    { "time": 3.5, "lat": 51.0, "lng": 10.0, "rotation": -10.0, "scale": 1.0, "bend": 0.15, "curl": 0.2, "elevation": 1.0, "opacity": 1.0, "shatter": 0.0 }
  ]
}
```
- **True-Size Comparison:** `"preserve_true_size": true` + `"appearance": "map"` carries live satellite terrain pixels at true Mercator-compensated geographic area!
- **Voronoi Empire Shatter:** Set `"exit_mode": "shatter"` (or animate keyframe `"shatter": 0.0 -> 1.0`) with `"shatter_pieces": 32`.
- **Country Partition / Slicing:** Add `"slice_lines": [[[lat1, lng1], [lat2, lng2]]]` and `"slice_index": 0` (and a second item with `"slice_index": 1`) to pull two halves apart!

---

## 7. Animated Units, Naval Battles, Commercial Logistics, Shapes & Logos (`png_items`)

### A. Terrain-Routed Top-Down Animated Units (`type: "animated_object"`)
Whitelisted top-down `object_id`s:
- **Water (`terrain: "water"`):** `topdown_cargo_ship` *(commercial container vessel)*, `topdown_destroyer`, `topdown_british_destroyer`, `topdown_sail_frigate` (all emit real V-chevron wakes & funnel smoke)
- **Land (`terrain: "land"`):** `topdown_tiger_tank`, `topdown_sherman_tank` *(distance-synced treads, track marks, independent turret aiming)*, `topdown_steam_train` *(multi-cart rail convoy)*
- **Air (`terrain: "air"`):** `topdown_plane` *(swept-wing commercial/tactical jet)*

**Directorial Rules for Cinema-Grade Polish:**
- **Smooth Entrance Rule (Mandatory):** Always fade assets in (`"effect": "fade_in"`, `"effect_duration": 0.45`) — never hard-spawn objects. (The sanitizer also enforces a 0.45s `fade_in` automatically when omitted.)
- **Natural Vehicle Motion:** Give tanks/ships 3–5 gently curved waypoints (with a short `hold` before firing) rather than a stiff 2-point straight line.
- **Seamless Territorial Annexations (`extensions`):** Overlap the attacker-facing edge of your polygon deep inside the attacker's existing borders; the GPU engine automatically masks the old internal seam and draws only the new advancing frontier.
- **Procedural City Network (`showing_cities`):** Add `{"start_time": 0.5, "duration": 5.5, "reveal_duration": 1.2}` to `"showing_cities"` whenever `zoom >= 3.2` to reveal a crisp Hearts-of-Iron-IV style city network automatically (supports `lang`: `"en"` and `"ar"` RTL).

Set `"auto_route": true`, `"stable_speed": true`, `"auto_heading": true` so ships automatically thread narrow straits (Gibraltar, Suez, Bosporus) and land units never cross ocean water!

**Combat & Cinematic Actions on Keyframes:**
- `"animation": "fire"` with `"target_lat"`, `"target_lng"`, `"flight_duration": 0.4` (naval broadside / tank cannon fire!)
- `"animation": "hit"` (impact burst on receiving unit!)
- `"action"`: `"paratroopers"` | `"fire"` | `"fire_ship"` | `"destroy"` | `"destroy_small"` | `"fire_continuous"` | `"none"`

```json
{
  "type": "animated_object",
  "object_id": "topdown_sail_frigate",
  "name": "HMS Vanguard",
  "active_animation": "move",
  "terrain": "water",
  "auto_route": true,
  "stable_speed": true,
  "auto_heading": true,
  "keyframes": [
    { "time": 0.0, "lat": 50.14, "lng": -2.75, "width": 120, "lock_rot": true, "lock_zoom": true, "auto_rotate": true, "base_zoom": 6.8, "animation": "move" },
    { "time": 2.1, "lat": 50.32, "lng": -1.95, "width": 120, "lock_rot": true, "lock_zoom": true, "auto_rotate": true, "base_zoom": 6.8, "animation": "fire", "target_lat": 50.10, "target_lng": -1.35, "flight_duration": 0.40 },
    { "time": 5.5, "lat": 50.20, "lng": -0.60, "width": 120, "lock_rot": true, "lock_zoom": true, "auto_rotate": true, "base_zoom": 6.8, "animation": "move" }
  ]
}
```

### B. Native Vector Shapes (`type: "shape"`)
`"shape_type"`: `"ellipse"` | `"rectangle"` | `"x"` | `"arrow"`, with `"color"`, `"filled": false/true`, `"fill_opacity"`, `"stroke_width"`, `"effect_duration"`, `"imperfection"` (subtle hand-drawn wobble), positioned via `keyframes` (`lat`, `lng`, `width`, `height`, `time`).

### C. Brand Logos, Photos & Vox Dossier Cards (`type: "image"`)
Provide a public HTTPS PNG/JPG via `"image_url": "https://..."` (max 6 MB). Add `"effect": "vox_entrance"`, `"vox_year": 1939`, `"vox_title": "..."` for an animated Cold War evidence dossier card!

### D. Arrows (`arrows`) & Sonar City Beacons (`cities`)
- **`arrows`**: `waypoints: [[lat, lng], ...]`, `color`, `thickness`, `start_time`, `duration`, `anim_speed`, `pointer: "arrow"`, `line_style: "solid" | "dashed"`, `lock_zoom: true`.
- **`cities`**: `name`, `lat`, `lng`, `color`, `scale`, `start_time`, `duration` (emits expanding radar/sonar ripples!).

---

## 8. Recommended 3-Step Agent Verification Loop (Zero Wasted Money)
1. **Discover (FREE):** `GET /v1/years/{year}/countries` & `GET /v1/catalog`.
2. **Storyboard Check (FREE):** Call `POST /v1/preview` with `preset: "custom"`, `params: {"scene": <your_scene>}`, `multi_style: false`, and `timestamps: [0.5, 2.2, 3.8, 5.2]` to visually inspect 4 moments across your timeline in ONE PNG!
3. **Final Render (PAID via `x402` Base USDC):** Call `POST /v1/render/scene` with the verified JSON → receive 1080p 30fps MP4 URL in ~10 seconds.
