# Pseudocode 08 — Offline Voice (STT/TTS) & Side-by-Side Document Viewer

```text
MODULE vrt.voice & vrt.ui.doc_viewer

// ============================================================================
// PART A: OFFLINE SPEECH-TO-TEXT (pywhispercpp + ggml-tiny.en.bin, ~78 MB)
// ============================================================================
// NOTE: Browser MediaRecorder sends audio/webm (Chrome) or audio/mp4 (Safari).
// Client-side JS AudioContext resamples mic audio directly to 16 kHz mono WAV
// before POSTing to 127.0.0.1:8765/api/stt, avoiding FFmpeg/PyAV bloat.

CLASS OfflineSTT:
    FUNCTION init(model_path: Path):
        IF NOT model_path.is_file():
            self.available = False
            RETURN
        self.model = pywhispercpp.Model(str(model_path), n_threads=4)
        self.available = True

    FUNCTION transcribe_wav(wav_bytes: bytes) -> STTResult:
        IF NOT self.available:
            RETURN STTResult(ok=False, error="Voice typing file missing. You can still type or use OS dictation.")
        IF len(wav_bytes) < 3200:         // < 0.1s -> ignore accidental tap
            RETURN STTResult(ok=False, error="No speech heard. Hold or tap Speak and talk clearly.")
        text = self.model.transcribe(wav_bytes).strip()
        IF text IN {"", "[BLANK_AUDIO]", "[MUSIC]", "(silence)"}:
            RETURN STTResult(ok=False, error="Nothing heard. Check that your microphone is not muted.")
        RETURN STTResult(ok=True, text=text)

// Client-side browser mic error handling (plain English for 80-year-old):
//   - NotFoundError  -> "No microphone found. Plug one in or type your answer."
//   - NotAllowedError -> "Microphone blocked. Allow microphone permission in your browser bar."
//   - Auto-stop timer at 60 seconds so recording never hits the 15 MB cap.

// ============================================================================
// PART B: OFFLINE TEXT-TO-SPEECH (OS Voice Default + Optional Licensed Piper)
// ============================================================================
// IMPORTANT LICENSE RULE: NEVER bundle en_US-lessac-medium (non-commercial).
// Use OS built-in voice (SpeechSynthesis localService=True) OR Public-Domain
// en_US-ljspeech-medium / CC0 en_US-joe-medium via piper-tts -> WAV <audio>.

CLASS OfflineTTS:
    FUNCTION synthesize_to_wav(text: str, speed: str = "normal") -> Optional[bytes]:
        length_scale = 1.25 IF speed == "slow" ELSE 1.0
        clean = strip_markdown_and_urls(text)
        IF self.piper_voice_loaded:
            RETURN render_piper_wav(self.piper_voice, clean, length_scale)
        RETURN None   // Frontend falls back to browser localService SpeechSynthesis

// Browser <audio> Autoplay Block (NotAllowedError):
//   - If Auto-Read triggers before a user click, show a large "Tap to Play Audio" button.

// ============================================================================
// PART C: SIDE-BY-SIDE DOCUMENT VIEWER (pypdfium2 PNG + Highlight + 38 CFR)
// ============================================================================
// Uses pypdfium2 to render DBQ PDF pages to PNG + CSS highlight boxes on Left Pane,
// and large-font high-contrast 38 CFR / M21-1 HTML (<mark>) on Right Pane.
// Zero pdf.js or PyMuPDF AGPL dependencies required.
```
