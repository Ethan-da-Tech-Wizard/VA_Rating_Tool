# ==============================================================================
# PROGRAM:       vrt/app.py - Local percent check
# PROGRAMMER:    Magi 1 (grok)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Serve the percent check on 127.0.0.1 only. Any veteran or
#                person still serving can use it. Vietnam is one path, not the door.
#                Exam questions, notes, and the key file stay on this computer.
#                Gemini is not on this computer. Google runs only if the box is
#                checked, a key is stored here, and a name was typed.
# ==============================================================================
"""Local percent-check page for one computer.

The page binds to loopback only. The percent form is not saved.
Notes and keys stay in a folder outside this project. The helper does
not call Gemini unless the Google box is checked. It does not store a pay table.
"""

from __future__ import annotations

import html
import os
import secrets
from datetime import date
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse

from vrt.custom_voice_packs import resolve_guide_audio, save_recorded_clip
from vrt.guides import REQUIRED_TITLES, load_spoken_guides
from vrt.page_services import (
    PrivacyError,
    ask_helper,
    change_key,
    data_dir,
    exam_cards,
    key_file_present,
    read_notes,
    save_key,
    save_note,
)
from vrt.service_paths import PATH_CHOICES, PLACE_CHOICES, explain_service
from vrt.smc_and_presumptives import screen_smc_and_itf
from vrt.va_math import Disability, calculate_va_rating


# Sides the bilateral rule understands. Anything else is refused.
_LIMBS = {
    "none",
    "left_arm",
    "right_arm",
    "left_leg",
    "right_leg",
}
# Percents the rating schedule uses for this screen.
_PERCENTS = {0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100}
# Service paths and places live in vrt.service_paths. Vietnam is not the only path.
# The anyone path ignores a leftover place so the percent check is never blocked.
_ROW_COUNT = 6

# Locked percents this page must keep. They come from the printed VA sections.
# 60 combined with 30 is 72, and the final step makes that 70.
# 60, then 30, then 10 rounds each step to 75, and the final step makes that 80.
# Bilateral 60, 20, and two paired 10s is 74, and the final step makes that 70.
# Heart 50, paired knees 20 and 20, and one unpaired arm 50 is raw 85, then 90.
# The unpaired arm is not given the 10 percent factor.
# Two unrelated 40s are not the unemployability number rule.
# Both arms at 40 and 30 are, because section 4.16 includes the bilateral factor.
# Hypertension and MGUS are named in 38 U.S.C. section 1116.
# The regulation issue dated 2026-08-27 does not print those two names.
# This page says that. It does not drop the conditions.
# The helper route searches the shipped snapshots, then the coach.
# The coach drops a fake section number. The scrubber runs before Google.
# Symptom notes are not sent. The installer is still not on this page.


def bind_host(host: str) -> str:
    """Refuse any listen address except this computer's loopback.

    Args:
        host: Requested bind address.

    Returns:
        The only allowed host, 127.0.0.1.

    Raises:
        ValueError: The caller asked for a public or LAN address.
    """
    # 0.0.0.0 would show the page to other machines. That is not this program.
    if host != "127.0.0.1":
        raise ValueError("This program listens only on 127.0.0.1")
    return host


def _slug(title: str) -> str:
    """Turn a guide title into the URL piece.

    Args:
        title: Spoken-guide title.

    Returns:
        Lowercase hyphenated slug.
    """
    cleaned = "".join(ch.lower() if ch.isalnum() else "-" for ch in title)
    while "--" in cleaned:
        cleaned = cleaned.replace("--", "-")
    return cleaned.strip("-")


def _error(code: str, plain_message: str, fallback_hint: str) -> JSONResponse:
    """Build the plain error body from the HTTP contract.

    Args:
        code: Short machine code.
        plain_message: Sentence a person can read.
        fallback_hint: What still works.

    Returns:
        JSON response with ok false. Status is 400 unless the code says 403.
    """
    status = 403 if code == "bad_token" else 400
    return JSONResponse(
        status_code=status,
        content={
            "ok": False,
            "code": code,
            "plain_message": plain_message,
            "fallback_hint": fallback_hint,
        },
    )


def _disabilities_from_rows(rows: list[dict[str, Any]]) -> list[Disability]:
    """Turn form rows into rating records. Blank rows are skipped.

    Args:
        rows: Dicts with name, percent, limb, and body.

    Returns:
        Disability records for the calculator.

    Raises:
        ValueError: A percent or a side is not one of the allowed values.
    """
    items: list[Disability] = []
    for index, row in enumerate(rows, start=1):
        name = str(row.get("name", "")).strip()[:80]
        percent = int(row.get("percent", 0))
        limb = str(row.get("limb", "none"))
        body = str(row.get("body", "")).strip()[:40] or "general"
        # An empty row is the unused line on the form, not a zero-percent rating.
        if name == "" and percent == 0 and limb == "none":
            continue
        if percent not in _PERCENTS:
            raise ValueError("Each percent has to be a step of 10, from 0 to 100.")
        if limb not in _LIMBS:
            raise ValueError("Each side has to be none, an arm, or a leg.")
        items.append(
            Disability(
                id=str(index),
                name=name or "Condition",
                dc_code="",
                percent=percent,
                limb=limb,  # type: ignore[arg-type]
                body_system=body,
            )
        )
    return items


def _notes_for(
    items: list[Disability],
    flags: dict[str, Any],
    place: str,
    start: str,
    end: str,
    path: str = "anyone",
) -> list[str]:
    """Collect the plain sentences under the big percent.

    Args:
        items: Disabilities already checked.
        flags: Intent-to-file and daily-help answers.
        place: Place key, or empty. Ignored when the path is anyone.
        start: ISO start date, or empty.
        end: ISO end date, or empty.
        path: Service-path key. Empty means anyone, any era.

    Returns:
        Sentences. None of them contain a dollar amount.

    Raises:
        ValueError: A chosen path has one date, or the dates run backwards.
    """
    result = calculate_va_rating(items)
    notes = [
        f"The combined percent on the VA table is {result.combined_percent}.",
        result.bilateral_note,
        result.tdiu.plain_english_note,
    ]
    # SMC and intent-to-file reminders. The screener must not invent dollars.
    for alert in screen_smc_and_itf(items, flags):
        notes.append(f"{alert.title}. {alert.plain_english_summary}")
    chosen = path or "anyone"
    # The anyone path is the door. A leftover place must not block the percent.
    if chosen == "anyone":
        notes.extend(explain_service("anyone"))
    else:
        # Half-filled dates are an error. Both blank is allowed. The path module decides.
        start_date = date.fromisoformat(start) if start else None
        end_date = date.fromisoformat(end) if end else None
        notes.extend(explain_service(chosen, place, start_date, end_date))
    # A dollar sign would mean a hardcoded pay table. Stop rather than show it.
    for line in notes:
        if "$" in line:
            raise RuntimeError("A note contained a dollar amount. Pay tables are not stored here.")
    return notes


