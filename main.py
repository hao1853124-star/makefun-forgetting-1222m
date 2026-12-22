"""Publish the forgetting-to-reply excuse after checking the gate.

The excuse itself lives in entry.txt next to this file, so a human can
read the joke without opening any code. The bounty wants one sentence
that could sit in a message thread, at most 200 characters. This
runner enforces that shape, insists the apology is actually in there,
then copies the line to the output folder and reads it back byte for
byte before it claims success.
"""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENTRY = ROOT / "entry.txt"
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
OUT_FILE = OUT_DIR / "entry.txt"
MAX_CHARS = 200
MAX_WORDS = 32


def read_entry():
    raw = ENTRY.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("entry.txt starts with a byte order mark")
    if raw.endswith((b"\n", b"\r")):
        raise SystemExit("entry.txt must not end with a newline")
    if b"\t" in raw:
        raise SystemExit("entry.txt contains a tab")
    return raw.decode("utf-8")


def problems_with(line):
    issues = []
    if "\n" in line or "\r" in line:
        issues.append("the excuse spans more than one line")
    if not line.strip() or line != line.strip():
        issues.append("the excuse has stray outer whitespace")
    if "  " in line:
        issues.append("the excuse contains a double space")
    if not line.endswith((".", "!", "?")):
        issues.append("the excuse lacks closing punctuation")
    if len(line) > MAX_CHARS:
        issues.append(f"{len(line)} chars is over the {MAX_CHARS} gate")
    words = line.split()
    if len(words) < 5:
        issues.append("the excuse is too short to land")
    if len(words) > MAX_WORDS:
        issues.append("the excuse runs long and loses its snap")
    if "sorry" not in line.lower():
        issues.append("an excuse for forgetting should apologise")
    if "brain" not in line or "sent" not in line:
        issues.append("the false-memory twist is missing")
    if any(a == b == c for a, b, c in zip(words, words[1:], words[2:])):
        issues.append("one word repeats three times running")
    return issues


def publish(line):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(line, encoding="utf-8")
    if OUT_FILE.read_bytes() != ENTRY.read_bytes():
        raise SystemExit("the published copy differs from entry.txt")
    return OUT_FILE


def main():
    line = read_entry()
    issues = problems_with(line)
    if issues:
        raise SystemExit("entry rejected: " + "; ".join(issues))
    where = publish(line)
    print(f"forgetting excuse accepted: {len(line)} chars, "
          f"{len(line.split())} words -> {where}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
