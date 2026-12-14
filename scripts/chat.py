import json
import os
import re
import sys
import urllib.error
import urllib.request


def die(msg):
    sys.stderr.write(msg.rstrip() + "\n")
    raise SystemExit(1)


def stub_on():
    return os.environ.get("STUB", "").strip().lower() in {"1", "true", "yes", "on"}


def is_casual(tone):
    # casual.md opens with "First person". A ban such as "no first person" does not.
    return re.search(r"(?mi)^first person\b", tone or "") is not None


def need(name):
    val = os.environ.get(name, "")
    if not str(val).strip():
        die("missing " + name)
    return val


def read(path):
    if not os.path.isfile(path):
        die("file not found: " + path)
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def require_text(text, what):
    if not str(text).strip():
        die(what + " is empty")
    return text


def strip_fence(text):
    raw = text.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-zA-Z0-9]*\s*", "", raw)
        raw = re.sub(r"\s*```\s*$", "", raw)
    return raw.strip() + "\n"


def fill(tpl, mapping):
    def repl(match):
        key = match.group(1)
        if key in mapping:
            return mapping[key]
        return match.group(0)

    return re.sub(r"\{([A-Za-z_][A-Za-z0-9_]*)\}", repl, tpl)


def split_prompt(tpl):
    parts = re.split(r"(?m)^#\s*USER\s*$", tpl, maxsplit=1)
    system = re.sub(r"(?m)^#\s*SYSTEM\s*$", "", parts[0]).strip()
    user = parts[1].strip() if len(parts) > 1 else ""
    return system, user


def api_key():
    name = os.environ.get("KEY_ENV", "XAI_API_KEY").strip() or "XAI_API_KEY"
    key = os.environ.get(name, "").strip()
    if not key:
        die(name + " is not set. Export it in the environment, or run make STUB=1.")
    return key


def post_chat(url, key, payload, timeout):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300].replace("\n", " ")
        die("chat HTTP %s: %s" % (exc.code, detail))
    except urllib.error.URLError as exc:
        die("chat request failed: %s" % exc.reason)
    try:
        body = json.loads(raw)
    except json.JSONDecodeError:
        die("chat response was not JSON")
    if isinstance(body, dict) and body.get("error"):
        err = body["error"]
        msg = err.get("message") if isinstance(err, dict) else str(err)
        die("chat error: %s" % msg)
    try:
        text = body["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        die("chat response missing message content")
    if text is None:
        return ""
    if isinstance(text, list):
        chunks = []
        for part in text:
            if isinstance(part, dict):
                chunks.append(str(part.get("text") or ""))
            else:
                chunks.append(str(part))
        return "".join(chunks)
    return str(text)


def complete(system, user):
    key = api_key()
    model = need("MODEL")
    url = need("CHAT_URL")
    try:
        max_tokens = int(need("MAX_TOKENS"))
    except ValueError:
        die("MAX_TOKENS must be an integer")
    try:
        timeout = float(os.environ.get("CHAT_TIMEOUT", "180") or "180")
    except ValueError:
        die("CHAT_TIMEOUT must be a number")
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "max_tokens": max_tokens,
    }
    reasoning = os.environ.get("REASONING", "").strip()
    if reasoning:
        payload["reasoning_effort"] = reasoning
    return post_chat(url, key, payload, timeout)


def render(mapping):
    system_t, user_t = split_prompt(read(need("PROMPT")))
    system = fill(system_t, mapping)
    user = fill(user_t, mapping)
    leftover = sorted(set(re.findall(r"\{([A-Za-z_][A-Za-z0-9_]*)\}", system + "\n" + user)))
    if leftover:
        die("unfilled prompt placeholders: " + ", ".join(leftover[:12]))
    return complete(system, user)
