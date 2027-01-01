# ==============================================================================
# PROGRAM:       vrt/page_services.py - Local page actions behind the percent check
# PROGRAMMER:    Magi 1 (grok)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Run exam questions, shipped-rule search, the helper gate, the key
#                file, and the note file. The page in vrt.app is the only caller.
#                Gemini is not on this computer. A key file inside the project
#                folder is refused. Notes are not sent to Google.
# ==============================================================================
"""Local actions for the percent page.

Exam questions and the shipped rule snapshots stay on this computer.
The helper calls Google only when the veteran checked the box, a key is
stored here, and a name was typed. The coach drops an answer that does
not quote the saved rule. This module does not listen on a port.
"""

from __future__ import annotations

import os
import re
import sqlite3
from pathlib import Path
from typing import Any, Callable, Optional

from vrt.coach import (
    CoachResponse,
    ask_gemini_coach,
    build_deterministic_offline_response,
)
from vrt.ingest import ingest_static_snapshots
from vrt.key_manager import KeySummary, LocalKeyManager
from vrt.paths import app_exec_dir, resource_root
from vrt.privacy import PrivacyError
from vrt.rag import CorpusChunk, search_corpus
from vrt.vault import LocalVeteranVault
from vrt.walkthrough import GapFeedback, QuestionCard, evaluate_practice_answer, get_walkthrough_cards


# The project/bundle folder. A key file there can be committed or overwritten on upgrade.
_PROJECT_ROOT = resource_root()
_EXEC_ROOT = app_exec_dir()
# A section token is 3.309 or 4.71a. The trailing boundary stops 4.13 from matching 4.130.
_SECTION_TOKEN = re.compile(r"\b(\d{1,2}\.\d+[a-z]?)\b", re.IGNORECASE)
# Column order matches CorpusChunk. The id lookup uses this list and nothing else.
_CHUNK_COLUMNS = (
    "chunk_id, doc_type, cfr_ref, title, content, "
    "pdf_path, page_index, effective_date, source_url, sha256"
)


def refuse_dollars(text: str) -> None:
    """Stop if a pay amount was typed.

    Args:
        text: One field from the page.

    Raises:
        RuntimeError: A dollar sign is in the field. Pay tables are not stored.
    """
    # A dollar sign on this page would be a hardcoded pay table.
    if "$" in (text or ""):
        raise RuntimeError("A note contained a dollar amount. Pay tables are not stored here.")


def data_dir() -> Path:
    """Return the folder that holds the key file and the notes.

    The folder is VRT_DATA_DIR when that variable is set. Otherwise it is
    VRT_Data in the home folder. It is created with mode 0700.

    Returns:
        Path outside the project folder.

    Raises:
        RuntimeError: The path is the project folder or sits inside it.
    """
    raw = os.environ.get("VRT_DATA_DIR", "").strip()
    # Tests point this at a temp folder. The running page uses the home folder.
    path = Path(raw).expanduser() if raw else Path.home() / "VRT_Data"
    path = path.resolve()
    # Never create the key file next to the source or inside a bundled .app/.exe folder.
    if (
        path == _PROJECT_ROOT
        or _PROJECT_ROOT in path.parents
        or path == _EXEC_ROOT
        or _EXEC_ROOT in path.parents
    ):
        raise RuntimeError("The key file cannot sit inside the project folder.")
    path.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(path, 0o700)
    except OSError:
        pass
    return path


def key_file_present() -> bool:
    """Say whether a key file is on disk. This does not open it.

    Returns:
        True when keys.enc exists. False when the folder itself is refused.
    """
    try:
        return (data_dir() / "keys.enc").is_file()
    except RuntimeError:
        return False


def exam_cards(condition: str, practice: str) -> tuple[list[QuestionCard], Optional[GapFeedback]]:
    """Return the exam questions, and a check of the practice answer.

    Args:
        condition: Words the veteran typed, such as knee or sleep.
        practice: A practice answer, or empty.

    Returns:
        The cards for that condition, and feedback when a practice answer was typed.

    Raises:
        RuntimeError: A dollar sign was typed.
        ValueError: The condition line is blank.
    """
    refuse_dollars(condition)
    refuse_dollars(practice)
    # A blank line must not dump a default deck as if they asked for it.
    if not condition.strip():
        raise ValueError("Type the condition in your own words.")
    cards = get_walkthrough_cards(condition)
    feedback = evaluate_practice_answer(practice) if practice.strip() else None
    return cards, feedback


def _shipped_connection() -> sqlite3.Connection:
    """Open the rule database that ships with this copy.

    The database is the file the updater refreshes. When that file is missing,
    the short JSON snapshots are loaded in memory instead.

    Returns:
        Connection the caller closes. The file is opened read-only.
    """
    res_dir = resource_root() / "resources"
    db_path = res_dir / "vrt_knowledge.db"
    if db_path.is_file():
        # Read-only so a question cannot write the shared database.
        return sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True)
    # In memory so a missing database does not create a file in the project.
    connection = sqlite3.connect(":memory:")
    ingest_static_snapshots(res_dir, connection)
    return connection


