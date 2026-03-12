import colorsys
import io
import json
import math
import zipfile
from typing import Optional, List
from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI(title="PowerBI Studio", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# ─────────────────────────────────────────────────────────────────────────────
# Color generation helpers
# ─────────────────────────────────────────────────────────────────────────────

def hex_to_hsl(hex_color: str) -> tuple:
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s * 100, l * 100


def hsl_to_hex(h: float, s: float, l: float) -> str:
    h_norm = (h % 360) / 360.0
    s_norm = max(0.0, min(1.0, s / 100.0))
    l_norm = max(0.0, min(1.0, l / 100.0))
    r, g, b = colorsys.hls_to_rgb(h_norm, l_norm, s_norm)
    return "#{:02x}{:02x}{:02x}".format(
        int(round(r * 255)),
        int(round(g * 255)),
        int(round(b * 255)),
    )


def generate_palette(base_color: str, mode: str = "analogous") -> List[str]:
    h, s, l = hex_to_hsl(base_color)
    colors = []

    if mode == "analogous":
        offsets = [0, 30, -30, 60, -60, 90, 120, 150]
        lightness_vars = [l, l - 5, l + 5, l - 10, l + 10, l - 15, l + 15, l - 20]
        for i, offset in enumerate(offsets):
            new_l = max(20, min(80, lightness_vars[i]))
            colors.append(hsl_to_hex(h + offset, s, new_l))

    elif mode == "triadic":
        bases = [h, h + 120, h + 240]
        for i, base_h in enumerate(bases):
            for j in range(3):
                new_l = max(20, min(80, l + (j - 1) * 12))
                colors.append(hsl_to_hex(base_h + j * 8, s, new_l))
        colors = colors[:8]

    elif mode == "complementary":
        comp = h + 180
        bases = [h, comp]
        for i, base_h in enumerate(bases):
            for j in range(4):
                new_l = max(20, min(80, l + (j - 1.5) * 10))
                new_s = max(40, min(100, s + (j - 1.5) * 5))
                colors.append(hsl_to_hex(base_h + j * 5, new_s, new_l))

    elif mode == "monochromatic":
        lightness_steps = [20, 30, 40, 50, 60, 70, 35, 55]
        sat_steps = [s, s - 10, s - 20, s + 10, s - 15, s + 5, s + 15, s - 5]
        for i in range(8):
            new_l = max(15, min(85, lightness_steps[i]))
            new_s = max(20, min(100, sat_steps[i]))
            colors.append(hsl_to_hex(h, new_s, new_l))

    return colors[:8]


def build_theme_json(config: dict) -> dict:
    name = config.get("name", "Prism Theme")
    data_colors = config.get("dataColors", ["#118DFF", "#12239E", "#E66C37", "#6B007B", "#E044A7", "#744EC2", "#D9B300", "#D64550"])
    background = config.get("background", "#FFFFFF")
    foreground = config.get("foreground", "#252423")
    table_accent = config.get("tableAccent", "#118DFF")
    good = config.get("good", "#1AAB40")
    bad = config.get("bad", "#9E2E2E")
    neutral = config.get("neutral", "#8C8C8C")
    maximum = config.get("maximum", "#118DFF")
    minimum = config.get("minimum", "#E81123")
    center = config.get("center", "#D9B300")
    null_color = config.get("null", "#404040")
    font_face = config.get("fontFace", "Segoe UI")
    title_size = config.get("titleSize", 14)
    body_size = config.get("bodySize", 10)
    canvas_bg = config.get("canvasBackground", background)
    show_borders = config.get("showBorders", False)
    show_shadows = config.get("showShadows", True)
    corner_radius = config.get("cornerRadius", 0)
    inner_padding = config.get("innerPadding", 8)
    tbl_header = config.get("tblHeaderColor", table_accent)
    alt_row = config.get("altRowColor", canvas_bg)
    grid_line = config.get("gridLineColor", "#e0e0e0")

    return {
        "name": name,
        "dataColors": data_colors,
        "good": good,
        "bad": bad,
        "neutral": neutral,
        "maximum": maximum,
        "center": center,
        "minimum": minimum,
        "null": null_color,
        "background": background,
        "foreground": foreground,
        "tableAccent": table_accent,
        "visualStyles": {
            "*": {
                "*": {
                    "background": [{"color": {"solid": {"color": canvas_bg}}}],
                    "border": [{"show": show_borders}],
                    "dropShadow": [{"show": show_shadows}],
                    "padding": [{"top": inner_padding, "right": inner_padding, "bottom": inner_padding, "left": inner_padding}]
                }
            },
            "card": {
                "*": {
                    "background": [{"color": {"solid": {"color": canvas_bg}}}],
                    "dataLabels": [{"color": {"solid": {"color": foreground}}, "fontSize": title_size + 18, "fontFamily": font_face}],
                    "categoryLabel": [{"color": {"solid": {"color": foreground}}, "fontSize": body_size, "fontFamily": font_face}]
                }
            },
            "barChart": {
                "*": {
                    "background": [{"color": {"solid": {"color": canvas_bg}}}],
                    "valueAxis": [{"gridlineColor": {"solid": {"color": grid_line}}}]
                }
            },
            "columnChart": {
                "*": {
                    "background": [{"color": {"solid": {"color": canvas_bg}}}]
                }
            },
            "lineChart": {
                "*": {
                    "background": [{"color": {"solid": {"color": canvas_bg}}}],
                    "lineWidth": [3]
                }
            },
            "donutChart": {
                "*": {
                    "background": [{"color": {"solid": {"color": canvas_bg}}}]
                }
            },
            "tableEx": {
                "*": {
                    "background": [{"color": {"solid": {"color": canvas_bg}}}],
                    "grid": [{"gridColor": {"solid": {"color": grid_line}}, "outlineColor": {"solid": {"color": tbl_header}}}],
                    "columnHeaders": [{"backColor": {"solid": {"color": tbl_header}}}],
                    "values": [{"backColor": {"solid": {"color": canvas_bg}}, "altBackColor": {"solid": {"color": alt_row}}}]
                }
            }
        },
        "textClasses": {
            "callout": {"fontSize": 45, "fontFace": font_face, "color": foreground},
            "title": {"fontSize": title_size, "fontFace": font_face, "color": foreground},
            "header": {"fontSize": title_size - 2, "fontFace": "Segoe UI", "color": foreground},
            "label": {"fontSize": body_size, "fontFace": "Segoe UI", "color": foreground}
        }
    }


# ─────────────────────────────────────────────────────────────────────────────
# Preset themes
# ─────────────────────────────────────────────────────────────────────────────

PRESET_THEMES = {
    "neon-pulse": {
        "id": "neon-pulse",
        "name": "Neon Pulse",
        "description": "Electric cyan & magenta on deep dark",
        "dataColors": ["#06b6d4", "#e879f9", "#22d3ee", "#c026d3", "#67e8f9", "#a21caf", "#0891b2", "#86efac"],
        "background": "#0a0a14",
        "foreground": "#e2e8f0",
        "canvasBackground": "#0f0f1e",
        "tableAccent": "#06b6d4",
        "good": "#06d6a0",
        "bad": "#ef4444",
        "neutral": "#64748b",
        "maximum": "#06b6d4",
        "minimum": "#e879f9",
        "center": "#fbbf24",
        "fontFace": "Segoe UI",
        "titleSize": 14,
        "bodySize": 10
    },
    "midnight": {
        "id": "midnight",
        "name": "Midnight",
        "description": "Deep navy blues, refined and elegant",
        "dataColors": ["#60a5fa", "#3b82f6", "#93c5fd", "#2563eb", "#bfdbfe", "#1d4ed8", "#dbeafe", "#1e40af"],
        "background": "#0f172a",
        "foreground": "#e2e8f0",
        "canvasBackground": "#1e293b",
        "tableAccent": "#60a5fa",
        "good": "#34d399",
        "bad": "#f87171",
        "neutral": "#94a3b8",
        "maximum": "#60a5fa",
        "minimum": "#f87171",
        "center": "#fbbf24",
        "fontFace": "Segoe UI",
        "titleSize": 14,
        "bodySize": 10
    },
    "aurora": {
        "id": "aurora",
        "name": "Aurora",
        "description": "Purple & teal, cosmic northern lights",
        "dataColors": ["#8b5cf6", "#14b8a6", "#a78bfa", "#2dd4bf", "#c4b5fd", "#0d9488", "#7c3aed", "#5eead4"],
        "background": "#0c0a1e",
        "foreground": "#f1f0ff",
        "canvasBackground": "#150f2e",
        "tableAccent": "#8b5cf6",
        "good": "#14b8a6",
        "bad": "#f43f5e",
        "neutral": "#6b7280",
        "maximum": "#8b5cf6",
        "minimum": "#f43f5e",
        "center": "#fbbf24",
        "fontFace": "Segoe UI",
        "titleSize": 14,
        "bodySize": 10
    },
    "obsidian": {
        "id": "obsidian",
        "name": "Obsidian",
        "description": "Pure black with gold accents, luxurious",
        "dataColors": ["#f59e0b", "#fbbf24", "#d97706", "#fcd34d", "#b45309", "#fde68a", "#92400e", "#fef3c7"],
        "background": "#050505",
        "foreground": "#fef3c7",
        "canvasBackground": "#0a0a0a",
        "tableAccent": "#f59e0b",
        "good": "#10b981",
        "bad": "#dc2626",
        "neutral": "#6b7280",
        "maximum": "#f59e0b",
        "minimum": "#dc2626",
        "center": "#d97706",
        "fontFace": "Segoe UI",
        "titleSize": 14,
        "bodySize": 10
    },
    "arctic": {
        "id": "arctic",
        "name": "Arctic",
        "description": "Crisp white & cold blues, clean clarity",
        "dataColors": ["#0ea5e9", "#0284c7", "#38bdf8", "#0369a1", "#7dd3fc", "#075985", "#bae6fd", "#0c4a6e"],
        "background": "#f8fafc",
        "foreground": "#0f172a",
        "canvasBackground": "#ffffff",
        "tableAccent": "#0ea5e9",
        "good": "#059669",
        "bad": "#dc2626",
        "neutral": "#64748b",
        "maximum": "#0ea5e9",
        "minimum": "#dc2626",
        "center": "#d97706",
        "fontFace": "Segoe UI",
        "titleSize": 14,
        "bodySize": 10
    },
    "ember": {
        "id": "ember",
        "name": "Ember",
        "description": "Orange & red, hot volcanic energy",
        "dataColors": ["#f97316", "#ef4444", "#fb923c", "#dc2626", "#fdba74", "#b91c1c", "#fed7aa", "#991b1b"],
        "background": "#0c0700",
        "foreground": "#fff7ed",
        "canvasBackground": "#150e00",
        "tableAccent": "#f97316",
        "good": "#22c55e",
        "bad": "#ef4444",
        "neutral": "#78716c",
        "maximum": "#f97316",
        "minimum": "#dc2626",
        "center": "#fbbf24",
        "fontFace": "Segoe UI",
        "titleSize": 14,
        "bodySize": 10
    },
    "forest": {
        "id": "forest",
        "name": "Forest",
        "description": "Lush greens & emeralds, nature-inspired",
        "dataColors": ["#22c55e", "#10b981", "#4ade80", "#059669", "#86efac", "#047857", "#bbf7d0", "#065f46"],
        "background": "#031a0a",
        "foreground": "#f0fdf4",
        "canvasBackground": "#052e16",
        "tableAccent": "#22c55e",
        "good": "#22c55e",
        "bad": "#ef4444",
        "neutral": "#6b7280",
        "maximum": "#22c55e",
        "minimum": "#ef4444",
        "center": "#fbbf24",
        "fontFace": "Segoe UI",
        "titleSize": 14,
        "bodySize": 10
    },
    "corporate": {
        "id": "corporate",
        "name": "Corporate",
        "description": "Microsoft blue, clean and professional",
        "dataColors": ["#0078D4", "#106EBE", "#2B88D8", "#005A9E", "#71AFE5", "#004578", "#C7E0F4", "#002050"],
        "background": "#FFFFFF",
        "foreground": "#252423",
        "canvasBackground": "#F3F2F1",
        "tableAccent": "#0078D4",
        "good": "#107C10",
        "bad": "#A4262C",
        "neutral": "#605E5C",
        "maximum": "#0078D4",
        "minimum": "#A4262C",
        "center": "#D29200",
        "fontFace": "Segoe UI",
        "titleSize": 14,
        "bodySize": 10
    }
}


# ─────────────────────────────────────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/preset-themes")
async def get_preset_themes():
    return JSONResponse(content={"themes": list(PRESET_THEMES.values())})


@app.post("/api/generate-theme")
async def generate_theme(request: Request):
    try:
        config = await request.json()
        theme = build_theme_json(config)
        return JSONResponse(content=theme)
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=400)


