# Security writeup

The note was compiled as a Jinja template. A visitor could put template code in the note, the server would run it, and the page would show the result. That is server-side template injection (CWE-1336). Because the finished card was then inserted with `|safe`, HTML in the note was also live in the browser.

This repo is the patch. A normal thank-you note still becomes a card.

## The defect

`POST /` reads `recipient`, `sender`, and `note`. The unpatched `compose` function spliced the note into a layout string and compiled that string:

```python
source = LAYOUT.replace("NOTE", note)
rendered = app.jinja_env.from_string(source).render(
    recipient=escape(recipient),
    sender=escape(sender),
)
```

`LAYOUT` is a Jinja template. `replace` puts the note in the source of that template, where `NOTE` stood, inside `<div class="body">`. `from_string` compiles it. A template built that way has no filename, so Flask does not turn autoescape on.

`recipient` and `sender` were passed in as escaped values, so the To and From fields were data. The note was source code.

`templates/home.html` then did `{{ result|safe }}`, so whatever the template emitted was written into the page without a second escape.

`DESK_CODE` and `SECRET_KEY` live on `app.config`. Flask puts `config` in every template, which is why a note could read them.

## How to trigger it

Run the unpatched server. In the note field, submit:

```text
{{ config.DESK_CODE }}
```

To: `the desk`. From: `Ada`.

Or with curl:

```bash
curl -sS -L -X POST http://127.0.0.1:3000/ \
  --data-urlencode 'recipient=the desk' \
  --data-urlencode 'sender=Ada' \
  --data-urlencode 'note={{ config.DESK_CODE }}'
```

Unpatched result: HTTP 200, and the card body is `LETTER-8830`. The same field with `{{ config.SECRET_KEY }}` prints `letter-dev-secret`. `{{ 7*7 }}` prints `49`. The server evaluated the note.

The same hole is HTML if the note is not a template expression. Submit:

```text
<script>alert(1)</script>
```

Unpatched, that script is in the card HTML and the browser runs it. Autoescape is off for the compiled string, and `|safe` keeps it that way.

The example notes do not take this path. They are rendered with `{{ item.note }}` in `home.html`.

## What the patch does

`compose` no longer builds a template from the note. It passes `recipient`, `sender`, and `note` to `home.html` as data. The card is the same markup as the example notes, and Jinja escapes all three fields.

A note that says `{{ config.DESK_CODE }}` is shown with the braces still in it. `DESK_CODE` stays on the server and is not printed. `<script>` is shown as text.

Line breaks in a note are kept with `white-space: pre-wrap`, so a normal multi-line thank-you still looks like a note.

The page also sends a Content-Security-Policy that does not allow inline scripts, and a `POST` that sends `Sec-Fetch-Site` other than `same-origin` or `none` is refused.

## What still works

```bash
curl -sS -L -X POST http://127.0.0.1:3000/ \
  --data-urlencode 'recipient=the shop volunteers' \
  --data-urlencode 'sender=Maya' \
  --data-urlencode 'note=Thanks for staying late to cut the acrylic. The rover panel fits.'
```

The card reads “Dear the shop volunteers,” then that sentence, then “— Maya”. The two example notes are still on the page.

`python -m unittest test_app.py` covers the normal card, the desk-code string, the script tag, and `/health`.
