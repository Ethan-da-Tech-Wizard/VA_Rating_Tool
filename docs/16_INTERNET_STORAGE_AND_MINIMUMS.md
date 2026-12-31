# Internet, storage, and the smallest computer

Checked 2026-12-31. This page corrects a confusing claim. The exam guide can work with no internet. The AI helper cannot. A Google key does not change that.

There is no installer yet. Sizes below are the files we measured. They are not a guess at the finished program.

## The AI needs the internet

Gemini 3.8 Flash is a real model. Google’s models page lists the code `gemini-3.8-flash`. A program asks it by sending the question to `generativelanguage.googleapis.com`. The key rides along so Google can see who is calling. That is Google’s own description of the Gemini Developer API, on the API-key page checked the same day.

The key is a password for that call. It is not a copy of the model. Google does not offer Gemini 3.8 Flash as a file you put on a disk. No internet means the call never arrives. No call, no answer. Keeping the key on the computer does not create a local Gemini.

The screen must say this in plain words when the internet is off: “The helper needs the internet. Gemini does not run on this computer.” It must not show a spinning “thinking” state that implies the model is local.

## What still works with no internet

These parts are words and math stored on the computer. They do not ask Gemini.

- The written exam guide
- The percent calculator
- Hearing those words in the computer’s own voice
- Printing the one-page sheet
- Typing

Talking into a box can also stay on the computer, if we ship a small speech file or use the computer’s own dictation. That only turns speech into text. It does not answer the question. The answer from Gemini still needs the internet.

A house with no internet can get ready for the exam. It cannot use the helper.

## How much disk the pieces take

The plan folder on the Desktop today is about 1.2 MB. That is paperwork. It is not the program.

Measured files:

| Piece | Bytes | Ship it? |
|---|---:|---|
| VA rating schedule, 38 CFR Part 4, eCFR issue 2026-08-27, uncompressed XML | 1,059,785 | Yes. This is the percent text. |
| VA service-connection rules, 38 CFR Part 3, same issue, uncompressed XML | 1,171,590 | Yes. This is the presumptive and secondary text. |
| English speech-to-text file `ggml-tiny.en.bin` from `ggerganov/whisper.cpp` | 77,704,715 | Only if Tap to Speak is in the program. Do not also ship the bigger ones. |
| `ggml-base.en.bin` | 147,964,211 | No. One speech file is enough. |
| `ggml-small.en.bin` | 487,614,201 | No. Too big for this tool. |
| Piper voice `en_US-ljspeech-medium` | 63,531,379 | Optional. Its card says public domain. Ship this or the computer’s own voice, not both. |
| Piper voice `en_US-joe-medium` | 63,221,984 | Optional other voice. Its card says CC0. Do not ship it and the LJ Speech voice. |
| Search model `BAAI/bge-small-en-v1.5` `model.safetensors` | 133,466,304 | No, unless a later test says the plain text search failed. |
| `en_US-lessac-medium` | not measured, and not allowed | No. Research-only grant. |
| Gemini 3.8 Flash | no file exists for us to store | The model stays at Google. Disk cost is zero. Internet cost is every question. |

A second download of the same two XML files, dated 2026-12-29, was the same uncompressed size.

Public exam forms: the page `dbq_publicdbqs.asp` lists 71 PDF links. The page prints no sizes. Five were checked and not added into a total for all 71: Heart 1,430,162 bytes, scars 1,993,546, Mental Disorders 455,673, Sleep Apnea 500,431, Knee and Lower Leg 4,325,530. Those five add to 8,705,342 bytes. The other 66 were not measured. Do not ship all 71, and do not quote one disk number for them, until the rest are measured.

### Small copy, which is the one to build

- Rule text: 1,059,785 + 1,171,590 = 2,231,375 bytes, about 2.2 MB.
- One speech-to-text file, if Tap to Speak is included: 77,704,715 bytes, about 78 MB.
- One Piper voice, only if we do not use the computer’s own voice: about 64 MB. Prefer the computer’s own voice and ship no Piper file.
- Gemini: 0 bytes.

Measured add-on files for that copy are about 80 MB with Tap to Speak and the computer’s own voice, or about 2 MB if the person types and the computer already has a voice.

The wrapper program is not built. Its size is unknown. Do not tell a veteran a single final number until an installer exists and its size is written here. Until then, leave at least 2 GB free. That 2 GB is a safety margin, not a measurement.

### Heavy copy that other notes describe

The big speech file plus the search model are 487,614,201 + 133,466,304 = 621,080,505 bytes, about 621 MB, before exam PDFs and before the program. That path is not the small copy. Do not ship it in the first finished program.

## Smallest computer

These are planning floors. The program has not been run, because it has not been built.

- A 64-bit computer: Windows 10 or 11, macOS 12 or newer, or a current Linux.
- 4 GB of memory for reading, typing, hearing with the computer’s own voice, and the percent check.
- 8 GB of memory if Tap to Speak and the 78 MB speech file are turned on. A 4 GB computer is already spending memory on the system itself. This 8 GB line is a planning floor, not a test I ran.
- Speakers or headphones if they want to hear the guide.
- A microphone only if they want to talk instead of type.
- About 2 GB of free disk until the installer is measured. The measured data files are much smaller than that.
- Internet every time they use the helper. No internet is fine for the guide, the calculator, hearing, and printing.

The helper does not lower these numbers by running Gemini on the machine. Gemini is not on the machine.

## A sentence that is easy to misread

The scope lock used to say the Gemini coach “Works 100% offline with deterministic fallback if no API key is set.” That sentence was false, and it has been replaced. Gemini, including `gemini-3.8-flash`, runs only at Google. Every helper answer needs the internet and a key on that computer. The exam guide, the percent check, hearing, and printing do not. This page wins if another page brings the old sentence back.
