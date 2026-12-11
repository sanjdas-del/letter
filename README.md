# Letter

Thank-you notes for one club. Type a recipient, your name, and the note. Letter sets it as a card.

This is the patched app. The security writeup is in [SECURITY.md](SECURITY.md). The architecture sketch is in [ARCHITECTURE.md](ARCHITECTURE.md).

Flask and Jinja templates. No database.

## Features

- Compose a short note
- Two recent example notes
- Health check at `/health`
- A note is text. It is not compiled as a template, and HTML in it is escaped.

## Run locally

Python 3.11+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://localhost:3000.

```bash
python -m unittest test_app.py
```

## Run with Docker

```bash
docker compose up --build
```

The app listens on port 3000.

## Hosted URL

Not deployed from this checkout yet. Publish the repo as a Render Web Service, then use that service URL as the hosted link.

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn --bind 0.0.0.0:$PORT app:app`
- Health check path: `/health`
- Python 3.11 or newer. `render.yaml` asks for Python 3.12.

## Project layout

```
app.py                 Routes. The note stays text.
templates/home.html    Form, the card, and the two example notes
static/style.css
SECURITY.md            Defect, how to trigger it, and the fix
ARCHITECTURE.md        What is stored, and what is rendered
```

## Assignment notes

Host this somewhere your classmates and instructor can reach. Walk the running app until you can explain:

- what is stored versus what is rendered
- which fields become part of the card
- how the example notes differ from a note you just set
- what `app.py` does with the note before it is shown

Those answers are in [ARCHITECTURE.md](ARCHITECTURE.md). The defect and the patch are in [SECURITY.md](SECURITY.md).
