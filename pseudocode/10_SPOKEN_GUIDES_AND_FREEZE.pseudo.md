# Pseudocode 10 — Spoken guides, own computer, keys, and the freeze

Written design only. No application code. The words live in
docs/10_PLAIN_ANSWERS_AND_SPOKEN_GUIDES.md. This file is how the program
must behave when coding is allowed.

```text
REQUIRED_GUIDE_TITLES = [
    "First time the program opens",
    "What works with no internet",
    "Give this program to another person",
    "Add a key",
    "Switch keys, or turn the question box off",
    "Remove a key",
    "Get ready for the exam",
    "Check my percents",
    "Ask a question",
    "Hear this screen",
    "Speak instead of typing",
    "Print the one-page sheet",
    "What this program will never do",
    "Presumptive conditions",
    "Unemployability",
    "Extra monthly pay",
    "Intent to file",
]

FUNCTION load_spoken_guides(doc_path) -> Map of title to script:
    Read the plain-answers document.
    FOR each title in REQUIRED_GUIDE_TITLES:
        Take the section under that title.
        Reject the build if the section is missing.
        Reject the build if the section is under 80 words.
        Reject the build if the text contains an API key pattern
            or a phone number.
        Store the words. The screen shows them. The voice speaks them.
    RETURN the map.

FUNCTION open_program():
    Notes folder is on THIS computer, or beside the program on a USB copy.
    Do not look for a central computer.
    Do not open a network port toward the public internet.
    Show home with three jobs and the buttons Hear, Slower, Pause, Again.
    On first open, speak "First time the program opens" with the computer voice.
    If they chose quiet, do not speak. The same words stay on the screen.
    Pause stops the voice. The exam guide and the percent check stay usable.

FUNCTION hear(title):
    Speak load_spoken_guides()[title] with the offline voice.
    Prefer the Piper engine (GPL-3.0-or-later).
    NEVER bundle en_US-lessac-medium. Its grant is research-only.
    IF the chosen voice has no GPL-compatible card:
        Use the computer's built-in voice.
    IF neither voice is available:
        Leave the words on the screen and say, in text,
        "The voice is not available. The words are on the screen."
    Slower changes the rate. Pause stops. Again starts at the first sentence.

FUNCTION needs_internet(job) -> yes or no:
    IF job is ask-the-helper OR test-a-key OR download-a-newer-rule:
        RETURN yes
    RETURN no
    Exam prep, percent check, hear, type, print, and storing a key
        do not call the network.
    Turning speech into text on this computer does not call Gemini.
    IF the helper is requested and the network to
        generativelanguage.googleapis.com cannot be opened:
        Show and speak: "The helper needs the internet. Gemini does not run on this computer."
        Do not invent an answer. Do not start a fake thinking state.
        Leave the exam guide available.

FUNCTION give_copy_to_someone_else():
    Copy the program files only.
    Do not copy the notes folder.
    Do not copy the key store.
    The next person starts with empty notes and no key.

FUNCTION add_key(name, pasted):
    Trim spaces. Do not write the key to a log, a screenshot file,
        or the project folder.
    IF there is no internet:
        Say the exam guide still works. Do not save an untested key
            unless the person taps "Save without testing".
    ELSE:
        Send a tiny test that contains no veteran notes.
        On success, store the key in the local key ring or the
            encrypted file on this computer.
        Show name and last four characters only.
    GitHub and the source tree never receive the key.

FUNCTION switch_key(name) OR turn_question_box_off():
    One tap. Confirm aloud which name is active, or that the box is off.
    Exam prep and percent check stay available either way.

FUNCTION remove_key(name):
    Ask once. Delete that key. Leave notes in place.

FUNCTION on_key_limit():
    IF another key is saved:
        Ask before switching. Do not switch in silence.
    ELSE:
        Turn the question box off for this session.
        Say the exam guide still works.
    Do not tell the person to install another chat program.

FUNCTION freeze_check(change):
    IF coding has started AND change is a new screen or a new job:
        Reject the change.
    IF change is a bug fix OR a quote updated from an official page:
        Allow it.
    The closed list is the "What is frozen" section of the plain-answers doc.
```

## Late addition after coding started (2026-12-31)

Ethan asked for this after the build had started. It is at the end so it can be seen apart from the original list. It replaces the line in `open_program` that speaks on first open.

```text
FUNCTION open_program():
    Show the words. Do not speak them on open.
    Three copies must not speak the same guide.
    Hear starts one voice, then tells other copies in this browser to stop.

FUNCTION hear(title):
    Read the choice: computer, person, or off.
    IF off:
        Leave the words on the screen. Start no audio.
    IF person AND a recording is saved for this guide on THIS computer:
        Play that one recording. Do not also start the computer voice.
        The recording is not sent to Google.
    ELSE IF person:
        Say, in text, "No recording yet. The words stay on the screen."
    ELSE:
        Speak the words once with the computer's own voice.
    NEVER bundle en_US-lessac-medium.
    Do not start a second player.

FUNCTION save_person_voice(clip):
    Store one clip on this computer under the fixed name welcome.

FUNCTION ask_section(question):
    IF the question names a section such as 3.309 or 4.71a:
        Open that exact saved section first.
        Do not treat 4.13 as 4.130.
    ELSE:
        Keep the word-search order, including the short herbicide card.
    Do not call Google unless the box, the key, and a name are present.
    Notes stay on this computer.

FUNCTION appointment_sheet(words):
    IF the person typed no story:
        Ask them to type their own words.
        Do not write "Started or worsened during military service."
    ELSE:
        Print only the words they typed.
        Leave an empty box as "You left this blank."
    Refuse a missing page token, an empty clip, a script file, and a clip over 8 MB.
    A filename cannot choose a folder.
```