def _offline(chunks: list[Any], notice: str) -> CoachResponse:
    """Build the saved-rule answer. Google is not called.

    Args:
        chunks: Rules already found, or an empty list.
        notice: The sentence that says why Google was not called.

    Returns:
        Coach response marked as the offline path.
    """
    return build_deterministic_offline_response(chunks, notice=notice)


def _excerpt(content: str, question: str) -> str:
    """Return the saved words around the question, not only the start of the file.

    Args:
        content: One stored rule.
        question: What the veteran typed.

    Returns:
        Up to 500 characters. The match sits inside that window when it is present.
    """
    flat = " ".join((content or "").split())
    # A short rule is shown whole. Cutting it hid the tinnitus rating sentence
    # when the matched word sat at the end of a 245-character rule.
    if len(flat) <= 500:
        return flat
    lowered = flat.lower()
    words = [word for word in question.lower().split() if len(word) >= 3]
    found = -1
    # The longest word is the most specific, so 9712 beats a short word like the.
    for word in sorted(words, key=len, reverse=True):
        found = lowered.find(word)
        if found >= 0:
            break
    if found < 0:
        return flat[:500]
    start = max(0, found - 120)
    return flat[start:start + 500]


def _show_saved_text(result: CoachResponse, chunks: list[Any], question: str) -> CoachResponse:
    """Put the saved rule text on an offline answer.

    The coach's offline lines name the title only. The veteran needs the
    saved words around the question. A grounded Google answer is left as verified.

    Args:
        result: Coach response.
        chunks: Rules just retrieved.
        question: The question, used only to choose the excerpt window.

    Returns:
        The same response, with up to two saved excerpts when Google did not answer.
    """
    if result.offline_fallback_used and chunks:
        shown: list[str] = []
        for chunk in chunks[:2]:
            # The page escapes this. The whole database is not dumped.
            shown.append(f"{chunk.title}. {_excerpt(chunk.content, question)}")
        result.what_examiner_checks = shown
    return result


def _named_section_chunks(question: str, connection: sqlite3.Connection) -> list[CorpusChunk]:
    """Open the official section when the question names its number.

    Word search ranks a short snapshot above a long section. A question
    that says 3.309 must show that saved section, not only the short card.

    Args:
        question: The question typed on this computer.
        connection: Open read-only connection. The caller closes it.

    Returns:
        Official sections in the order the numbers were typed. A missing
        number is skipped. 4.13 does not return 4.130.
    """
    found: list[CorpusChunk] = []
    seen: set[str] = set()
    for match in _SECTION_TOKEN.finditer(question or ""):
        # Stored ids are lowercase, including a letter suffix such as 3.320a.
        section = match.group(1).lower()
        for prefix in ("cfr_pt3", "cfr_pt4"):
            chunk_id = f"{prefix}:{section}"
            if chunk_id in seen:
                continue
            # Exact id. A LIKE pattern would treat 4.13 as the start of 4.130.
            row = connection.execute(
                f"SELECT {_CHUNK_COLUMNS} FROM chunks WHERE chunk_id = ?",
                (chunk_id,),
            ).fetchone()
            if row is None:
                continue
            found.append(CorpusChunk(*row))
            seen.add(chunk_id)
    return found


def _official_first(question: str, connection: sqlite3.Connection) -> list[CorpusChunk]:
    """Put a named section ahead of the word-search hits.

    A question with no section number keeps the word-search order. That is
    how the short herbicide card stays ahead of the long regulation print.

    Args:
        question: The question typed on this computer.
        connection: Open read-only connection.

    Returns:
        Named sections first, then the other hits, with no duplicate id.
    """
    ranked = search_corpus(question, connection)
    named = _named_section_chunks(question, connection)
    if not named:
        # No section number was typed, so the short snapshot may stay first.
        return ranked
    named_ids = {chunk.chunk_id for chunk in named}
    # Keep the word-search order after the section the person asked to open.
    return named + [chunk for chunk in ranked if chunk.chunk_id not in named_ids]


