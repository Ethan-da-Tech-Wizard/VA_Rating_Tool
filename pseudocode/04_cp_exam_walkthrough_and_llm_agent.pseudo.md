# Pseudocode 04 — C&P Exam Walkthrough & Citation-Gated LLM Agent

```text
MODULE vrt.llm & vrt.walkthrough

SYSTEM_PROMPT = """
You are an educational VA disability exam preparation assistant.
RULES:
1. Plain 6th-grade English. Short sentences. Explain every VA term.
2. NEVER advise the veteran to exaggerate, lie, or fabricate symptoms.
3. Help the veteran honestly describe their WORST days, flare-ups, and daily functional limits.
4. ONLY state rating percentages or legal rules that appear in the [VERIFIED SOURCES] below.
5. Cite the exact source tag [SRC-N] for every legal or rating statement.
6. Remind the veteran this is educational prep, not legal/medical advice, and link to free VSOs if asked for filing help.
"""

FUNCTION run_cp_walkthrough_step(session: WalkthroughSession, user_answer: str) -> WalkthroughStepResult:
    // 1. Save raw user note locally in encrypted/local SQLite vault
    session.save_answer_locally(step=session.current_step, text=user_answer)

    // 2. Retrieve exact 38 CFR Part 4 & DBQ chunks for the veteran's condition
    chunks = HybridRAG.hybrid_search(
        query=f"{session.condition_name} {session.current_topic} rating criteria flare-up",
        top_k=5
    )

    // 3. Deterministic-only fallback if user chose No-AI mode or no API/Ollama available
    IF AppState.ai_mode == "deterministic_only":
        RETURN build_deterministic_step_guidance(session, chunks)

    // 4. MANDATORY PRE-LLM PII REDACTION (HIPAA 18 Identifiers)
    redacted_answer, redaction_count = Redactor.redact_pii(
        text=user_answer,
        known_profile_terms=session.user_profile_identifiers
    )

    // 5. Build grounded prompt with [SRC-1]..[SRC-5] tags
    prompt = format_grounded_prompt(
        condition=session.condition_name,
        step_question=session.current_question,
        redacted_answer=redacted_answer,
        sources=chunks
    )

    // 6. Call selected provider (Gemini API or local Ollama) with graceful fallback
    TRY:
        IF AppState.ai_mode == "gemini":
            raw_reply = GeminiClient.generate(system=SYSTEM_PROMPT, prompt=prompt, temperature=0.2)
        ELIF AppState.ai_mode == "ollama":
            raw_reply = OllamaClient.generate(system=SYSTEM_PROMPT, prompt=prompt, temperature=0.2)
    CATCH (RateLimitError, NetworkError, TimeoutError) as err:
        // Never crash or show traceback to veteran; fall back cleanly
        RETURN build_deterministic_step_guidance(
            session, chunks,
            notice="AI helper is temporarily busy; showing official VA rules directly."
        )

    // 7. CITATION VERIFICATION GATE (Anti-Hallucination)
    verified_reply, warnings = verify_citations_and_percentages(raw_reply, chunks)
    IF warnings:
        // Strip unverified percentage claims & append raw CFR criteria
        verified_reply = append_raw_cfr_criteria_box(verified_reply, chunks)

    RETURN WalkthroughStepResult(
        guidance_text=verified_reply,
        citations=[c.citation_label for c in chunks],
        redacted_pii_count=redaction_count,
        next_question=session.advance_step()
    )
```
