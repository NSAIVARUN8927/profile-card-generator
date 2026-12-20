# Profile Card Generator

A small full-stack app: fill in a name, bio and image URL, submit the form, and the
Flask backend validates it and sends back a clean profile that the page turns into a
styled card — with no risk of user-typed HTML running on the page.

![Valid submission](screenshot-valid.png)
*A valid submission. Note the bio contains `<b>hi</b>` typed literally, and the card shows
it as plain text instead of rendering it bold — this proves the page is safe from
XSS (cross-site scripting).*

![Invalid submission](screenshot-invalid.png)
*An invalid submission (an `http://` image URL instead of `https://`). The server rejects
it with a 400 status and a field-specific error message shown under the Image URL field.*

## Built with
Python, Flask, HTML, CSS, JavaScript (fetch)

## Run it on your computer
Requirements: Python 3.10 or newer.

Windows (PowerShell):
```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```
macOS / Linux:
```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```
Open http://127.0.0.1:5000

## API
| Method | Path | What it does |
|---|---|---|
| POST | `/profile` | Validate a profile and return it as JSON |

### Request body (JSON)
```json
{
  "name": "Asha Verma",
  "bio": "Final-year student who enjoys UI design, chess and filter coffee.",
  "image_url": "https://virtualwork.in/project-files/full-stack-development/avatars/avatar-1.png"
}
```

### Validation rules (checked on the server; both ends are trimmed of whitespace first)
| Field | Rule |
|---|---|
| name | required text, 1–60 characters |
| bio | required text, 1–280 characters |
| image_url | required text, at most 500 characters, must start with `https://` |

### Replies
| Situation | Status | Body |
|---|---|---|
| Valid | 200 | `{"name": "...", "bio": "...", "image_url": "..."}` (the cleaned values) |
| Invalid fields | 400 | `{"errors": {"name": "Name is required.", "image_url": "Use an image address that starts with https://"}}` |
| Not JSON / not an object | 400 | `{"errors": {"form": "Send the profile as a JSON object."}}` |

Text is returned exactly as received (after trimming). The server does **not**
HTML-escape it — escaping is the browser's job, done once, with `textContent`.
Escaping on the server too would double-escape it and show `&lt;b&gt;` on the card
instead of `<b>`.

## How user text is kept safe
The card is built with `document.createElement` and `textContent`, never
`innerHTML`, with the user's own text:

```js
const name = document.createElement("h2");
name.textContent = profile.name;   // shown exactly as typed, tags and all

const bioEl = document.createElement("p");
bioEl.textContent = profile.bio;   // shown exactly as typed
```

Because `textContent` never asks the browser to parse its value as HTML, typing
`<b>hi</b>` into the bio shows the literal text `<b>hi</b>` on the card instead of
bold text — and nothing the user types can inject a tag, an attribute, or a script
into the page.

The image URL is also treated as data, not trusted automatically: `img.src` is only
set when `image_url` starts with `https://` (checked again in the browser, on top of
the server check), and `img.alt` is set with `textContent`-style assignment (a plain
string, not HTML). If the image fails to load, an `error` listener swaps in a small
inline SVG placeholder instead of leaving a broken image icon.

## How I tested it
Start the server, then run `python check_profile.py` in another terminal. It sends
every case in `test_inputs.json` — 5 valid profiles (including one with `<b>hi</b>` in
the bio) and 10 invalid ones (missing fields, a 61-character name, a 281-character bio,
`http://`, `javascript:` and `ftp://` image URLs, wrong field types, and a
non-JSON body) — and checks the status code and reply for each.

```
$ python check_profile.py
PASS  accepted: a normal profile
PASS    the reply returns the same values: a normal profile
PASS  accepted: HTML in the bio is accepted and returned unchanged
PASS    the reply returns the same values: HTML in the bio is accepted and returned unchanged
PASS  accepted: symbols in the name
PASS    the reply returns the same values: symbols in the name
PASS  accepted: a name in Hindi
PASS    the reply returns the same values: a name in Hindi
PASS  accepted: a bio of exactly 280 characters
PASS    the reply returns the same values: a bio of exactly 280 characters
PASS  refused with 400: the name is missing
PASS    the 400 reply has an error message: the name is missing
PASS  refused with 400: the name is only spaces
PASS    the 400 reply has an error message: the name is only spaces
PASS  refused with 400: a name of 61 characters
PASS    the 400 reply has an error message: a name of 61 characters
PASS  refused with 400: the bio is empty
PASS    the 400 reply has an error message: the bio is empty
PASS  refused with 400: a bio of 281 characters
PASS    the 400 reply has an error message: a bio of 281 characters
PASS  refused with 400: the image URL is missing
PASS    the 400 reply has an error message: the image URL is missing
PASS  refused with 400: an http:// image URL
PASS    the 400 reply has an error message: an http:// image URL
PASS  refused with 400: an image URL without a scheme
PASS    the 400 reply has an error message: an image URL without a scheme
PASS  refused with 400: a javascript: URL
PASS    the 400 reply has an error message: a javascript: URL
PASS  refused with 400: an ftp:// URL
PASS    the 400 reply has an error message: an ftp:// URL
PASS  refused with 400: the name is a number
PASS    the 400 reply has an error message: the name is a number
PASS  refused with 400: the bio is a list
PASS    the 400 reply has an error message: the bio is a list
PASS  refused with 400: a body that is not JSON

23 passed, 0 failed
```

I then opened the page by hand and typed `<b>hi</b>`, `<h1>Big</h1>` and
`Tom & Jerry <3` into the fields to confirm the card shows them exactly as typed
(see the first screenshot above), and submitted an `http://` image URL to confirm
the field-level error message (see the second screenshot above).

## Project structure
```
app.py            Flask server: validation and the POST /profile route
static/           index.html (form + card area), app.js (fetch + card building), style.css
test_inputs.json  Valid/invalid cases used by check_profile.py
check_profile.py  Sends every case above to the running server and checks the replies
```

## What I learned
- Validation has to live on the server, because a client-side check (like the
  `type="url"` / `maxlength` attributes on the form) can always be skipped with a
  direct request — `check_profile.py` proves this by posting straight to `/profile`.
- Escaping belongs on exactly one side. Since the page already renders user text with
  `textContent`, the server must return the raw, un-escaped string — escaping it again
  on the server would double-escape it and show `&lt;b&gt;` instead of `<b>`.
- Restricting `image_url` to `https://` isn't just about using a secure connection: it
  also blocks an address like `javascript:alert(1)`, which would otherwise look like a
  normal string field but could be treated as code by something careless downstream.

## Credits
Starter project (Flask skeleton, form markup, mockup and test cases) provided by
VirtualWorks for internship practice. Avatar image URLs from `avatar_urls.txt`
(also provided by VirtualWorks).
