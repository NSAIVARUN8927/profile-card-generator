"""Checks your Profile Card API (Task 2) with every case in test_inputs.json. Needs only Python.

    python check_profile.py
    python check_profile.py --base http://127.0.0.1:5001"""
import json
import sys
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:5000"
if "--base" in sys.argv:
    BASE = sys.argv[sys.argv.index("--base") + 1].rstrip("/")

PASSED = FAILED = TIPS = 0


def call(method, path, body=None, raw=None, timeout=15):
    """Sends one request. Returns (status, parsed JSON or None). HTTP errors are returned, not raised."""
    data, headers = None, {}
    if raw is not None:
        data, headers = raw.encode("utf-8"), {"Content-Type": "application/json"}
    elif body is not None:
        data, headers = json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"}
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            status, text = res.status, res.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        status, text = err.code, err.read().decode("utf-8", "replace")
    except (urllib.error.URLError, OSError) as err:
        print(f"Cannot reach {BASE} ({err}).")
        print("Start your server first, or give its address: --base http://127.0.0.1:5001")
        sys.exit(2)
    try:
        return status, json.loads(text)
    except ValueError:
        return status, None


def as_list(data, key):
    """Accepts a JSON list, or an object that holds the list under key."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get(key), list):
        return data[key]
    return None


def check(name, ok, detail=""):
    global PASSED, FAILED
    if ok:
        PASSED += 1
        print(f"PASS  {name}")
    else:
        FAILED += 1
        print(f"FAIL  {name}" + (f"  -> {detail}" if detail else ""))


def tip(name, ok, detail=""):
    """Good practice that the task does not strictly require: shown, but not counted as a failure."""
    global TIPS
    if ok:
        print(f"PASS  {name}")
    else:
        TIPS += 1
        print(f"TIP   {name}" + (f"  -> {detail}" if detail else ""))


def summary():
    print()
    print(f"{PASSED} passed, {FAILED} failed" + (f", {TIPS} tips" if TIPS else ""))
    sys.exit(1 if FAILED else 0)


from pathlib import Path

FIELDS = ["name", "bio", "image_url"]   # change these if your API uses other field names
CASES = json.loads(Path(__file__).with_name("test_inputs.json").read_text(encoding="utf-8"))


def rename(body):
    """Maps the standard field names in test_inputs.json to the names in FIELDS."""
    std = ["name", "bio", "image_url"]
    return {FIELDS[std.index(k)] if k in std else k: v for k, v in body.items()}


def main():
    for case in CASES:
        body = rename(case["body"])
        status, data = call("POST", "/profile", body)
        if case["expect"] == 200:
            check(f"accepted: {case['case']}", status == 200, f"expected 200, got {status} {data}")
            if status == 200:
                same = isinstance(data, dict) and all(data.get(f) == body.get(f) for f in FIELDS)
                check(f"  the reply returns the same values: {case['case']}", same,
                      "the server changed the text (escaping belongs in the browser: textContent)")
        else:
            check(f"refused with 400: {case['case']}", status == 400, f"expected 400, got {status}")
            if status == 400:
                tip(f"  the 400 reply has an error message: {case['case']}",
                    isinstance(data, dict) and ("error" in data or "errors" in data), "add {\"error\": ...} or {\"errors\": {...}}")
    status, _ = call("POST", "/profile", raw="not JSON")
    check("refused with 400: a body that is not JSON", status == 400, f"got {status}")
    print()
    print("Now type <b>hi</b> into the bio on your page: the card must show the tags as typed.")
    summary()


main()
