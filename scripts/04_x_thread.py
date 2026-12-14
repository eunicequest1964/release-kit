import re

import chat

NUMBERED = re.compile(r"^\d+/\d+\s+\S")


def sections(changelog):
    parts = re.split(r"(?m)^##\s+", changelog)
    found = {}
    for part in parts[1:]:
        lines = part.splitlines()
        title = lines[0].strip().lower()
        bullets = []
        for line in lines[1:]:
            item = line.strip()
            if item.startswith("- "):
                text = item[2:].strip()
                if text and text.lower() != "none":
                    bullets.append(text)
        found[title] = bullets
    return found


def clip(text, room):
    text = " ".join(text.split())
    if len(text) <= room:
        return text
    if room <= 1:
        return text[:room]
    return text[: room - 1].rstrip() + "…"


def stub_thread(changelog, tone):
    sec = sections(changelog)
    if chat.is_casual(tone):
        bits = ["Just shipped this release."]
    else:
        bits = ["Release notes."]
    breaking = sec.get("breaking") or []
    if breaking:
        bits.append("Breaking: " + breaking[0])
    else:
        bits.append("No breaking changes.")
    added = sec.get("added") or []
    changed = sec.get("changed") or []
    fixed = sec.get("fixed") or []
    if added:
        bits.append("Added: " + "; ".join(added) + ".")
    if changed:
        bits.append("Changed: " + "; ".join(changed) + ".")
    if fixed:
        bits.append("Fixed: " + "; ".join(fixed) + ".")
    while len(bits) < 3:
        bits.append("Details are in the changelog.")
    bits = bits[:5]
    total = len(bits)
    posts = []
    for index, bit in enumerate(bits, 1):
        prefix = "%d/%d " % (index, total)
        posts.append(prefix + clip(bit, 280 - len(prefix)))
    return "\n".join(posts) + "\n"


def check_posts(text):
    chat.require_text(text, "x thread")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) < 3 or len(lines) > 5:
        chat.die("x thread must be 3 to 5 posts, found %d" % len(lines))
    for index, line in enumerate(lines, 1):
        if not NUMBERED.match(line):
            chat.die("x post %d is not numbered as N/M" % index)
        if len(line) > 280:
            chat.die("x post %d is %d characters (limit 280)" % (index, len(line)))


def main():
    changelog = chat.read(chat.need("CHANGELOG"))
    tone = chat.read(chat.need("TONE_FILE"))
    if chat.stub_on():
        text = stub_thread(changelog, tone)
    else:
        text = chat.strip_fence(
            chat.render({"changelog": changelog.strip(), "tone": tone.strip()})
        )
    check_posts(text)
    chat.write(chat.need("OUT"), text if text.endswith("\n") else text + "\n")


if __name__ == "__main__":
    main()
