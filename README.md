# PowerBI Studio

A professional-grade web tool for Power BI developers. Built with FastAPI + Jinja2 + vanilla JS.

## Setup

```bash
cd C:/Users/Cardo/powerbi-studio
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload --port 8000
```

Then open: http://localhost:8000

## Features

- **JSON Theme Generator** — Create Power BI themes visually with live preview. Includes 8 built-in presets (Neon Pulse, Midnight, Aurora, Obsidian, Arctic, Ember, Forest, Corporate), color harmony modes (analogous, triadic, complementary, monochromatic), semantic color control, typography settings, and instant JSON export.
- **PBIP Analyzer** — Coming soon
- **DAX Assistant** — Coming soon

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Main UI |
| GET | `/api/preset-themes` | List all preset themes |
| POST | `/api/generate-theme` | Generate theme JSON from config |
| POST | `/api/generate-palette` | Generate color palette from base color |
| POST | `/api/analyze-pbip` | Upload and analyze a PBIP file (placeholder) |
