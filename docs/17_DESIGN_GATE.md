# Design gate — what is closed, and what is still open

Checked again 2026-12-31 after the percent engines were in the repo. This is not a claim that the whole program is done.

## Closed enough to use

1. **One stack for the screen.** The page is FastAPI on `127.0.0.1`. The document viewer, when it is built, is `pypdfium2`. Do not build NiceGUI, pywebview, WebView2, or WebKitGTK.
2. **The helper needs the internet.** The scope lock no longer says the coach works 100 percent offline. Gemini, including `gemini-3.8-flash`, runs only at Google. `docs/16` wins if that sentence comes back.
3. **The percent math has locked checks.** Each combine step rounds to a whole number. 60 then 30 then 10 is 75, which becomes 80. The printed bilateral example, 60, 20, and two paired 10s, is 74, which becomes 70. An unpaired arm stays outside the bilateral factor: 50, two paired 20s, and one unpaired 50 is raw 85, then 90. Two unrelated 40s are not unemployability. Both arms at 40 and 30 are, because section 4.16(a) includes the bilateral factor. The functions live in `vrt/va_math.py` and `vrt/engine.py`. The pseudocode names them.
4. **Hypertension and MGUS.** They are in 38 U.S.C. § 1116(a)(2)(M) and (L). The eCFR § 3.309(e) issue dated 2026-08-27 does not print those names. The program says that. It does not drop them, and it does not pretend the regulation sentence already lists them.
5. **The first local page exists.** `python3 -m vrt.app` opens the percent check on this computer. The welcome words are on the screen and can be spoken with the computer voice.

## Still open — do not call the program finished

1. **The official rule text is not stored in this folder.** Search, page pictures, and citation tests are not built. Do not download the embedding model until a named word-search test fails.
2. **The helper is not built.** There is no Gemini call. There is no key screen yet. A key must never be committed.
3. **The exam walkthrough, the diary, the lay statement, and the installer are not built.** Do not write a button for a screen that is not there.
4. **Street-level privacy is in the scrubber that the tests call.** A held-out list of questions and the page each answer must cite does not exist yet. Do not send a veteran's notes to Google until that list exists and the scrubber is what the helper calls.
5. **Two Python modules still do the same math.** The tests now require them to agree on the locked numbers. A later edit should leave one module so they cannot drift.
6. **The home voice uses the computer's voice.** Piper is not bundled. The Lessac voice stays banned.

The license is GPL-3.0-or-later. Each person runs their own copy. The key stays off GitHub.
