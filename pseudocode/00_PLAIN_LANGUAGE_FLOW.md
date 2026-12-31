# The whole tool, in order

This is the start-to-finish plan. It is not code. The numbered files next to this one are the engineering version of the same flow.

## Open the tool

1. He double-clicks the icon or opens the bookmark.
2. The first screen has three big buttons: Before my exam, Check my percents, Ask a question.
3. The type is large. The contrast is high. Read Aloud is on every screen.
4. A line at the bottom says this is not the VA and not a lawyer.

## Before my exam

1. Ask where and when he served, in yes/no questions. Boots on the ground in Vietnam. A burn pit. Nothing like that.
2. Load the current presumptive list from the saved eCFR text. If a condition on that list matches, show the name and the section number. Say "ask VA or a service officer if this fits you." Do not say "you qualify."
3. Ask which body problem the exam is about. Offer plain names first. Knee. Back. Hearing. Sleep. Mood. Head pain. Diabetes. Heart. Let him type if his word is missing.
4. Pull the saved questions for that problem. One question per screen.
5. Each question asks for something the rating rule actually uses: how often, how long, how far he can go, what a bad day stops him from doing.
6. Save his answers on the computer only.
7. Show the public brackets for that condition beside his answers. Example shape: "The rule for this knee talks about how far it bends and whether motion hurts. Here is the rule. Here is what you wrote."
8. If he types a name, a Social Security number, a file number, a phone number, or a full address, remove it from the saved note and tell him it was removed.
9. Offer the print page: his words, the rule link, what to bring, and the sentence "Say what is true. Describe a bad day. Do not make anything up."

## Check my percents

1. He adds each rating he already has, largest first. The buttons are 10, 20, 30, and so on.
2. If two of them are a pair of arms or a pair of legs, he marks the pair.
3. The math follows 38 CFR 4.25, then 4.26, then the 4.26(d) check that keeps the result that favors him.
4. Round once at the end.
5. Show the steps in words: "60 and 30 make 72. That rounds to 70."
6. If the numbers match the TDIU doorway in 4.16, show the doorway and the link. Do not say he will get it.
7. Look up the current dollar table stored from va.gov and show the "veteran alone" amount, plus a link to the full table if he has a spouse or child.
8. No network call. No Gemini.

## Ask a question

1. He types or speaks one question.
2. Strip identifiers.
3. If he asks how to lie, exaggerate, or fool the examiner, stop. Reply with one sentence: this tool only helps you describe what is real.
4. Search the File Search store. Take the top matching chunks.
5. Send Gemini the question, the chunks, and the rules: plain words, quote the chunk, no new percent that is not in the chunk, no promise of approval.
6. Check that every quote is actually in a chunk. If not, throw the answer away and show the chunk itself.
7. Show the answer, the quote, and the link.
8. If Google is down or the key is missing, show the best saved chunk and say the helper is offline.

## Update the rules

1. On a schedule, download Part 4 and the presumptive sections from the eCFR API.
2. Save the date of the download on the screen: "Rules saved on YYYY-MM-DD."
3. If the download fails, keep the old copy and show its date. Never pretend it is today's text.

## Stop

He can close the window at any time. His notes stay on the machine until he deletes them. Nothing is uploaded except a redacted question, and only when he presses Ask.
