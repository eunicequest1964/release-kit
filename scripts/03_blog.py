import re

import chat


def stub_blog(changelog, tone):
    sec = thread_sections(changelog)
    if chat.is_casual(tone):
        lines = ["I just shipped a release. Here is what landed.", ""]
    else:
        lines = ["This release is a straight account of what shipped.", ""]
    labels = (
        ("breaking", "Breaking:"),
        ("added", "Added:"),
        ("changed", "Changed:"),
        ("fixed", "Fixed:"),
    )
    for key, label in labels:
        items = sec.get(key) or []
        if items:
            lines.append(label + " " + "; ".join(items) + ".")
    return "\n".join(lines).rstrip() + "\n"


def thread_sections(changelog):
    parts = re.split(r"(?m)^##\s+", changelog)
    found = {}
    for part in parts[1:]:
        rows = part.splitlines()
        title = rows[0].strip().lower()
        bullets = []
        for line in rows[1:]:
            item = line.strip()
            if item.startswith("- "):
                text = item[2:].strip()
                if text and text.lower() != "none":
                    bullets.append(text)
        found[title] = bullets
    return found


def main():
    changelog = chat.read(chat.need("CHANGELOG"))
    tone = chat.read(chat.need("TONE_FILE"))
    if chat.stub_on():
        text = stub_blog(changelog, tone)
    else:
        text = chat.strip_fence(
            chat.render({"changelog": changelog.strip(), "tone": tone.strip()})
        )
    chat.require_text(text, "blog post")
    chat.write(chat.need("OUT"), text if text.endswith("\n") else text + "\n")


if __name__ == "__main__":
    main()
