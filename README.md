<p align="center">
  <img src="assets/hero-banner.svg" alt="SnapURL — Local Link Shortener &amp; Analytics Studio" width="100%" />
</p>

# SnapURL — Local Link Shortener & Analytics Studio

**Type:** Full-Stack Mini Project (Coursework Upgrade) · HTML/CSS/JS + Python Flask + SQLite

SnapURL upgrades the `22A91A0570` campus evaluation URL shortener submission into a sleek, **zero-CDN** link shortener and analytics studio (`Frontend/url_shortener.html`) paired with a hardened **Flask + SQLite** microservice (`Backend/file1.py`).

> [!NOTE]
> Not a public hosted shortening service. By default, the frontend stores links in browser `localStorage` with 3 clearly labeled **Demo seed** links so every feature works offline. Connecting the bundled Flask server persists links in SQLite with real HTTP `302` redirects.

## Screenshots

| Shorten Tab (1440px) | Analytics Tab (1440px) |
| :---: | :---: |
| ![SnapURL Shorten](screenshots/shorten-1440.png) | ![SnapURL Analytics](screenshots/analytics-dark-1440.png) |

| Flask API Docs (1440px) | Mobile Shorten (375px) |
| :---: | :---: |
| ![SnapURL Flask API](screenshots/flask-api-1440.png) | ![SnapURL Mobile](screenshots/shorten-375.png) |

## Architecture

```mermaid
flowchart LR
    UI["SnapURL Studio\n(Frontend/url_shortener.html)\nZero-CDN · localStorage"] -->|Optional REST JSON| API["Flask API\n(Backend/file1.py :5055)"]
    API --> Hash["SHA-256 Short Code\nor Custom Alias (3–32 chars)"]
    API --> DB[(SQLite: urls.db)]
```

## Features

- **Zero-dependency frontend:** Plain HTML, CSS, and JavaScript — removed legacy React/Babel/Tailwind CDN script tags.
- **Custom aliases & validation:** Validates `http://` / `https://` URLs and optional 3–32 character aliases with collision checks.
- **Deterministic SVG matrix preview:** Offline visual fingerprint SVG generated per alias (with one-click SVG download and modal preview). Explicitly labeled as a visual fingerprint, not a scannable ISO QR code.
- **Analytics & CSV export:** Live KPI totals, top-links bar chart, search, category tag filter, sort options, simulated click counter, and CSV download.
- **Dark / light theme:** Persisted via `localStorage` with `prefers-color-scheme` fallback.
- **Hardened Flask backend (`Backend/file1.py`):** Switched short-code hashing to SHA-256, added `GET /urls`, custom alias support, CORS headers for local testing, timezone-aware UTC timestamps, and `FLASK_DEBUG` defaulting to `False`.

## Backend Endpoints

| Method | Route | Description |
| :---: | :--- | :--- |
| `GET` | `/` | Service welcome & endpoint catalog |
| `POST` | `/shorten` | Create a short URL (`{"url": "...", "alias": "optional"}`) |
| `GET` | `/urls` | List stored URLs ordered by click count |
| `GET` | `/stats/<short_code>` | Fetch destination URL, clicks & UTC `last_accessed` |
| `GET` | `/<short_code>` | Increment clicks and return `302 Found` redirect |

## Project Structure

```text
22A91A0570/
├── Frontend/
│   └── url_shortener.html                 # Self-contained SnapURL studio
├── Backend/
│   ├── file1.py                           # Flask + SQLite REST microservice
│   └── requirements.txt                   # Flask dependency manifest
├── screenshots/                           # Browser QA captures (1440px & 375px)
├── Affordmed_Campus_Evaluation_22A91A0570.zip  # Preserved original submission archive
└── .gitignore                             # Excludes urls.db, venv, __pycache__, .env
```

## Run Locally

### Frontend only (offline)

Open `Frontend/url_shortener.html` directly in any browser, or serve it with:

```bash
cd Frontend
npx serve .
```

### With Flask + SQLite backend

```bash
cd Backend
python -m venv .venv
pip install -r requirements.txt
python file1.py
```

The API listens on `http://127.0.0.1:5055`. Paste that URL into **Optional Flask API base URL** in the SnapURL UI and click **Check** to connect.

## Known Limitations

- The bundled ZIP archive (`Affordmed_Campus_Evaluation_22A91A0570.zip`) is intentionally left untouched to preserve the original evaluation submission.
- The SVG link matrix is a deterministic visual hash preview, not an ISO scannable QR code.
