# Architecture

Letter sets one thank-you as a card. One Flask process serves the page. Nothing is written to a database.

```mermaid
sequenceDiagram
  participant Browser
  participant Flask as Flask (app.py)
  participant Jinja as home.html

  Note over Flask: EXAMPLES live in the process
  Browser->>Flask: GET /
  Flask->>Jinja: examples, no new card
  Jinja-->>Browser: Form and two escaped example notes
  Browser->>Flask: POST / recipient, sender, note
  Note over Flask: The note stays a string
  Flask-->>Browser: Redirect to GET /
  Browser->>Flask: GET /
  Flask->>Jinja: result fields, escaped, then forgotten
  Jinja-->>Browser: The new card, then the same two examples
```

## What is stored versus what is rendered

Nothing the form sends is saved on disk. After you set a note, the browser is sent to `GET /`, and that one page draws the card. The three fields ride along in the signed session cookie for that redirect only. The next request drops them. Refresh, and the card is gone. There is no database and no file of notes.

What lasts is `EXAMPLES` in `app.py`: two dicts, each with `recipient`, `sender`, and `note`. Those strings are in the Python file. Every `GET /` renders them again.

Rendering is Jinja turning those strings into HTML. The words on the card are the text. The tags around them (`<article>`, “Dear”, the signature dash) come from the template.

## Which fields become part of the card

Three fields:

| Field | Form label | On the card |
| --- | --- | --- |
| `recipient` | To | `Dear …,` |
| `note` | Note | The body |
| `sender` | From | `— …` |

No other input is copied onto the card. `/health` does not use them.

## How the example notes differ from a note you just set

The example notes are the two dicts in `EXAMPLES`. They are on the page before anyone submits, and they are still there after. Maya’s note about the acrylic, and Devon’s note about the screening booth, are that fixed text.

A note you just set is drawn once, above the examples, on the page that follows the submit. Reload and only the examples remain. The browser is not asked to resubmit the form.

Both are drawn by the same markup in `templates/home.html`, and both are escaped. The difference is lifetime, not a second renderer.

## What `app.py` does with the note before it is shown

Unpatched, `compose` pasted the note into `LAYOUT` where the word `NOTE` stood, then compiled that string with `app.jinja_env.from_string` and rendered it. The note was template source. `home.html` inserted the finished HTML with `{{ result|safe }}`.

Patched, `compose` strips the three fields, rejects an empty or oversized note, and stores them in the session under `card`. It answers with a redirect to `GET /`. That page pops `card` and writes `{{ result.note }}` inside the card. Jinja escapes it. The note is not compiled.

## Routes in `app.py`

| Method | Path | What it does |
| --- | --- | --- |
| GET | `/` | The form and the two example notes |
| POST | `/` | Sets one card from the form, then shows the same page |
| GET | `/health` | `{ "ok": true }` |
| GET | `/static/style.css` | The stylesheet |

## Hosting

One web process. `PORT` selects the port (Render sets it) and the process listens on `0.0.0.0`. Point the health check at `/health`. No disk state. `docker compose up --build` publishes port 3000. `render.yaml` is the Python service equivalent: install `requirements.txt`, start gunicorn.
