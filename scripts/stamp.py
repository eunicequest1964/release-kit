import hashlib
import os
import sys

import chat


def write_if_changed(path, payload):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            if fh.read() == payload:
                return
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(payload)
    os.replace(tmp, path)


def tone_payload():
    path = chat.need("TONE_FILE")
    if not os.path.isfile(path):
        chat.die("tone file not found: " + path)
    with open(path, "rb") as fh:
        data = fh.read()
    if not data.strip():
        chat.die("tone file is empty: " + path)
    digest = hashlib.sha256(data).hexdigest()
    return path + "\n" + digest + "\n"


def source_payload():
    repo = os.environ.get("REPO", "").strip()
    if repo:
        return "git\n%s\n%s\n%s\n" % (repo, chat.need("FROM"), chat.need("TO"))
    return "fixture\n%s\n" % chat.need("FIXTURE")


def main():
    mode = chat.need("MODE")
    stamp = chat.need("STAMP")
    if mode == "tone":
        payload = tone_payload()
    elif mode == "source":
        payload = source_payload()
    else:
        chat.die("unknown stamp mode: " + mode)
    write_if_changed(stamp, payload)


if __name__ == "__main__":
    main()