def _exam_html(cards: list[Any], feedback: Any) -> str:
    """Render exam questions. Examples are labeled so they are not a script.

    Args:
        cards: Question cards for the condition the veteran typed.
        feedback: Practice-answer check, or None.

    Returns:
        HTML for that section. The caller already chose the cards.
    """
    parts = [
        "<h2>Exam questions</h2>",
        "<p>Do not memorize an example that is not true. This program does not file a claim.</p>",
    ]
    for card in cards:
        # The example is a sample. It is not the veteran's day.
        parts.append(
            "<section>"
            f"<p><strong>{html.escape(card.plain_prompt)}</strong></p>"
            f"<p>{html.escape(card.why_va_asks)}</p>"
            f"<p>One way to tell the truth, only if it is your day: {html.escape(card.example_phrasing)}</p>"
            f"<p>{html.escape(card.cfr_ref)}</p>"
            "</section>"
        )
    if feedback is not None:
        parts.append(f"<p>{html.escape(feedback.helpful_reminder)}</p>")
        if feedback.missing_dimensions:
            missing = "".join(f"<li>{html.escape(line)}</li>" for line in feedback.missing_dimensions)
            parts.append(f"<ul>{missing}</ul>")
    return "".join(parts)


def _helper_html(response: Any) -> str:
    """Render the helper answer. Offline advice that is not a saved rule stays off.

    Args:
        response: Coach response from ask_helper.

    Returns:
        HTML. A fallback does not show the generic exam lines.
    """
    parts = [
        "<h2>Helper</h2>",
        f"<p>{html.escape(response.plain_english_summary)}</p>",
    ]
    if response.what_examiner_checks:
        items = "".join(f"<li>{html.escape(line)}</li>" for line in response.what_examiner_checks)
        parts.append(f"<ul>{items}</ul>")
    # Those extra lines are not quotes from the saved rule. Show them only after a grounded answer.
    if not response.offline_fallback_used:
        for line in response.how_to_describe_truthfully:
            parts.append(f"<p>{html.escape(line)}</p>")
    # A saved sentence is not a decision. The page says that on every helper result.
    parts.append("<p>A match is not a grant. A miss is not a denial.</p>")
    parts.append(f"<p>{html.escape(response.disclaimer)}</p>")
    return "".join(parts)


def _corpus_status() -> tuple[str | None, int]:
    """Read the real eCFR issue date and chunk count from resources/vrt_knowledge.db.

    Opens the SQLite corpus in read-only URI mode so status checks never
    create an empty database file or take a write lock while another request
    is updating or reading the bundled VA regulation corpus.

    Returns:
        Tuple of `(ecfr_issue_date, total_chunk_count)`. Returns `(None, 0)`
        when the database file is absent or unreadable.
    """
    import sqlite3
    from vrt.paths import resource_root

    # Resolve relative to package or frozen PyInstaller bundle root.
    db_path = resource_root() / "resources" / "vrt_knowledge.db"
    if not db_path.is_file():
        return None, 0
    # Use ?mode=ro URI so read-only media or concurrent readers never block.
    conn = sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True)
    try:
        # corpus_meta tracks the latest Title 38 eCFR snapshot date ingested.
        row = conn.execute("SELECT value FROM corpus_meta WHERE key = 'ecfr_issue_date'").fetchone()
        count = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        return (str(row[0]) if row else None), int(count)
    except sqlite3.Error:
        # Degrade gracefully if an older schema lacks corpus_meta.
        return None, 0
    finally:
        conn.close()


def _helper_doc_cards_html(question: str, chunk_ids: list[str]) -> str:
    """Render highlighted official 38 CFR / M21-1 document cards for retrieved citations.

    Shows veterans the exact regulatory paragraphs retrieved for their question
    without making any network requests or exposing raw file paths.

    Args:
        question: Veteran's plain-language question used to extract highlight terms.
        chunk_ids: Ordered chunk IDs returned by the helper pipeline.

    Returns:
        HTML section containing up to three bordered, highlighted document cards,
        or an empty string if no matching chunks exist in the local database.
    """
    import sqlite3
    from vrt.doc_viewer import build_doc_card
    from vrt.paths import resource_root
    from vrt.rag import CorpusChunk

    # Skip rendering the section when no citations were attached to the answer.
    if not chunk_ids:
        return ""
    res_dir = resource_root() / "resources"
    db_path = res_dir / "vrt_knowledge.db"
    if not db_path.is_file():
        return ""
    # Open read-only so concurrent helper requests cannot lock the knowledge DB.
    conn = sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    cards_html: list[str] = ["<h3>Official VA Documents Cited</h3>"]
    # Highlight up to four meaningful words (>= 4 chars) so key criteria stand out.
    terms = [w for w in question.split() if len(w) >= 4][:4]
    try:
        # Cap at three cards to keep the page readable for older veterans and screen readers.
        for cid in chunk_ids[:3]:
            row = conn.execute(
                "SELECT chunk_id, doc_type, cfr_ref, title, content, pdf_path, page_index, source_url, effective_date, sha256 FROM chunks WHERE chunk_id = ?",
                (cid,),
            ).fetchone()
            if row is None:
                continue
            # Rehydrate the full CorpusChunk dataclass required by doc_viewer.
            chunk = CorpusChunk(
                chunk_id=row["chunk_id"],
                doc_type=row["doc_type"],
                cfr_ref=row["cfr_ref"],
                title=row["title"],
                content=row["content"],
                pdf_path=row["pdf_path"],
                page_index=row["page_index"],
                source_url=row["source_url"],
                effective_date=row["effective_date"] or "",
                sha256=row["sha256"] or "",
            )
            # build_doc_card handles HTML escaping and <mark> highlight wrapping.
            card = build_doc_card(chunk, resources_dir=res_dir, highlight_phrases=terms)
            cards_html.append(
                '<div style="border:2px solid #222;padding:0.75rem;margin:0.75rem 0;background:#fafafa;">'
                f"<strong>{html.escape(card.cfr_ref)} — {html.escape(card.title)}</strong>"
                f"<div>{card.html_body}</div>"
                f'<p><small>Source: {html.escape(card.source_url)}</small></p>'
                "</div>"
            )
    finally:
        conn.close()
    # Return empty string if none of the cited IDs resolved in SQLite.
    return "".join(cards_html) if len(cards_html) > 1 else ""