@app.post("/api/generate-palette")
async def generate_palette_endpoint(request: Request):
    try:
        body = await request.json()
        base_color = body.get("baseColor", "#6366f1")
        mode = body.get("mode", "analogous")
        palette = generate_palette(base_color, mode)
        return JSONResponse(content={"colors": palette})
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=400)


def _decode(raw: bytes) -> str:
    for enc in ("utf-16-le", "utf-8-sig", "utf-8"):
        try:
            return raw.decode(enc)
        except Exception:
            pass
    return raw.decode("utf-8", errors="ignore")


def _parse_pbix(content: bytes, filename: str) -> dict:
    result: dict = {
        "filename": filename, "type": "pbix",
        "tables": [], "measures": [], "relationships": [],
        "visuals": [], "suggestions": [], "page_count": 0,
    }
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as zf:
            names = zf.namelist()

            if "DataModelSchema" in names:
                try:
                    schema = json.loads(_decode(zf.read("DataModelSchema")))
                    model = schema.get("model", schema)
                    skip = {"DateTableTemplate", "LocalDateTable"}

                    for tbl in model.get("tables", []):
                        tname = tbl.get("name", "")
                        if any(tname.startswith(s) for s in skip):
                            continue
                        cols = tbl.get("columns", [])
                        calc = [c for c in cols if c.get("type") == "calculated"]
                        measures = tbl.get("measures", [])
                        result["tables"].append({
                            "name": tname,
                            "columns": len([c for c in cols if not c.get("isHidden")]),
                            "calculated_columns": len(calc),
                            "measures_count": len(measures),
                        })
                        if calc:
                            result["suggestions"].append({
                                "type": "warning",
                                "title": f"Columnas calculadas en «{tname}»",
                                "detail": f"{len(calc)} columna(s) calculada(s). Convertirlas a medidas mejora el rendimiento.",
                            })
                        for m in measures:
                            expr = m.get("expression", "")
                            if isinstance(expr, list):
                                expr = "".join(expr)
                            result["measures"].append({
                                "name": m.get("name", ""),
                                "table": tname,
                                "expression": expr[:300],
                                "format": m.get("formatString", ""),
                            })

                    for rel in model.get("relationships", []):
                        result["relationships"].append({
                            "from": f"{rel.get('fromTable','')}.{rel.get('fromColumn','')}",
                            "to":   f"{rel.get('toTable','')}.{rel.get('toColumn','')}",
                            "cross_filter": rel.get("crossFilteringBehavior", "singleDirection"),
                        })
                except Exception as e:
                    result.setdefault("errors", []).append(f"DataModelSchema: {e}")

            layout_key = next((n for n in names if n == "Report/Layout"), None)
            if layout_key:
                try:
                    layout = json.loads(_decode(zf.read(layout_key)))
                    vcount: dict = {}
                    for sec in layout.get("sections", []):
                        for vc in sec.get("visualContainers", []):
                            try:
                                cfg = json.loads(vc.get("config", "{}"))
                                vtype = cfg.get("singleVisual", {}).get("visualType", "unknown")
                            except Exception:
                                vtype = "unknown"
                            vcount[vtype] = vcount.get(vtype, 0) + 1
                    result["visuals"] = sorted(
                        [{"type": k, "count": v} for k, v in vcount.items()],
                        key=lambda x: -x["count"]
                    )
                    result["page_count"] = len(layout.get("sections", []))
                except Exception as e:
                    result.setdefault("errors", []).append(f"Layout: {e}")

    except zipfile.BadZipFile:
        result["error"] = "Archivo no válido. Asegurate de subir un .pbix válido."
        return result

    # ── Optimization score ──────────────────────────────────────────────────
    score = 100
    total_calc = sum(t["calculated_columns"] for t in result["tables"])
    if total_calc:
        score -= min(30, total_calc * 5)
    if not result["measures"] and result["tables"]:
        score -= 20
        result["suggestions"].append({"type": "info",
            "title": "Sin medidas DAX", "detail": "Considera usar medidas en lugar de columnas calculadas."})
    if len(result["tables"]) > 1 and not result["relationships"]:
        score -= 15
        result["suggestions"].append({"type": "warning",
            "title": "Sin relaciones detectadas", "detail": "Verifica el modelo de datos — las tablas parecen desconectadas."})
    bi_directional = [r for r in result["relationships"] if r["cross_filter"] == "bothDirections"]
    if bi_directional:
        score -= min(15, len(bi_directional) * 5)
        result["suggestions"].append({"type": "warning",
            "title": f"{len(bi_directional)} relación(es) bidireccional(es)",
            "detail": "Las relaciones bidireccionales pueden causar ambigüedad y degradar la performance."})
    if not result["suggestions"]:
        result["suggestions"].append({"type": "success",
            "title": "Modelo bien optimizado", "detail": "No se detectaron problemas críticos en el modelo."})

    result["optimization_score"] = max(0, score)
    result["stats"] = {
        "tables": len(result["tables"]),
        "measures": len(result["measures"]),
        "visuals": sum(v["count"] for v in result["visuals"]),
        "relationships": len(result["relationships"]),
        "pages": result["page_count"],
    }
    return result


def _parse_pbip(content: bytes, filename: str) -> dict:
    try:
        data = json.loads(content.decode("utf-8", errors="ignore"))
        artifacts = data.get("artifacts", [])
        return {
            "filename": filename, "type": "pbip",
            "version": data.get("version", "?"),
            "artifacts": [list(a.keys())[0] for a in artifacts if a],
            "settings": data.get("settings", {}),
            "optimization_score": None,
            "stats": {"tables": 0, "measures": 0, "visuals": 0, "relationships": 0, "pages": 0},
            "measures": [], "tables": [], "visuals": [], "relationships": [],
            "suggestions": [{"type": "info",
                "title": "Archivo de proyecto .pbip",
                "detail": "Este archivo solo contiene referencias al proyecto. Para análisis completo sube el .pbix correspondiente."}],
        }
    except Exception as e:
        return {"filename": filename, "type": "pbip", "error": str(e)}


@app.post("/api/analyze-pbip")
async def analyze_pbip(file: UploadFile = File(...)):
    content = await file.read()
    fname = file.filename or ""
    if fname.lower().endswith(".pbix"):
        result = _parse_pbix(content, fname)
    else:
        result = _parse_pbip(content, fname)
    return JSONResponse(content=result)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
