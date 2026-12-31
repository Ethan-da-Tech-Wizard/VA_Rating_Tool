# Keep it simple

You asked for the smallest tool that a Vietnam veteran can use alone, with the Gemini API for the hard questions, and no trained adapter. This page is the decision. The other engineering notes are the backup plan if this simple path fails a test.

## What he sees

One icon, or one bookmark, opens a page with large type and one question on the screen.

He can:

- pick the condition in plain words
- answer short questions about his real bad days
- see the public rating brackets for that condition, with a link
- add the percents he already has and see the combined rating
- print one large page to take to the exam
- ask one question in his own words

He never sees the words "RAG", "vector", "embedding", or "API".

A spouse can sit beside him. A Read Aloud button speaks the question. He can also go through the whole walkthrough with the internet off.

## What the computer does

Three pieces.

1. **Written walkthrough.** The questions are stored ahead of time from public VA questionnaires and the rating schedule. No model is required.
2. **Rating math.** Ordinary code uses 38 CFR 4.25 and 4.26. No model is allowed to do this arithmetic.
3. **Ask a question.** Only this box calls Gemini. The public rule text sits in a Gemini File Search store. File storage and the search itself are priced as Google documents: storage is free, query-time embeddings are free, and the retrieved text is billed as normal context. Free-tier stores are capped at 1 GB, which is enough for Part 4 plus the short VA pages we need. Source: [https://ai.google.dev/gemini-api/docs/generate-content/file-search](https://ai.google.dev/gemini-api/docs/generate-content/file-search).

The answer must quote the chunk it used and show the link. If the quote is not in the chunk, the app throws the answer away and shows the rule text instead.

His name, Social Security number, date of birth, address, phone, email, and VA file number are stripped before anything is sent. The screen says, in one sentence, that the question goes to Google.

## What we will not build first

These showed up in the other notes. They wait until the simple path fails.

- A local vector database (`sqlite-vec`, embeddings, a second search engine)
- A second model running on this Mac through Ollama
- Voice typing
- A packaged installer
- Signing into VA
- Filling in appeal forms
- Copying the VAULT project. Its own pages say the license is not a normal open-source grant.

Open pieces we can use without rebuilding them:

- The eCFR API, for the rating schedule. No key.
- Gemini File Search, for questions.
- A small local page. The browser he already has is the screen.

MIT calculators on GitHub can be read as a check against our math. They are not the product. Our tests must match 38 CFR Table I, including 60 combined with 30 equals 72, which rounds to 70.

## How we know the simple path is enough

Before any of the heavier pieces are added, these have to fail first:

- The printed walkthrough is confusing in a real read-through with you.
- Gemini File Search cannot return the right Diagnostic Code for a plain question.
- The 1 GB store cannot hold Part 4.

Until one of those happens, we do not add a second database or a local model.