def ask_helper(
    question: str,
    names: list[str],
    use_google: bool,
    passphrase: str,
    llm_caller: Optional[Callable[..., Any]] = None,
) -> CoachResponse:
    """Search the shipped rules, then call Google only when the gate is open.

    Args:
        question: The question typed on this computer.
        names: Names to strip before any Google call.
        use_google: True only when the Google box was checked.
        passphrase: Passphrase for the key file. Ignored when the box is clear.
        llm_caller: Test double. The page leaves this empty.

    Returns:
        A saved-rule answer, or a grounded answer the coach accepted.

    Raises:
        RuntimeError: A dollar sign was typed.
        ValueError: The question is blank.
        PrivacyError: The scrubber still sees a high-risk identifier.
    """
    refuse_dollars(question)
    for name in names:
        refuse_dollars(name)
    if not question.strip():
        raise ValueError("Type a question.")
    connection = _shipped_connection()
    try:
        # A named section is opened first. Other questions stay on word search.
        chunks = _official_first(question, connection)
    finally:
        connection.close()
    # The box is the switch. A stored key does nothing until it is checked.
    if not use_google:
        return _show_saved_text(
            ask_gemini_coach(question, chunks, api_key=None, known_names=names),
            chunks,
            question,
        )
    if not passphrase.strip():
        return _show_saved_text(
            _offline(
                chunks,
                "Type the passphrase for this computer. Gemini was not called. "
                "Gemini does not run on this computer.",
            ),
            chunks,
            question,
        )
    try:
        manager = LocalKeyManager(data_dir() / "keys.enc", passphrase)
        active = manager.get_active_secret()
    except (ValueError, OSError):
        return _show_saved_text(
            _offline(
                chunks,
                "The passphrase did not open the key file. Gemini was not called. "
                "Gemini does not run on this computer.",
            ),
            chunks,
            question,
        )
    api_key = None
    tier = "free"
    if active is not None:
        # The raw key is passed to the coach and is not returned to the page.
        api_key, tier = active
    # Symptom notes stay in the vault. This call does not send them.
    return _show_saved_text(
        ask_gemini_coach(
            question,
            chunks,
            api_key=api_key,
            key_tier=tier,
            known_names=names,
            symptom_notes=None,
            llm_caller=llm_caller,
        ),
        chunks,
        question,
    )


def save_key(label: str, raw_key: str, passphrase: str, tier: str) -> list[KeySummary]:
    """Store a key in the encrypted file and return masked rows.

    Args:
        label: Name the veteran chose for the key.
        raw_key: The key. It is not written into the label.
        passphrase: Passphrase for the file.
        tier: "paid" or anything else, which is stored as free.

    Returns:
        Masked rows. The raw key is not in them.

    Raises:
        RuntimeError: A dollar sign was typed.
        ValueError: The passphrase or the key is missing, or the key is in the name.
    """
    refuse_dollars(label)
    refuse_dollars(raw_key)
    refuse_dollars(passphrase)
    if not passphrase.strip():
        raise ValueError("Type a passphrase. It stays on this computer.")
    # A label that contains the key would show the key on the next page.
    if raw_key.strip() and raw_key.strip() in label:
        raise ValueError("Do not put the key in the name field.")
    manager = LocalKeyManager(data_dir() / "keys.enc", passphrase)
    manager.add_key(label, raw_key, tier=tier)
    return manager.list_keys()


def change_key(action: str, key_id: str, passphrase: str) -> list[KeySummary]:
    """Turn the helper off, choose a key, or remove a key.

    Args:
        action: "off", "use", or "remove".
        key_id: Row id from the masked list. Unused for "off".
        passphrase: Passphrase for the file.

    Returns:
        Masked rows after the change.

    Raises:
        ValueError: The passphrase is missing or the action is unknown.
    """
    refuse_dollars(passphrase)
    if not passphrase.strip():
        raise ValueError("Type a passphrase. It stays on this computer.")
    manager = LocalKeyManager(data_dir() / "keys.enc", passphrase)
    if action == "off":
        # None means the next Google box still has no key to send.
        manager.activate_key(None)
    elif action == "use":
        manager.activate_key(key_id)
    elif action == "remove":
        manager.remove_key(key_id)
    else:
        raise ValueError("That key action is not on this page.")
    return manager.list_keys()


def save_note(
    condition: str,
    log_date: str,
    pain_score: int,
    flare_up: bool,
    notes: str,
    passphrase: str,
) -> list[Any]:
    """Save one note in the encrypted vault and return the saved rows.

    Args:
        condition: Condition words.
        log_date: ISO date.
        pain_score: 0 through 10.
        flare_up: True when the day was a flare-up.
        notes: The veteran's own words.
        passphrase: Passphrase for the vault.

    Returns:
        Saved rows for that condition.

    Raises:
        RuntimeError: A dollar sign was typed.
        ValueError: A required field is blank, or the passphrase is wrong.
    """
    refuse_dollars(condition)
    refuse_dollars(notes)
    refuse_dollars(passphrase)
    if not passphrase.strip():
        raise ValueError("Type a passphrase. It stays on this computer.")
    if not condition.strip():
        raise ValueError("Type the condition in your own words.")
    if not log_date.strip():
        raise ValueError("Type the date.")
    vault = LocalVeteranVault(data_dir() / "veteran_vault.db", passphrase=passphrase)
    try:
        vault.add_symptom_log(condition, log_date, pain_score, flare_up, notes)
        return vault.list_symptom_logs(condition)
    finally:
        vault.close()


def read_notes(condition: str, passphrase: str) -> list[Any]:
    """Read notes for one condition. A wrong passphrase raises.

    Args:
        condition: Condition words. Empty reads every note.
        passphrase: Passphrase for the vault.

    Returns:
        Saved rows.

    Raises:
        ValueError: The passphrase is missing or wrong.
    """
    refuse_dollars(condition)
    refuse_dollars(passphrase)
    if not passphrase.strip():
        raise ValueError("Type a passphrase. It stays on this computer.")
    vault = LocalVeteranVault(data_dir() / "veteran_vault.db", passphrase=passphrase)
    try:
        return vault.list_symptom_logs(condition or None)
    finally:
        vault.close()
