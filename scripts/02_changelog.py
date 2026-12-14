import re

import chat

HEADINGS = ("## Breaking", "## Added", "## Changed", "## Fixed")
HASH = re.compile(r"^[0-9a-f]{7,40}\s+", re.I)
STAT = re.compile(r"files? changed", re.I)
NOISE = re.compile(r"^(typo|wip|chore|docs)\b", re.I)
MERGE = re.compile(r"^merge\b", re.I)
BREAKING = re.compile(r"\bbreaking\b", re.I)
FIX = re.compile(r"^fix\b", re.I)
CHANGE = re.compile(r"^(change|changed|update|updated|rename|renamed)\b", re.I)


def subjects(log):
    found = []
    for raw in log.splitlines():
        if not raw.strip() or raw[:1].isspace() or STAT.search(raw):
            continue
        subject = HASH.sub("", raw.strip(), count=1).strip()
        if subject:
            found.append(subject)
    return found


def classify(log):
    buckets = {"breaking": [], "added": [], "changed": [], "fixed": []}
    for subject in subjects(log):
        if MERGE.match(subject) or NOISE.match(subject):
            continue
        if BREAKING.search(subject):
            cleaned = re.sub(r"(?i)^breaking:\s*", "", subject).strip()
            buckets["breaking"].append(cleaned or subject)
        elif FIX.match(subject):
            buckets["fixed"].append(subject)
        elif CHANGE.match(subject):
            buckets["changed"].append(subject)
        else:
            buckets["added"].append(subject)
    return buckets


def format_changelog(buckets):
    lines = ["# Changelog", ""]
    for key, heading in (
        ("breaking", "## Breaking"),
        ("added", "## Added"),
        ("changed", "## Changed"),
        ("fixed", "## Fixed"),
    ):
        lines.append(heading)
        items = buckets[key]
        if items:
            lines.extend("- " + item for item in items)
        else:
            lines.append("None")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def check_changelog(text):
    chat.require_text(text, "changelog")
    pos = -1
    for heading in HEADINGS:
        found = text.find(heading)
        if found < 0 or found < pos:
            chat.die(
                "changelog must include %s, in this order: %s"
                % (heading, ", ".join(HEADINGS))
            )
        pos = found


def main():
    commits = chat.read(chat.need("COMMITS"))
    if chat.stub_on():
        text = format_changelog(classify(commits))
    else:
        text = chat.strip_fence(chat.render({"commits": commits.strip()}))
    check_changelog(text)
    chat.write(chat.need("OUT"), text if text.endswith("\n") else text + "\n")


if __name__ == "__main__":
    main()
