# Pseudocode 11: Complete FastAPI HTTP API Contracts & Error Handling

```text
PROGRAM: VRT_HTTP_API_Contracts
PURPOSE: Define every FastAPI endpoint, Pydantic request/response schema,
         CSRF header rule, and plain-English error response for 127.0.0.1.

SECURITY & TRANSPORT RULES:
    1. Server binds strictly to `127.0.0.1:{port}` (never `0.0.0.0`).
    2. All state-changing POST/DELETE requests require header `X-VRT-Token: {CSRF_TOKEN}`.
    3. Audio/image GET endpoints (`<img src="...">`) validate `?token={CSRF_TOKEN}`.
    4. All errors return JSON `{ok: false, code: str, plain_message: str, fallback_hint: str}`
       at 8th-grade reading level (never raw Python tracebacks).

ROUTES:
    GET  /                                      -> Serve accessible SPA HTML/JS/CSS
    GET  /api/status                            -> {mode: "ONLINE_AI"|"OFFLINE_ONLY", has_key: bool,
                                                    key_tier: "free"|"paid"|None, stt_ready: bool,
                                                    tts_ready: bool, vec_ready: bool, corpus_date: str}
    POST /api/shutdown                          -> Flush SQLite WAL, exit cleanly

    # Deterministic Engines (100% Offline)
    POST /api/rating/calculate                  -> Req: {disabilities: List[DisabilityInput], ...}
                                                   Res: RatingResult + SMCFlags + PyramidingWarnings
    POST /api/presumptives/check                -> Req: {location: str, start_date: str, end_date: str}
                                                   Res: {matched: bool, conditions: List[PresumptiveMatch]}

    # Hybrid RAG & Side-by-Side Document Viewer
    POST /api/search                            -> Req: {query: str, top_k: int=6, filter_dc: str|None}
                                                   Res: {chunks: List[ChunkRecord], doc_cards: List[DocCard]}
    GET  /api/docs/dbq/{dbq_id}/page/{page_num} -> Res: {png_base64: str, highlight_boxes: List[Box],
                                                         page_num: int, total_pages: int}

    # Citation-Locked Gemini Coach (Internet Required)
    POST /api/coach/ask                         -> Req: {condition_query: str, symptom_text: str|None}
                                                   Res: {coach: CoachResponse, doc_cards: List[DocCard],
                                                         offline_fallback_used: bool}
                                                   Err 503 if offline; Err 429 with friendly wait/switch message

    # Guided Walkthrough, Vault & Exports (100% Offline)
    POST /api/walkthrough/start                 -> Req: {condition_query: str} -> WalkthroughSession + QuestionCard
    POST /api/walkthrough/{session_id}/answer   -> Req: {question_id: str, answer_text: str} -> GapFeedback
    GET  /api/symptoms                          -> List[SymptomLogEntry]
    POST /api/symptoms                          -> Add SymptomLogEntry
    POST /api/export/packet                     -> Req: {session_id: str, kind: "cheat_sheet"|"lay_statement"|"diary"}
                                                   Res: {html: str, saved_path: str}
    POST /api/vault/unlock                      -> Req: {passphrase: str} -> {unlocked: bool}
    POST /api/vault/backup                      -> Req: {dest_dir: str} -> {backup_path: str}

    # Offline Voice (STT / TTS) & Spoken Guides
    POST /api/stt                               -> Multipart 16kHz mono PCM16 WAV (<= 15 MB) -> {transcript: str}
    POST /api/tts                               -> Req: {text: str, length_scale: float=1.08}
                                                   Res: audio/wav stream (or 204 if fallback to OS SpeechSynthesis)
    GET  /api/guides/{screen_id}                -> Res: {title: str, script: str, has_audio: bool}

    # Multi-Profile Local API Key Manager (Zero Secrets in Repo)
    GET    /api/keys                            -> List[{key_id, label, masked_preview, tier, active}]
    POST   /api/keys                            -> Req: {label: str, raw_key: str, tier: "free"|"paid", test_now: bool}
    POST   /api/keys/{key_id}/activate          -> Set active key
    POST   /api/keys/{key_id}/test              -> Live 1-token ping to gemini-3.8-flash -> {ok, message}
    DELETE /api/keys/{key_id}                   -> Remove key from local keystore
```
