import os
import string
from datetime import datetime
from urllib.parse import urlparse

from flask import Flask, render_template, request, redirect, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)


db_url = os.environ.get("DATABASE_URL", "sqlite:///app.db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+psycopg://", 1)
elif db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = db_url

db = SQLAlchemy(app)

# ---------- Base62 encoding  ----------
ALPHABET = string.digits + string.ascii_lowercase + string.ascii_uppercase  # 62 chars

def encode(n):
    """Convert a number to base62, e.g. 100001 -> 'q0V'."""
    if n == 0:
        return ALPHABET[0]
    chars = []
    while n > 0:
        n, remainder = divmod(n, 62)
        chars.append(ALPHABET[remainder])
    return "".join(reversed(chars))

# ---------- Database model ----------
class Link(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original_url = db.Column(db.Text, nullable=False)
    short_code = db.Column(db.String(30), unique=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    clicks = db.Column(db.Integer, default=0)

def is_valid_url(url):
    parts = urlparse(url)
    return parts.scheme in ("http", "https") and bool(parts.netloc)

# ---------- Routes ----------
@app.route("/", methods=["GET", "POST"])
def index():
    short_url = None
    error = None

    if request.method == "POST":
        url = request.form["url"].strip()
        alias = request.form.get("alias", "").strip()

        if not is_valid_url(url):
            error = "Enter a valid URL starting with http:// or https://"
        elif alias and not alias.isalnum():
            error = "Alias can contain only letters and numbers."
        elif alias and Link.query.filter_by(short_code=alias).first():
            error = "That alias is already taken."
        else:
            link = Link(original_url=url, short_code=alias or None)
            db.session.add(link)
            db.session.flush()                      # gets link.id without committing
            if not alias:
                link.short_code = encode(link.id + 100000)  # offset makes codes longer
            db.session.commit()
            short_url = request.host_url + link.short_code

    return render_template("index.html", short_url=short_url, error=error)

@app.route("/<code>")
def go(code):
    link = Link.query.filter_by(short_code=code).first_or_404()
    link.clicks += 1
    db.session.commit()
    return redirect(link.original_url)          # 302, so every click reaches our server

@app.route("/stats/<code>")
def stats(code):
    link = Link.query.filter_by(short_code=code).first_or_404()
    return jsonify(
        short_code=link.short_code,
        original_url=link.original_url,
        clicks=link.clicks,
        created_at=link.created_at.isoformat(),
    )

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)