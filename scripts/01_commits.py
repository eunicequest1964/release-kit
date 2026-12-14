import os
import subprocess

import chat


def from_git(repo, frm, to):
    cmd = [
        "git",
        "-C",
        repo,
        "log",
        "--no-merges",
        "%s..%s" % (frm, to),
        "--pretty=format:%h %s",
        "--shortstat",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "git log failed").strip()
        chat.die(err)
    text = proc.stdout.strip()
    if not text:
        chat.die("git log produced no commits for %s..%s" % (frm, to))
    return text + "\n"


def from_fixture(path):
    text = chat.read(path).strip()
    if not text:
        chat.die("fixture is empty: " + path)
    return text + "\n"


def main():
    repo = os.environ.get("REPO", "").strip()
    if repo:
        text = from_git(repo, chat.need("FROM"), chat.need("TO"))
    else:
        text = from_fixture(chat.need("FIXTURE"))
    chat.write(chat.need("OUT"), text)


if __name__ == "__main__":
    main()
