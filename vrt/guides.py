# ==============================================================================
# PROGRAM:       vrt/guides.py - Spoken guide loader
# PROGRAMMER:    Magi 1 (grok)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Read the spoken scripts from the plain-answers page and reject
#                a build that drops a script, shortens it, or adds a phone number.
# ==============================================================================
"""Load the spoken guides the Hear button is allowed to say.

A script under 80 words fails the build.
A phone number or an API-key marker fails the build.
"""

from __future__ import annotations

import re
from pathlib import Path


# Titles the screen and the voice must both have. Keep this list in step with
# pseudocode/10_SPOKEN_GUIDES_AND_FREEZE.pseudo.md.
REQUIRED_TITLES = [
    "First time the program opens",
    "What works with no internet",
    "Give this program to another person",
    "Add a key",
    "Switch keys, or turn the question box off",
    "Remove a key",
    "Get ready for the exam",
    "Check my percents",
    "Ask a question",
    "Hear this screen",
    "Speak instead of typing",
    "Print the one-page sheet",
    "What this program will never do",
    "Presumptive conditions",
    "Unemployability",
    "Extra monthly pay",
    "Intent to file",
]

from vrt.paths import resource_root

# Same shape the GitHub push gate uses for a phone number. A script must not match.
_PHONE = re.compile(
    r"(?<!\d)(?:\+?1[-.\s])?(?:\(\d{3}\)\s*|\d{3}[-.\s])\d{3}[-.\s]\d{4}(?!\d)"
)
_HEADING = re.compile(r"^### \d+\. (.+)$", re.MULTILINE)


def plain_answers_path() -> Path:
    """Return the plain-answers file that sits beside this package.

    Returns:
        Absolute path of docs/10_PLAIN_ANSWERS_AND_SPOKEN_GUIDES.md.
    """
    # resource_root() resolves sys._MEIPASS when frozen, else VA_Rating_Tool root.
    return resource_root() / "docs" / "10_PLAIN_ANSWERS_AND_SPOKEN_GUIDES.md"


def load_spoken_guides(doc_path: Path | None = None) -> dict[str, str]:
    """Read every required script.

    Args:
        doc_path: Optional override. The default is the repository plain-answers page.

    Returns:
        Map of title to the words under that title.

    Raises:
        ValueError: A title is missing, a script is under 80 words, or the text
            contains a phone number or an API-key marker.
    """
    path = doc_path or plain_answers_path()
    text = path.read_text(encoding="utf-8")
    # re.split keeps the captured title, then the body: preamble, title, body, title, body.
    parts = _HEADING.split(text)
    found: dict[str, str] = {}
    # parts[0] is the text before the first spoken heading.
    for index in range(1, len(parts), 2):
        title = parts[index].strip()
        body = parts[index + 1].strip() if index + 1 < len(parts) else ""
        found[title] = body
    guides: dict[str, str] = {}
    for title in REQUIRED_TITLES:
        script = found.get(title, "").strip()
        # A missing or thin script means a person who will not read has no path.
        if len(script.split()) < 80:
            raise ValueError(f"Spoken guide is missing or under 80 words: {title}")
        # Split the marker so this source file is not itself a key-shaped string.
        if _PHONE.search(script) or ("AI" + "za") in script:
            raise ValueError(f"Spoken guide contains a phone number or a key marker: {title}")
        guides[title] = script
    return guides
