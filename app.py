import os

from flask import Flask, redirect, render_template, request, send_from_directory, session, url_for

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "letter-dev-secret")
app.config["DESK_CODE"] = os.environ.get("DESK_CODE", "LETTER-8830")

EXAMPLES = [
    {
        "recipient": "the shop volunteers",
        "sender": "Maya",
        "note": "Thanks for staying late to cut the acrylic. The rover panel fits.",
    },
    {
        "recipient": "Jordan",
        "sender": "Devon",
        "note": "Thanks for covering the Thursday screening booth.",
    },
]

MAX_NAME = 120
MAX_NOTE = 1500


@app.before_request
def refuse_cross_site_writes():
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return None
    site = request.headers.get("Sec-Fetch-Site")
    if site and site not in ("same-origin", "none"):
        return {"error": "Cross-site requests are refused."}, 403
    return None


@app.after_request
def set_headers(response):
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self'; img-src 'self'; "
        "form-action 'self'; base-uri 'self'; frame-ancestors 'none'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    return response


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/favicon.ico")
def favicon():
    return send_from_directory(app.static_folder, "favicon.svg", mimetype="image/svg+xml")


@app.get("/")
def home():
    # The card lives only for the page that follows a submit. A refresh does not send it again.
    result = session.pop("card", None)
    return render_template("home.html", examples=EXAMPLES, result=result, error=None)


@app.post("/")
def compose():
    recipient = (request.form.get("recipient") or "").strip()
    sender = (request.form.get("sender") or "").strip()
    note = (request.form.get("note") or "").strip()
    if not recipient or not sender or not note:
        return render_template(
            "home.html",
            examples=EXAMPLES,
            result=None,
            error="Recipient, sender, and a note are required.",
        ), 400
    if len(recipient) > MAX_NAME or len(sender) > MAX_NAME or len(note) > MAX_NOTE:
        return render_template(
            "home.html",
            examples=EXAMPLES,
            result=None,
            error="That note is too long.",
        ), 400
    # The note is text for the card. home.html escapes it. It is not compiled.
    session["card"] = {"recipient": recipient, "sender": sender, "note": note}
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "3000")))