def _key_html(token: str, rows: list[Any]) -> str:
    """Render masked keys and the buttons that change them.

    Args:
        token: Per-run token. It is not the key.
        rows: Key summaries. They do not contain the raw key.

    Returns:
        HTML forms. The passphrase is typed again. It is not stored in the page.
    """
    if not rows:
        return "<h2>Keys on this computer</h2><p>No key is active.</p>"
    parts = ["<h2>Keys on this computer</h2>"]
    for row in rows:
        state = "in use" if row.active else "saved"
        # The id is not the secret. The preview is the first four and last four characters.
        parts.append(
            "<form method=\"post\" action=\"/keys\">"
            f"<input type=\"hidden\" name=\"token\" value=\"{html.escape(token)}\">"
            f"<input type=\"hidden\" name=\"key_id\" value=\"{html.escape(row.key_id)}\">"
            f"<p>{html.escape(row.label)} {html.escape(row.masked_preview)} ({state})</p>"
            "<p><label>Passphrase <input type=\"password\" name=\"passphrase\" autocomplete=\"off\"></label></p>"
            "<p><button type=\"submit\" name=\"action\" value=\"use\">Use this key</button> "
            "<button type=\"submit\" name=\"action\" value=\"remove\">Remove this key</button></p>"
            "</form>"
        )
    return "".join(parts)


def _note_html(rows: list[Any]) -> str:
    """Render notes that were just read from this computer.

    Args:
        rows: Vault rows. The note text is the veteran's own words.

    Returns:
        HTML list. An empty list says no note was stored for that lookup.
    """
    if not rows:
        return "<h2>Notes on this computer</h2><p>No note is stored for that lookup.</p>"
    items = "".join(
        f"<li>{html.escape(row.log_date)} {html.escape(row.condition_tag)}: {html.escape(row.notes)}</li>"
        for row in rows
    )
    return f"<h2>Notes on this computer</h2><ul>{items}</ul>"


# One welcome recording. The pack and the slug are fixed.
# A filename cannot choose a folder outside the data directory.
# Eight megabytes is the cap for that one clip.
# The page does not speak when it opens. Hear starts one voice.
# Computer voice uses speechSynthesis once. A person's voice uses one audio element.
# No voice leaves the words on the screen. Piper is not loaded here.
# The Lessac voice is not a choice on this page.
_VOICE_PACK = "person"
_VOICE_SLUG = "welcome"
_VOICE_LIMIT = 8_000_000
_VOICE_TYPES = {
    ".wav": "audio/wav",
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
    ".mp4": "audio/mp4",
    ".ogg": "audio/ogg",
    ".webm": "audio/webm",
}


def _clip_suffix(filename: str) -> str:
    """Return the lowercase file suffix, including the dot.

    Args:
        filename: The name the browser sent. It is not used as a path.

    Returns:
        The suffix, or an empty string when the name has no dot.
    """
    # The last dot is the format. Anything before it stays out of the folder name.
    dot = filename.rfind(".")
    if dot < 0:
        return ""
    return filename[dot:].lower()


def _person_voice_tag(token: str) -> str:
    """Build the one audio element for a saved human recording.

    Args:
        token: Per-run token. The recording URL will not work without it.

    Returns:
        An audio tag. It has no address until a recording is on this computer.
    """
    try:
        # Missing data folder or a refused project path leaves the player empty.
        found = resolve_guide_audio(data_dir(), _VOICE_PACK, _VOICE_SLUG)
    except (RuntimeError, OSError):
        found = None
    if found is None:
        return '<audio id="person-voice" preload="none"></audio>'
    voice_url = html.escape(
        f"/voice/{_VOICE_PACK}/{_VOICE_SLUG}?token={token}",
        quote=True,
    )
    return f'<audio id="person-voice" preload="none" src="{voice_url}"></audio>'


def _page(
    token: str,
    guides: dict[str, str],
    message: str = "",
    notes: list[str] | None = None,
    extra: str = "",
) -> str:
    """Render the one page. The same words are on the screen for the Hear button.

    Args:
        token: Per-run token required on every submit.
        guides: Spoken scripts.
        message: A plain error, or empty.
        notes: Result sentences, or empty.
        extra: Exam, helper, key, or note HTML already escaped by the builders.

    Returns:
        HTML document.
    """
    # Escape every script before it touches HTML. The words are ours, the rule stays.
    welcome = html.escape(guides["First time the program opens"])
    percent_guide = html.escape(guides["Check my percents"])
    helper = html.escape(guides["Ask a question"])
    rows_html: list[str] = []
    for number in range(1, _ROW_COUNT + 1):
        # Each row is a condition. Empty rows are ignored on submit.
        options = "".join(
            f'<option value="{step}">{step}</option>' for step in sorted(_PERCENTS)
        )
        sides = (
            '<option value="none">Not a pair</option>'
            '<option value="left_arm">Left arm</option>'
            '<option value="right_arm">Right arm</option>'
            '<option value="left_leg">Left leg</option>'
            '<option value="right_leg">Right leg</option>'
        )
        rows_html.append(
            '<p class="cond-row">'
            f'<label>Condition {number} <input name="name_{number}" maxlength="80"></label> '
            f'<label>Percent <select name="percent_{number}">{options}</select></label> '
            f'<label>Side <select name="limb_{number}">{sides}</select></label> '
            f'<label class="nowrap">Body area <input name="body_{number}" maxlength="40"></label>'
            "</p>"
        )
    # Path first, then place. The first path needs no country and no era.
    path_options = "".join(
        f'<option value="{html.escape(key)}">{html.escape(label)}</option>'
        for key, label in PATH_CHOICES
    )
    place_options = "".join(
        f'<option value="{html.escape(key)}">{html.escape(label)}</option>'
        for key, label in PLACE_CHOICES
    )
    # The result is a list of sentences. The big percent is the first sentence.
    note_html = ""
    if notes:
        # Show the result in the same reading order the voice will use.
        items = "".join(f"<li>{html.escape(line)}</li>" for line in notes)
        note_html = f"<h2>Result</h2><ul>{items}</ul>"
    problem = f"<p class=\"problem\">{html.escape(message)}</p>" if message else ""
    # The token is already escaped in the percent form. The same value is reused below.
    safe_token = html.escape(token)
    # One player. Built after the token so the recording URL can check it.
    voice_tag = _person_voice_tag(token)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>VA Rating Tool</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif; font-size: 22px; line-height: 1.5; max-width: 52rem; margin: 1rem auto; padding: 0 1rem; background: #fff; color: #111; }}
