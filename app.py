r"""Profile Card Generator.

Run it:
    Windows:        python -m venv .venv
                    .venv\Scripts\python -m pip install -r requirements.txt
                    .venv\Scripts\python app.py
    macOS / Linux:  python3 -m venv .venv
                    .venv/bin/python -m pip install -r requirements.txt
                    .venv/bin/python app.py
Then open http://127.0.0.1:5000
"""
import os

from flask import Flask, jsonify, request

MAX_NAME = 60
MAX_BIO = 280
MAX_URL = 500

app = Flask(__name__)


@app.get("/")
def home():
    return app.send_static_file("index.html")


def validate(data):
    """Returns (profile, errors). profile has name, bio and image_url; errors maps a field name to a message.
    The server is the real check: the browser can be skipped with curl or a script."""
    if not isinstance(data, dict):
        return None, {"form": "Send the profile as a JSON object."}

    errors = {}
    profile = {}

    limits = {"name": MAX_NAME, "bio": MAX_BIO, "image_url": MAX_URL}

    for field in ("name", "bio", "image_url"):
        value = data.get(field)

        if not isinstance(value, str):
            errors[field] = f"{field.replace('_', ' ').capitalize()} is required."
            continue

        value = value.strip()

        if not value:
            errors[field] = f"{field.replace('_', ' ').capitalize()} is required."
            continue

        if len(value) > limits[field]:
            errors[field] = f"{field.replace('_', ' ').capitalize()} must be at most {limits[field]} characters."
            continue

        if field == "image_url" and not value.startswith("https://"):
            errors[field] = "Use an image address that starts with https://"
            continue

        profile[field] = value

    return profile, errors


@app.post("/profile")
def create_profile():
    profile, errors = validate(request.get_json(silent=True))
    if errors:
        return jsonify({"errors": errors}), 400
    # Return the text exactly as received after stripping: escaping is the browser's job
    # (textContent), not the server's.
    return jsonify(profile), 200


if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", "5000")))
