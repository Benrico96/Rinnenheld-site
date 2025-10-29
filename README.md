
# Rinnenheld – One-File Website Bundle (host-ready)

Dieses Paket enthält eine **komplette Website** (statische Seiten) + **API** für Foto-/Formular-Angebote.
Du kannst es direkt mit Docker starten oder lokal via Uvicorn.

## Inhalte
- `public/` – fertige Seiten (Start, Leistungen, Wartungsvertrag, Über uns, Kontakt, Angebot)
- `api/` – FastAPI Backend
  - `main.py` – API + Static-Hosting
  - `pricing_rules.json` – Preislogik
  - `requirements.txt` – Python-Abhängigkeiten
- `assets/` – Logo (SVG), globales CSS
- `Dockerfile` & `docker-compose.yml` – sofort startklar

## Schnellstart (Docker)
```bash
docker compose up --build
```
Rufe dann im Browser auf: http://localhost:8080

## Lokal (ohne Docker)
```bash
pip install -r api/requirements.txt
uvicorn api.main:app --reload --port 8000
```
Rufe dann http://localhost:8000 auf.

## Hinweise
- Die **Sofort-Angebot**-Seite liegt unter `/angebot.html` und ruft `POST /api/quote` auf.
- Die KI-Analyse ist ein **Stub** – ersetze `analyze_image_stub()` durch ein echtes Vision-Modell.
- DSGVO: HTTPS aktivieren, Upload-Regeln & Speicherdauer definieren.
