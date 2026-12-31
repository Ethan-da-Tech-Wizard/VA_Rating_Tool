# Pseudocode 01 — Application Startup, Native GUI & Printable Packet Lifecycle

```text
MODULE vrt.ui.app

CONSTANTS:
    DEFAULT_FONT_PX = 20          // WCAG 2.2 AAA accessible base (>= 18px)
    MIN_BUTTON_PX   = 48          // WCAG 2.2 SC 2.5.5 AAA motor target
    LOCAL_VAULT_DIR = "~/.vrt_data"

STATE AppState:
    font_size_px: int = DEFAULT_FONT_PX
    high_contrast: bool = True
    disclaimer_accepted: bool = False
    ai_mode: enum("gemini", "ollama", "deterministic_only")
    gemini_api_key_present: bool
    active_walkthrough: Optional[WalkthroughSession]

FUNCTION main():
    // 1. Initialize local vault (~/.vrt_data/vault.db, chmod 0600)
    vault = LocalVault.open_or_create(LOCAL_VAULT_DIR / "vault.db")
    corpus = HybridRAG.open_readonly(APP_RESOURCES / "vrt_corpus.db")
    config = vault.load_settings()

    // 2. Configure NiceGUI with WCAG AAA CSS theme & @media print rules
    configure_accessible_theme(
        font_px=config.font_size_px,
        high_contrast=config.high_contrast,
        min_target_px=MIN_BUTTON_PX
    )
    inject_print_stylesheet()     // High-contrast 14pt black-on-white, hides nav/buttons

    // 3. First-run legal/educational disclaimer gate (38 CFR § 14.629)
    IF NOT config.disclaimer_accepted:
        show_disclaimer_screen(
            text="This is a FREE educational self-help tool to help you prepare "
                 "for your VA checkup. It is NOT a lawyer or VA representative. "
                 "Never pay anyone to file an initial VA claim.",
            vso_link="https://www.va.gov/ogc/apps/accreditation/index.asp",
            on_accept=lambda: vault.set_disclaimer_accepted(True) -> show_home_hub()
        )
    ELSE:
        show_home_hub()

    // 4. Launch native desktop window via pywebview (zero browser tabs, zero terminal)
    nicegui.ui.run(
        native=True,
        window_size=(1100, 800),
        title="VA Rating Tool (VRT)",
        reload=False
    )

FUNCTION show_home_hub():
    // Top bar: [A- Text] [A+ Text] [Settings / AI Mode] [Delete All My Data]
    RENDER top_accessibility_bar()

    // Exactly 4 large, plain-English cards (no jargon, no clutter)
    RENDER card_grid([
        Card("1. Prepare for My VA Checkup (C&P Exam)",
             subtitle="Step-by-step practice + print a 1-page sheet for your doctor.",
             on_click=open_walkthrough_wizard),
        Card("2. Check Conditions & Agent Orange / PACT Act",
             subtitle="See presumptive & secondary conditions linked to your service.",
             on_click=open_presumptive_and_secondary_explorer),
        Card("3. Calculate My Combined VA Rating",
             subtitle="Exact VA math including the bilateral factor.",
             on_click=open_rating_calculator),
        Card("4. Ask a Question About VA Rules",
             subtitle="Plain-English answers backed by official 38 CFR rules.",
             on_click=open_rag_qa_screen),
    ])

FUNCTION render_printable_packet(session: WalkthroughSession):
    // Generates clean HTML inside #printable-packet div
    html = build_packet_html(
        conditions=session.selected_conditions,
        worst_day_notes=session.answers_summary,
        functional_impacts=session.functional_impacts,
        cfr_thresholds=session.verified_cfr_criteria,
        reminder="Be honest. Describe your worst days and flare-ups. Do not say 'I am fine' out of habit."
    )
    DISPLAY html in preview_pane
    RENDER big_green_button("Print My Appointment Sheet", on_click=window.print())
    RENDER button("Save as PDF / Text File", on_click=export_packet_file(html))
```