button, input, select {{ font-size: 22px; min-height: 48px; vertical-align: middle; }}
input[type="checkbox"] {{ width: 28px; height: 28px; min-height: 28px; vertical-align: middle; margin-right: 0.4rem; }}
button {{ padding: 0.45rem 0.9rem; cursor: pointer; }}
.cond-row {{ padding: 0.4rem 0; border-bottom: 1px solid #ddd; }}
.nowrap {{ white-space: nowrap; }}
.problem {{ background: #fff3cd; padding: 0.6rem; border: 1px solid #997404; }}
</style>
</head>
<body data-token="{safe_token}">
<!-- Large type. One column. No account. The percent form is not stored. -->
<h1>VA Rating Tool</h1>
<p id="welcome">{welcome}</p>
<p>
<button type="button" id="hear">Hear</button>
<button type="button" id="slower">Slower</button>
<button type="button" id="pause">Pause</button>
<button type="button" id="again">Again</button>
<button type="button" id="print">Print this page</button>
</p>
<h2>Who speaks</h2>
<p>Opening this page does not speak. Tap Hear once. If the same words start again, another copy of this page is also speaking. Close that copy.</p>
<p id="voice-note"></p>
<p>
<label><input type="radio" name="voice-mode" value="computer" checked> Computer voice</label>
<label><input type="radio" name="voice-mode" value="person"> A person's voice</label>
<label><input type="radio" name="voice-mode" value="off"> No voice</label>
</p>
<p>The computer voice can be annoying. You, or someone with you, can speak this guide instead. The recording stays on this computer. It is not sent to Google.</p>
<form method="post" action="/voice" enctype="multipart/form-data">
<input type="hidden" name="token" value="{safe_token}">
<p><label>Recording <input type="file" name="clip" accept=".wav,.mp3,.m4a,.mp4,.ogg,.webm,audio/*"></label></p>
<p><button type="submit">Save this voice on this computer</button></p>
</form>
<p>
<button type="button" id="record-voice">Record my voice</button>
<button type="button" id="stop-record">Stop recording</button>
</p>
{voice_tag}
<p><strong>Gemini does not run on this computer.</strong> The helper needs the internet and a key. It calls Google only if you check the box, a key is saved here, and you type a name to keep off the internet. Until then it shows a saved rule from this copy, and only when that rule is in the copy.</p>
{problem}
{note_html}
{extra}
<h2>Check my percents</h2>
<p><strong>This check is for anyone who served, or is still serving.</strong> You do not have to have served in Vietnam. Women and men use the same check. The National Guard and the Reserve use the same check. Pick a service path only if you want that list.</p>
<p>{percent_guide}</p>
<form method="post" action="/">
<input type="hidden" name="token" value="{html.escape(token)}">
{''.join(rows_html)}
<p><label><input type="checkbox" name="has_intent" value="yes"> I already filed an intent to file</label></p>
<p><label><input type="checkbox" name="needs_help" value="yes"> I need regular help with dressing, bathing, eating, or staying safe</label></p>
<p><label>Service path <select name="path">{path_options}</select></label></p>
<p><label>Place, if this path uses one <select name="place">{place_options}</select></label></p>
<p><label>There from <input type="date" name="start"></label> <label>until <input type="date" name="end"></label></p>
<p><button type="submit">Check my percents</button></p>
</form>
<h2>Exam questions</h2>
<p>These questions stay on this computer. Do not memorize an example that is not true. This program does not file a claim.</p>
<form method="post" action="/exam">
<input type="hidden" name="token" value="{safe_token}">
<p><label>Condition <input name="condition" maxlength="80"></label></p>
<p><label>Practice answer, if you want a check <input name="practice" maxlength="400"></label></p>
<p><button type="submit">Show the exam questions</button></p>
</form>
<h2>Print an appointment sheet</h2>
<p>Type your own words. This page will not write the story for you. Nothing is sent out. This program does not file.</p>
<form method="post" action="/packet">
<input type="hidden" name="token" value="{safe_token}">
<p><label>Condition <input name="condition" maxlength="80"></label></p>
<p><label>When it started, in your own words <input name="started" maxlength="500"></label></p>
<p><label>What happens on an ordinary day <input name="daily" maxlength="500"></label></p>
<p><label>Worst-day symptoms and limits <input name="facts" maxlength="500"></label></p>
<p><button type="submit">Make my printable sheet</button></p>
</form>
<h2>Ask a question</h2>
<p>{helper}</p>
<p>This program does not file a claim, diagnose you, or tell you to exaggerate.</p>
<form method="post" action="/helper">
<input type="hidden" name="token" value="{safe_token}">
<p><label>Question <input name="question" maxlength="240"></label></p>
<p><label>Names to keep off the internet <input name="names" maxlength="200" autocomplete="off"></label></p>
<p><label><input type="checkbox" name="use_google" value="yes"> I am online and this question may go to Google</label></p>
<p><label>Passphrase, only if you checked the box <input type="password" name="passphrase" autocomplete="off"></label></p>
<p><button type="submit">Ask</button></p>
</form>
<form method="post" action="/rag/update">
<input type="hidden" name="token" value="{safe_token}">
<p><button type="submit">Check for VA Rule Updates (Needs Internet)</button></p>
</form>
<h2>Key on this computer</h2>
<p>The key stays in a file outside this project. The page shows the first four and last four characters.</p>
<form method="post" action="/keys">
<input type="hidden" name="token" value="{safe_token}">
<p><label>Passphrase <input type="password" name="passphrase" autocomplete="off"></label></p>
<p><label>Name for the key <input name="label" maxlength="40"></label></p>
<p><label>Key <input type="password" name="raw_key" autocomplete="off"></label></p>
<p><label><input type="checkbox" name="tier" value="paid"> This is a paid key</label></p>
<p><button type="submit" name="action" value="add">Save key on this computer</button>
<button type="submit" name="action" value="off">Turn the helper off</button></p>
</form>
<h2>Notes on this computer</h2>
<p>Notes stay in the file on this computer. They are not sent to Google.</p>
<form method="post" action="/notes">
<input type="hidden" name="token" value="{safe_token}">
<p><label>Passphrase <input type="password" name="passphrase" autocomplete="off"></label></p>
<p><label>Condition <input name="condition" maxlength="80"></label></p>
<p><label>Date <input type="date" name="log_date"></label></p>
<p><label>Pain from 0 to 10 <input name="pain_score" value="0" maxlength="2"></label></p>
<p><label><input type="checkbox" name="flare_up" value="yes"> This was a flare-up</label></p>
<p><label>What happened <input name="notes" maxlength="400"></label></p>
<p><button type="submit" name="action" value="save">Save note</button>
<button type="submit" name="action" value="read">Read notes</button></p>
</form>
<script>
var channel = null;
try {{ channel = new BroadcastChannel("vrt-one-voice"); }} catch (err) {{ channel = null; }}
var speaker = String(Math.random());
function stopVoices() {{
  if (window.speechSynthesis) window.speechSynthesis.cancel();
  var player = document.getElementById("person-voice");
  if (player) player.pause();
}}
if (channel) {{
  channel.onmessage = function (event) {{
    if (!event.data || event.data.who === speaker) return;
    stopVoices();
  }};
}}
function chosenMode() {{
  var picked = document.querySelector("input[name='voice-mode']:checked");
  return picked ? picked.value : "computer";
}}
var savedMode = localStorage.getItem("vrt-voice-mode");
if (!savedMode && localStorage.getItem("vrt-quiet") === "1") savedMode = "off";
if (savedMode !== "person" && savedMode !== "off") savedMode = "computer";
var modeInput = document.querySelector("input[name='voice-mode'][value='" + savedMode + "']");
if (modeInput) modeInput.checked = true;
Array.prototype.forEach.call(document.querySelectorAll("input[name='voice-mode']"), function (input) {{
  input.addEventListener("change", function () {{
    localStorage.setItem("vrt-voice-mode", chosenMode());
    stopVoices();
  }});
}});
function speakOnce(rateVal, restart) {{
  var mode = chosenMode();
  localStorage.setItem("vrt-voice-mode", mode);
  stopVoices();
  if (channel) channel.postMessage({{ who: speaker }});
  var note = document.getElementById("voice-note");
  if (mode === "off") {{
    if (note) note.textContent = "No voice. The words stay on the screen.";
    return;
  }}
  if (mode === "person") {{
    var person = document.getElementById("person-voice");
    if (person && person.getAttribute("src")) {{
      if (restart) person.currentTime = 0;
      person.playbackRate = rateVal && rateVal < 0.8 ? 0.75 : 1.0;
      person.play();
      return;
    }}
    if (note) note.textContent = "No recording yet. The words stay on the screen.";
    return;
  }}
  if (!window.speechSynthesis) return;
  var utter = new SpeechSynthesisUtterance(document.getElementById("welcome").innerText);
  utter.rate = rateVal || 0.9;
  window.speechSynthesis.speak(utter);
}}
document.getElementById("hear").addEventListener("click", function () {{ speakOnce(0.9, false); }});
document.getElementById("slower").addEventListener("click", function () {{ speakOnce(0.7, false); }});
document.getElementById("pause").addEventListener("click", stopVoices);
document.getElementById("again").addEventListener("click", function () {{ speakOnce(0.9, true); }});
document.getElementById("print").addEventListener("click", function () {{ window.print(); }});
var recordButton = document.getElementById("record-voice");
var stopButton = document.getElementById("stop-record");
var recorder = null;
if (recordButton && stopButton) {{
  stopButton.disabled = true;
  recordButton.addEventListener("click", function () {{
    var note = document.getElementById("voice-note");
    if (!navigator.mediaDevices || !window.MediaRecorder) {{
      if (note) note.textContent = "This browser cannot record. Choose a sound file instead. The words stay on the screen.";
      return;
    }}
    navigator.mediaDevices.getUserMedia({{ audio: true }}).then(function (stream) {{
      var mime = "";
      if (MediaRecorder.isTypeSupported("audio/mp4")) mime = "audio/mp4";
      else if (MediaRecorder.isTypeSupported("audio/webm")) mime = "audio/webm";
      else if (MediaRecorder.isTypeSupported("audio/ogg")) mime = "audio/ogg";
      recorder = mime ? new MediaRecorder(stream, {{ mimeType: mime }}) : new MediaRecorder(stream);
      var chunks = [];
      recorder.ondataavailable = function (event) {{
        if (event.data && event.data.size) chunks.push(event.data);
      }};
      recorder.onstop = function () {{
        stream.getTracks().forEach(function (track) {{ track.stop(); }});
        var kind = recorder.mimeType || mime || "audio/webm";
        var ext = ".webm";
        if (kind.indexOf("mp4") >= 0) ext = ".mp4";
        if (kind.indexOf("ogg") >= 0) ext = ".ogg";
        var body = new FormData();
        body.append("token", document.body.getAttribute("data-token") || "");
        body.append("clip", new Blob(chunks, {{ type: kind }}), "welcome" + ext);
        fetch("/voice", {{ method: "POST", body: body }}).then(function (response) {{
          return response.text();
        }}).then(function (text) {{
          if (text.indexOf("Your voice is saved") >= 0) {{
            localStorage.setItem("vrt-voice-mode", "person");
            window.location.reload();
          }} else if (note) note.textContent = "The recording was not saved. The words stay on the screen.";
        }});
      }};
      recorder.start();
      stopButton.disabled = false;
    }}).catch(function () {{
      if (note) note.textContent = "The microphone did not start. Choose a sound file instead. The words stay on the screen.";
    }});
  }});
  stopButton.addEventListener("click", function () {{
    if (recorder && recorder.state === "recording") recorder.stop();
  }});
}}
</script>
</body>
</html>
"""


# The form posts back to this same page. JSON is for the status check.
# A bad token returns a sentence, not a stack trace.
# A blank form returns "Type at least one condition."
# Dates use the ISO calendar input. A backwards range is an error from the screener.
# A service path with one date asks for both dates. The anyone path ignores a place.
# The status route stays OFFLINE_ONLY. It does not open the key file.
# Guide audio is one voice. The page does not speak when it opens.
# Hear starts the computer voice, a saved person's recording, or nothing.
# A second copy in the same browser is told to stop. This server does not ship a voice file.
# Lessac stays out. Piper is not bundled on this page.
# Pay dollars stay off this page. The VA table changes, and a stale dollar is a harm.
# The percent form is not written to a log, a database, or the project folder.
# Exam questions are rendered from the walkthrough decks. They are not a script to memorize.
# The helper searches the JSON snapshots in resources/. It does not download an embedding file.
# The Google box is the only switch that can reach the coach's caller.
# No name list means the coach returns before that caller. The page test locks that stop.
# A passphrase is typed into the form and is not copied back into the HTML.
# The raw key is stored only by the key manager, in a folder outside this repo.
# A key file path inside this repo raises before any write.
# The masked line is the first four and last four characters of the key.
# Notes go to the vault file in that same outside folder. They are not a coach argument.
# A wrong vault passphrase closes the database and the note text is not rendered.
# Print uses the browser print box. This process does not build a PDF.
# Hear and Pause share one player. Speech starts only after Hear.
# A person's recording is saved under voice_packs/person/welcome.
# The recording route refuses a missing token and a file over the size cap.
# The duplicate coach in vrt/gemini_coach.py is not imported here.
# Symptom diary text is never passed as symptom_notes on the helper call.
# A dollar sign in a question, a note, a key name, or a condition stops that post.
# The token is compared as a string. A missing token is the same as a wrong one.
# Loopback is the only bind address. 0.0.0.0 is rejected before uvicorn listens.
# The welcome sentence is the same text the Hear button speaks.
# The voice choice is a browser flag. This server does not store that choice.
# An older quiet flag still means no voice. The page does not speak on open either way.
# The combined percent sentence is built by the rating function, then escaped.
# Service-path sentences come from explain_service. This file does not reword the lists.
# National Guard and Reserve use the same percent rows as active duty.
# Women and men use the same percent rows. The page says that in the first section.
# A leftover place on the anyone path is ignored inside _notes_for.
# Half-filled dates are parsed only for the other paths.
# The JSON calculator and the form calculator call the same _notes_for function.
# Guide slugs are built from the required titles. A missing slug is a plain error.
# The process token is minted once in create_app and compared on every post.
def create_app() -> FastAPI:
    """Build the local app. A new token is minted every time the process starts.

    Returns:
        FastAPI app bound by the caller to 127.0.0.1.
    """
    app = FastAPI(title="VA Rating Tool", docs_url=None, redoc_url=None)
    # The token never leaves this process except inside the page served to localhost.
    app.state.token = secrets.token_urlsafe(24)
    app.state.guides = load_spoken_guides()
    # Tests put a fake caller here. The running page leaves it empty, so Google is the real caller.
    app.state.llm_caller = None

    @app.get("/", response_class=HTMLResponse)
    def home() -> HTMLResponse:
        """Show the percent check. Nothing is saved."""
        return HTMLResponse(_page(app.state.token, app.state.guides))

    @app.get("/favicon.ico")
    def favicon() -> HTMLResponse:
        """Return empty 204 so browsers never log a 404 favicon console error."""
        return HTMLResponse("", status_code=204)

    @app.get("/api/rag/search")
    def rag_search(q: str = "") -> JSONResponse:
        """Search the local FTS5 VA corpus (vrt_knowledge.db) when present.

        Runs completely offline against the bundled SQLite FTS5 index and
        returns top-5 matching 38 CFR / M21-1 / PACT Act metadata records.

        Args:
            q: Free-text or Diagnostic Code query string (e.g. ``6260``).

        Returns:
            JSONResponse with ``ok`` flag and list of matching ``hits``.
        """
        import sqlite3
        from vrt.paths import resource_root
        from vrt.rag import search_corpus

        # Trim whitespace and short-circuit empty queries without touching SQLite.
        clean_q = q.strip()
        if not clean_q:
            return JSONResponse({"ok": True, "hits": []})
        db_path = resource_root() / "resources" / "vrt_knowledge.db"
        if not db_path.is_file():
            return JSONResponse({"ok": True, "hits": [], "note": "Local corpus DB not built yet."})
        # Open in read-only URI mode so concurrent searches stay lock-free.
        conn = sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            # Cap at top 5 hits to keep API responses fast and focused.
            hits = search_corpus(clean_q, conn, top_k=5)
        finally:
            conn.close()
        return JSONResponse({
            "ok": True,
            "hits": [
                {"chunk_id": h.chunk_id, "cfr_ref": h.cfr_ref, "title": h.title, "source_url": h.source_url}
                for h in hits
            ],
        })

    @app.get("/api/status")
    def status() -> dict[str, Any]:
        """Tell the truth about what this copy can do.

        Reports local bundled 38 CFR corpus metadata alongside honest capability
        flags without opening the encrypted key file or making network calls.

        Returns:
            Dictionary describing offline mode, key presence, and corpus stats.
        """
        # Read eCFR issue date and chunk total from local SQLite only.
        c_date, c_count = _corpus_status()
        return {
            "ok": True,
            "mode": "OFFLINE_ONLY",
            "has_key": False,
            "key_file_present": key_file_present(),
            "key_tier": None,
            "stt_ready": False,
            "tts_ready": False,
            "vec_ready": False,
            "corpus_date": c_date,
            "corpus_chunks": c_count,
            "plain_message": (
                "The helper needs the internet and a key. Gemini does not run on this computer. "
                "This check does not open the key file."
            ),
        }

    @app.get("/api/guides/{slug}")
    def guide(slug: str) -> JSONResponse:
        """Return one spoken script by its slug.

        Args:
            slug: URL-safe guide identifier derived from REQUIRED_TITLES.

        Returns:
            JSONResponse with guide title and script text, or 400 error payload.
        """
        for title in REQUIRED_TITLES:
            if _slug(title) == slug:
                return JSONResponse({"ok": True, "title": title, "script": app.state.guides[title], "has_audio": False})
        return _error("missing_guide", "That guide is not on this page.", "Use Hear on the home page.")

    @app.post("/api/rating/calculate")
    async def calculate(request: Request) -> JSONResponse:
        """Run the percent check from JSON. The token header is required.

        Args:
            request: JSON payload with disabilities, flags, and optional service dates.

        Returns:
            JSONResponse containing computed VA combined rating notes.
        """
        # Require per-run token header so local browser scripts cannot cross-post.
        if request.headers.get("x-vrt-token") != app.state.token:
            return _error("bad_token", "This page was opened again. Refresh it and try once more.", "The percent check is still on this computer.")
        payload = await request.json()
        try:
            items = _disabilities_from_rows(payload.get("disabilities") or [])
            if not items:
                raise ValueError("Type at least one condition.")
            flags = {
                "has_active_itf": bool(payload.get("has_intent")),
                "needs_adl_help_or_bedridden": bool(payload.get("needs_help")),
            }
            notes = _notes_for(
                items,
                flags,
                str(payload.get("place") or ""),
                str(payload.get("start") or ""),
                str(payload.get("end") or ""),
                str(payload.get("path") or "anyone"),
            )
        except (ValueError, TypeError) as exc:
            return _error("bad_input", str(exc), "You can change the numbers and check again. Nothing was saved.")
        return JSONResponse({"ok": True, "notes": notes})

    @app.post("/", response_class=HTMLResponse)
    async def home_post(request: Request) -> HTMLResponse:
        """Run the percent check from the form. Nothing is written to disk."""
        form = await request.form()
        if form.get("token") != app.state.token:
            page = _page(app.state.token, app.state.guides, message="This page was opened again. Refresh it and try once more.")
            return HTMLResponse(page, status_code=403)
        rows = []
        for number in range(1, _ROW_COUNT + 1):
            rows.append(
                {
                    "name": form.get(f"name_{number}", ""),
                    "percent": form.get(f"percent_{number}", "0"),
                    "limb": form.get(f"limb_{number}", "none"),
                    "body": form.get(f"body_{number}", ""),
                }
            )
        try:
            items = _disabilities_from_rows(rows)
            if not items:
                raise ValueError("Type at least one condition.")
            flags = {
                "has_active_itf": form.get("has_intent") == "yes",
                "needs_adl_help_or_bedridden": form.get("needs_help") == "yes",
            }
            notes = _notes_for(
                items,
                flags,
                str(form.get("place") or ""),
                str(form.get("start") or ""),
                str(form.get("end") or ""),
                str(form.get("path") or "anyone"),
            )
            message = ""
        except (ValueError, TypeError) as exc:
            notes = []
            message = str(exc)
        return HTMLResponse(_page(app.state.token, app.state.guides, message=message, notes=notes))

    def _refused(form: Any) -> bool:
        """Return True when the form token is not the one minted for this process.

        Args:
            form: Posted form fields.

        Returns:
            True when the token is missing or stale.
        """
        return form.get("token") != app.state.token

    def _show(message: str = "", extra: str = "", status_code: int = 200) -> HTMLResponse:
        """Render the full page with one plain message and one extra block.

        Args:
            message: Error sentence, or empty.
            extra: Escaped HTML from a section builder.
            status_code: 200, or 403 when the token is stale.

        Returns:
            The same page the veteran already has open.
        """
        page = _page(app.state.token, app.state.guides, message=message, extra=extra)
        return HTMLResponse(page, status_code=status_code)

    @app.post("/exam", response_class=HTMLResponse)
    async def exam(request: Request) -> HTMLResponse:
        """Show exam questions for one condition. Nothing is sent out."""
        form = await request.form()
        if _refused(form):
            return _show("This page was opened again. Refresh it and try once more.", status_code=403)
        try:
            cards, feedback = exam_cards(str(form.get("condition") or ""), str(form.get("practice") or ""))
            extra = _exam_html(cards, feedback)
            message = ""
        except (ValueError, RuntimeError) as exc:
            extra = ""
            message = str(exc)
        return _show(message, extra)

    @app.post("/helper", response_class=HTMLResponse)
    async def helper(request: Request) -> HTMLResponse:
        """Search the shipped rules. Call Google only when the box, key, and name are present."""
        form = await request.form()
        if _refused(form):
            return _show("This page was opened again. Refresh it and try once more.", status_code=403)
        names = [part.strip() for part in str(form.get("names") or "").split(",") if part.strip()]
        try:
            q_text = str(form.get("question") or "")
            result = ask_helper(
                q_text,
                names,
                form.get("use_google") == "yes",
                str(form.get("passphrase") or ""),
                app.state.llm_caller,
            )
            extra = _helper_html(result) + _helper_doc_cards_html(q_text, list(result.cited_chunk_ids))
            message = ""
        except PrivacyError:
            # The scrubber still saw a high-risk identifier. Do not show a stack trace.
            extra = ""
            message = "That question still has a number this program will not send. Gemini was not called."
        except (ValueError, RuntimeError) as exc:
            extra = ""
            message = str(exc)
        return _show(message, extra)

    @app.post("/keys", response_class=HTMLResponse)
    async def keys(request: Request) -> HTMLResponse:
        """Save, choose, or remove a key. The raw key is not written back onto the page.

        Args:
            request: Form submission with CSRF token, action, passphrase, and optional key fields.

        Returns:
            Rendered local page showing updated masked key summaries or a plain error.
        """
        form = await request.form()
        # Reject stale or cross-origin form posts without matching per-run token.
        if _refused(form):
            return _show("This page was opened again. Refresh it and try once more.", status_code=403)
        action = str(form.get("action") or "")
        passphrase = str(form.get("passphrase") or "")
        try:
            if action == "add":
                # Default to free tier unless the user explicitly checked the paid option.
                tier = "paid" if form.get("tier") == "paid" else "free"
                rows = save_key(str(form.get("label") or ""), str(form.get("raw_key") or ""), passphrase, tier)
            else:
                rows = change_key(action, str(form.get("key_id") or ""), passphrase)
            extra = _key_html(app.state.token, rows)
            message = ""
        except KeyError:
            extra = ""
            message = "That key is not on this computer."
        except (ValueError, RuntimeError) as exc:
            extra = ""
            message = str(exc)
        return _show(message, extra)

    @app.post("/notes", response_class=HTMLResponse)
    async def notes_route(request: Request) -> HTMLResponse:
        """Save or read a note on this computer. The note is not sent to Google.

        Args:
            request: Form submission containing action (save/read), passphrase, and diary fields.

        Returns:
            Rendered local page displaying decrypted notes or a safe validation message.
        """
        form = await request.form()
        if _refused(form):
            return _show("This page was opened again. Refresh it and try once more.", status_code=403)
        try:
            # Validate pain score as a plain integer string before calling the vault.
            pain_text = str(form.get("pain_score") or "0").strip()
            if not pain_text.isdigit():
                raise ValueError("Type a pain number from 0 to 10.")
            pain_score = int(pain_text)
            condition = str(form.get("condition") or "")
            passphrase = str(form.get("passphrase") or "")
            if form.get("action") == "read":
                rows = read_notes(condition, passphrase)
            else:
                rows = save_note(
                    condition,
                    str(form.get("log_date") or ""),
                    pain_score,
                    form.get("flare_up") == "yes",
                    str(form.get("notes") or ""),
                    passphrase,
                )
            extra = _note_html(rows)
            message = ""
        except (ValueError, RuntimeError) as exc:
            extra = ""
            message = str(exc)
        return _show(message, extra)

    @app.post("/voice", response_class=HTMLResponse)
    async def save_voice(request: Request) -> HTMLResponse:
        """Save one recording of the welcome guide on this computer.

        The pack name and the guide name are fixed. The filename is only
        a format check. The recording is not sent to Google.

        Args:
            request: Multipart form with the page token and one clip.

        Returns:
            The same page, with a plain sentence about the save.
        """
        form = await request.form()
        upload = form.get("clip")
        try:
            if _refused(form):
                return _show("This page was opened again. Refresh it and try once more.", status_code=403)
            filename = str(getattr(upload, "filename", "") or "")
            read = getattr(upload, "read", None)
            if not filename or read is None:
                return _show("Choose a recording first. The words stay on the screen.")
            # Read one byte past the cap so a huge file is refused before it is stored.
            raw = await read(_VOICE_LIMIT + 1)
            if len(raw) > _VOICE_LIMIT:
                return _show("That recording is too big. Keep it under 8 MB. The words stay on the screen.")
            try:
                save_recorded_clip(data_dir(), _VOICE_PACK, _VOICE_SLUG, raw, _clip_suffix(filename))
            except (ValueError, RuntimeError) as exc:
                return _show(str(exc))
            return _show("Your voice is saved on this computer. Choose A person's voice, then tap Hear once.")
        finally:
            # Close the spool or Windows keeps the temp file open, as the vault bug did.
            closer = getattr(upload, "close", None)
            if closer is not None:
                closed = closer()
                if hasattr(closed, "__await__"):
                    await closed

    @app.get("/voice/{pack}/{slug}", response_model=None)
    def read_voice(pack: str, slug: str, token: str = "") -> FileResponse | HTMLResponse:
        """Play the one saved recording. A wrong token gets no audio.

        Args:
            pack: Must be the fixed pack name.
            slug: Must be the fixed welcome slug.
            token: Per-run token from the page.

        Returns:
            The audio file, or a plain sentence.
        """
        if token != app.state.token:
            return HTMLResponse("This page was opened again. Refresh it and try once more.", status_code=403)
        # Only the welcome clip is served. Other names are not a file browser.
        if pack != _VOICE_PACK or slug != _VOICE_SLUG:
            return HTMLResponse("That voice name is not allowed.", status_code=400)
        try:
            found = resolve_guide_audio(data_dir(), pack, slug)
        except (RuntimeError, OSError):
            found = None
        if found is None:
            return HTMLResponse("No recording is saved for that guide. The words stay on the screen.", status_code=404)
        media = _VOICE_TYPES.get(found.suffix.lower(), "application/octet-stream")
        return FileResponse(found, media_type=media)

    @app.post("/packet", response_class=HTMLResponse)
    async def packet(request: Request) -> HTMLResponse:
        """Print a sheet that repeats only the words this person typed.

        Args:
            request: Form with the page token, a condition, and optional notes.

        Returns:
            The sheet, or a sentence asking them to type their own words.
        """
        from vrt.packet_builder import build_cp_cheat_sheet_html, build_lay_statement_text
        from vrt.page_services import refuse_dollars

        form = await request.form()
        if _refused(form):
            return _show("This page was opened again. Refresh it and try once more.", status_code=403)
        cond = str(form.get("condition") or "").strip()
        # The older box is still named facts. started and daily are the other boxes.
        facts = str(form.get("facts") or "").strip()
        started = str(form.get("started") or "").strip()
        daily = str(form.get("daily") or "").strip()
        # worst is accepted from an older post. The form uses facts for that line.
        worst = str(form.get("worst") or "").strip()
        try:
            # A dollar sign is a pay amount. Pay tables are not stored here.
            for field in (cond, facts, started, daily, worst):
                refuse_dollars(field)
        except RuntimeError as exc:
            return _show(str(exc))
        if not cond:
            return _show("Type the condition name first.")
        # An empty story must not be filled in with a service sentence they did not type.
        if not any((facts, started, daily, worst)):
            return _show("Type your own words. This page will not write the story for you.")
        blank = "You left this blank."
        # The single older box is the worst-day line when the newer box is empty.
        worst_text = worst or facts or blank
        notes = facts or worst or daily or started
        sheet_html = build_cp_cheat_sheet_html(
            cond,
            {"My Notes": notes},
            ["Only the words you typed are on this sheet."],
        )
        lay_text = build_lay_statement_text(
            cond,
            started or blank,
            daily or blank,
            worst_text,
        )
        preview = (
            "<h2>Your Printable Appointment Sheet</h2>"
            "<p><button type=\"button\" onclick=\"window.print()\">Print this sheet now</button></p>"
            f"{sheet_html}"
            "<h3>Lay Statement Draft (VA Form 21-4138 Style)</h3>"
            f"<pre style=\"white-space:pre-wrap;font-size:20px;\">{html.escape(lay_text)}</pre>"
        )
        return _show("", preview)

    @app.post("/rag/update", response_class=HTMLResponse)
    async def rag_update(request: Request) -> HTMLResponse:
        """Refresh the local VA rules database from eCFR & Federal Register."""
        from vrt.paths import is_writable_dir, resource_root
        from vrt.rag_updater import run_perpetual_update

        form = await request.form()
        if _refused(form):
            return _show("This page was opened again. Refresh it and try once more.", status_code=403)
        res_dir = resource_root() / "resources"
        # Frozen .app / Program Files bundles may be read-only; refuse gracefully instead of crashing.
        if not is_writable_dir(res_dir):
            return _show(
                "This bundled app folder is read-only. Your built-in VA rules still work offline; "
                "install the latest app update or run in a writable folder to download rule updates."
            )
        try:
            summary = run_perpetual_update(res_dir / "vrt_knowledge.db", res_dir / "update_sources.json")
            msg = (
                f"VA rules are up to date (Title 38 issue {summary.ecfr_issue_date}; "
                f"{summary.ecfr_sections_updated} eCFR sections, {summary.federal_register_chunks} Federal Register chunks)."
            )
        except Exception:
            msg = "Could not reach ecfr.gov or federalregister.gov right now. Your saved VA rules on this computer still work."
        return _show(msg)

    return app


def main() -> None:
    """Listen on this computer only."""
    import uvicorn

    host = bind_host(os.environ.get("VRT_HOST", "127.0.0.1"))
    port = int(os.environ.get("VRT_PORT", "8765"))
    # The app object is created here so a test can call create_app without listening.
    uvicorn.run(create_app(), host=host, port=port)


if __name__ == "__main__":
    main()
