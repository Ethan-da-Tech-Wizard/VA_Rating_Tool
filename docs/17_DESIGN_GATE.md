# Design gate — what is closed, and what is still open

Checked again 2026-12-31 after the percent engines were in the repo. This is not a claim that the whole program is done.

## Closed enough to use

1. **One stack for the screen.** The page is FastAPI on `127.0.0.1`. The document viewer, when it is built, is `pypdfium2`. Do not build NiceGUI, pywebview, WebView2, or WebKitGTK.
2. **The helper needs the internet.** The scope lock no longer says the coach works 100 percent offline. Gemini, including `gemini-3.8-flash`, runs only at Google. `docs/16` wins if that sentence comes back.
3. **The percent math has locked checks.** Each combine step rounds to a whole number. 60 then 30 then 10 is 75, which becomes 80. The printed bilateral example, 60, 20, and two paired 10s, is 74, which becomes 70. An unpaired arm stays outside the bilateral factor: 50, two paired 20s, and one unpaired 50 is raw 85, then 90. Two unrelated 40s are not unemployability. Both arms at 40 and 30 are, because section 4.16(a) includes the bilateral factor. The functions live in `vrt/va_math.py` and `vrt/engine.py`. The pseudocode names them.
4. **Hypertension and MGUS.** They are in 38 U.S.C. § 1116(a)(2)(M) and (L). The eCFR § 3.309(e) issue dated 2026-08-27 does not print those names. The program says that. It does not drop them, and it does not pretend the regulation sentence already lists them.
5. **The first local page exists.** `python3 -m vrt.app` opens the percent check on this computer. The welcome words are on the screen and can be spoken with the computer voice.
6. **Any veteran or person still serving can use that page.** Vietnam is one path. The page also offers chronic disease, burn pit and the 2025 toxic-exposure sections, Gulf War undiagnosed illness, Camp Lejeune, prisoner of war, radiation, ALS, and tropical disease. Women and men use the same check. The National Guard and the Reserve use the same check. Direct service connection needs no special place. A match is not a grant. A miss is not a denial. The program does not file. The words come from `vrt/service_paths.py`.
7. **Notes stay on this computer.** They are not sent to Google. The question is scrubbed before a call. The scrubber is `vrt.privacy.scrub_pii`. Keeping the notes here is the rule. It is not a missing send button.
8. **Part 3 and Part 4 are in the shipped database.** `resources/vrt_knowledge.db` holds the eCFR text for the issue dated 2026-08-27. Asking for a section number, such as 3.309, opens that saved section. A question that does not name a section keeps the short honest card, including herbicide hypertension. The appointment sheet prints only the words the person typed. It does not write a service story for them.

## Still open — do not call the program finished

1. **Loose regulation XML files are not also stored beside the database.** The text the page searches is the database in item 8. Page pictures of DBQ PDFs are not on the page. Do not download the embedding model until a named word-search test fails.
2. **The helper is on the page and it is not a local model.** Google is called only from `vrt/coach.py`, and only after the box is checked, a key is in the file outside the project, and a name was typed. A fake section such as 4.13 is dropped when the saved rule says 4.130. Six held-out questions now require the saved quote: ringing, Camp Lejeune, Gulf War undiagnosed illness, herbicide hypertension, Maryland CNC hearing, and Ingram.
3. **The exam questions, the note file, and the appointment sheet are on the page.** The installer size is still not measured. Do not add a button for a screen that is not there.
4. **Two Python modules still do the same math.** The tests now require them to agree on the locked numbers. A later edit should leave one module so they cannot drift.
5. **The home voice uses the computer's voice.** Piper is not bundled. The Lessac voice stays banned.
6. **Two older lists are not the page.** `vrt/engine.py` has short alerts, including a 180-to-90 day sentence. `vrt/smc_and_presumptives.py` has a keyword list that cites § 3.317 for burn pits and names COPD. `resources/pact_act_presumptives.json` is a snapshot for a later search index. The August 27, 2026 regulation print of § 3.320 does not name COPD, emphysema, or chronic bronchitis, and it does not print the words "benefits delivery at discharge." The page does not show those older lists.

The license is GPL-3.0-or-later. Each person runs their own copy. The key stays off GitHub.

## Late addition after coding started (2026-12-31)

Ethan heard the guide three times and asked for a person's own voice. The page stays quiet until Hear. Hear plays one voice: the computer's voice, a recording saved on that computer, or no voice. This adds to item 5 above. Piper is still not bundled. The Lessac voice stays banned. The words are at the end of `docs/10_PLAIN_ANSWERS_AND_SPOKEN_GUIDES.md` and at the end of `pseudocode/10_SPOKEN_GUIDES_AND_FREEZE.pseudo.md`.
