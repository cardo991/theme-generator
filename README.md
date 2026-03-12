# ⬡ Prism — Power BI Theme Generator

> Create stunning, professional Power BI themes in seconds. Visual editor with live preview, 8 built-in presets, color harmony engine, and one-click JSON export.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi)
![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)

---

## Features

- **🎨 Visual Theme Editor** — Real-time dashboard preview that updates as you design
- **⚡ Color Harmony Engine** — Generate 8-color palettes from a base color (analogous, triadic, complementary, monochromatic)
- **🖼 8 Built-in Presets** — Neon Pulse, Midnight, Aurora, Obsidian, Arctic, Ember, Forest, Corporate
- **⚙️ Advanced Controls** — Borders, shadows, corner radius, padding, table header/row colors, grid lines
- **📥 Import & Edit** — Load an existing `.json` Power BI theme and modify it visually
- **📤 Export** — Copy to clipboard or download as `.json`, ready to use in Power BI Desktop
- **🌐 Multilingual** — Spanish, English, Portuguese

---

## Getting Started

### Requirements

- Python 3.10+
- pip

### Installation

```bash
git clone https://github.com/cardo991/theme-generator.git
cd theme-generator
pip install -r requirements.txt
```

### Run

```bash
uvicorn main:app --reload --port 8000
```

Open [http://localhost:8000](http://localhost:8000) in your browser.

---

## How to use a theme in Power BI

1. Generate your theme in Prism
2. Click **Download .json**
3. In Power BI Desktop → **View** → **Themes** → **Browse for themes**
4. Select the downloaded `.json` file

---

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Web UI |
| `GET` | `/api/preset-themes` | List all preset themes |
| `POST` | `/api/generate-theme` | Generate theme JSON from config |
| `POST` | `/api/generate-palette` | Generate color palette from base color + harmony mode |

---

## Stack

- **Backend** — FastAPI + Uvicorn
- **Frontend** — Vanilla JS + CSS (no frameworks, no bundler)
- **Fonts** — Space Grotesk, Inter, JetBrains Mono

---

## License

MIT
