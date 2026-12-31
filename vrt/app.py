# ==============================================================================
# PROGRAM:       vrt/app.py - Local percent check
# PROGRAMMER:    Magi 1 (grok)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Serve the percent check on 127.0.0.1 only. Any veteran or
#                person still serving can use it. Vietnam is one path, not the door.
#                The helper is not on this page. Gemini is not on this computer.
# ==============================================================================
"""Local percent-check page for one computer.

The page binds to loopback only. It does not save what is typed.
It does not call Gemini. It does not store a pay table.
"""

from __future__ import annotations

import html
import os
import secrets
from datetime import date
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse

from vrt.guides import REQUIRED_TITLES, load_spoken_guides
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
# Routes that are not here yet: document search, the helper, keys, and the installer.
# Do not add those routes until the citation tests and the scrubber sit in front of them.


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


def _page(token: str, guides: dict[str, str], message: str = "", notes: list[str] | None = None) -> str:
    """Render the one page. The same words are on the screen for the Hear button.

    Args:
        token: Per-run token required on every submit.
        guides: Spoken scripts.
        message: A plain error, or empty.
        notes: Result sentences, or empty.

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
<body>
<!-- Large type. One column. No account. Nothing on this form is stored. -->
<h1>VA Rating Tool</h1>
<p id="welcome">{welcome}</p>
<p>
<button type="button" id="hear">Hear</button>
<button type="button" id="pause">Pause</button>
<label><input type="checkbox" id="quiet"> Do not speak when this page opens</label>
</p>
<p><strong>The helper is not on this page.</strong> Gemini does not run on this computer. Asking the helper needs the internet every time.</p>
{problem}
{note_html}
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
<h2>Ask a question</h2>
<p>{helper}</p>
<p>This program does not file a claim, diagnose you, or tell you to exaggerate.</p>
<script>
var quiet = document.getElementById("quiet");
quiet.checked = localStorage.getItem("vrt-quiet") === "1";
quiet.addEventListener("change", function () {{
  localStorage.setItem("vrt-quiet", quiet.checked ? "1" : "0");
}});
function speakWelcome() {{
  if (!window.speechSynthesis) return;
  window.speechSynthesis.cancel();
  var utter = new SpeechSynthesisUtterance(document.getElementById("welcome").innerText);
  utter.rate = 0.9;
  window.speechSynthesis.speak(utter);
}}
document.getElementById("hear").addEventListener("click", speakWelcome);
document.getElementById("pause").addEventListener("click", function () {{
  if (window.speechSynthesis) window.speechSynthesis.cancel();
}});
if (!quiet.checked) speakWelcome();
</script>
</body>
</html>
"""


# The form posts back to this same page. JSON is for the later screens.
# A bad token returns a sentence, not a stack trace.
# A blank form returns "Type at least one condition."
# Dates use the ISO calendar input. A backwards range is an error from the screener.
# A service path with one date asks for both dates. The anyone path ignores a place.
# The status route stays OFFLINE_ONLY until a helper exists.
# Guide audio is the computer voice in the browser. This server does not ship a voice file.
# Lessac stays out. Piper is not bundled on this page.
# Pay dollars stay off this page. The VA table changes, and a stale dollar is a harm.
# A veteran note is not written to a log, a database, or the project folder.
def create_app() -> FastAPI:
    """Build the local app. A new token is minted every time the process starts.

    Returns:
        FastAPI app bound by the caller to 127.0.0.1.
    """
    app = FastAPI(title="VA Rating Tool", docs_url=None, redoc_url=None)
    # The token never leaves this process except inside the page served to localhost.
    app.state.token = secrets.token_urlsafe(24)
    app.state.guides = load_spoken_guides()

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
        """Search the local FTS5 VA corpus (vrt_knowledge.db) when present."""
        from pathlib import Path
        from vrt.rag_engine import search_corpus

        clean_q = q.strip()
        if not clean_q:
            return JSONResponse({"ok": True, "hits": []})
        db_path = Path(__file__).resolve().parent.parent / "resources" / "vrt_knowledge.db"
        if not db_path.is_file():
            return JSONResponse({"ok": True, "hits": [], "note": "Local corpus DB not built yet."})
        import sqlite3

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        try:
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
        """Tell the truth about what this copy can do."""
        return {
            "ok": True,
            "mode": "OFFLINE_ONLY",
            "has_key": False,
            "key_tier": None,
            "stt_ready": False,
            "tts_ready": False,
            "vec_ready": False,
            "corpus_date": None,
            "plain_message": "The helper is not on this page. It needs the internet. Gemini does not run on this computer.",
        }

    @app.get("/api/guides/{slug}")
    def guide(slug: str) -> JSONResponse:
        """Return one spoken script by its slug."""
        for title in REQUIRED_TITLES:
            if _slug(title) == slug:
                return JSONResponse({"ok": True, "title": title, "script": app.state.guides[title], "has_audio": False})
        return _error("missing_guide", "That guide is not on this page.", "Use Hear on the home page.")

    @app.post("/api/rating/calculate")
    async def calculate(request: Request) -> JSONResponse:
        """Run the percent check from JSON. The token header is required."""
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
