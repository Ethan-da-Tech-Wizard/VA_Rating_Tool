# Plain answers and spoken guides

Written 2026-12-31 for Ethan. This page is the plain copy of decisions that are also in the FRD, SRD, and scope lock. If a technical page disagrees with this page about internet, keys, one computer per person, or spoken guides, this page wins. The percent check, the exam questions, the notes, and the key file now have code in `vrt/`. The helper searches the short rule snapshots that ship with the program. It calls Google only when a key is saved on that computer, a name is typed, and the Google box is checked. An answer that does not quote the saved rule is dropped. The full regulation text is not stored in this folder. The installer is not built yet.

The program is for anyone who served, or is still serving. An 80-year-old who can read, or type, or speak, or listen is one person it must work for. They can use any one of those. They do not need all four. You do not have to have served in Vietnam. After the program is on the computer, they use it alone.

## Does it need the internet?

The helper does. Gemini 3.8 Flash is not on the computer. The model code is `gemini-3.8-flash`. A question goes to Google at `generativelanguage.googleapis.com`. The key is only the password for that call. No internet, no answer. A saved key does not change that. Details and the measured disk sizes are in [16_INTERNET_STORAGE_AND_MINIMUMS.md](16_INTERNET_STORAGE_AND_MINIMUMS.md).

The exam guide, the percent check, hearing those words, and printing do not ask Gemini. They work with no internet.

| Job | Internet |
|---|---|
| Open the program | No |
| Hear a guide | No |
| Get ready for the exam | No |
| Check combined percents | No |
| Look at the official page that shipped with the program | No |
| Print the one-page sheet | No |
| Turn speech into text on this computer | No. This does not answer the question. |
| Ask the helper | Yes, every time. A key without internet does nothing. |
| Download a newer VA rule after install | Yes, optional |
| Get the program the first time from the internet | Yes, once, unless someone copies it from a USB stick |

A house with no internet can still use the exam guide, the percent check, and the spoken guides. It cannot use the helper.

## Can I give it to everyone?

Yes. Each person runs it on their own computer. There is no central computer and no shared account.

Ways to hand it over:

- Copy the program folder onto their computer.
- Hand them a USB stick that contains the program.
- They download it themselves.

Their notes stay on the computer where they typed them. Copying the program does not copy another veteran's notes. The USB stick stores notes beside the program only when that stick is the copy they are using. Do not give someone your notes folder.

Windows, Mac, and Linux each get their own double-click copy. No command line. No account. No Docker.

## Do the requirement documents exist?

Yes. Read these before anyone writes the program.

| Doc | What it is |
|---|---|
| `docs/01_PRD_Product_Requirements.md` | Who it is for and what success looks like |
| `docs/02_FRD_Functional_Requirements.md` | What it must do. FR-11 keys, FR-12 spoken guides, FR-13 own computer |
| `docs/03_SRD_System_Requirements.md` | How it runs on one computer |
| `docs/04_SCOPELOCK_AND_MILESTONES.md` | The closed feature list and the build order |
| `docs/05_RISK_REGISTER.md` | Ways it could hurt someone, and the guard for each |
| `docs/06_DATA_AND_RAG_ARCHITECTURE.md` | How official pages are stored on the computer |
| `docs/07_UX_ACCESSIBILITY_SPEC.md` | Large type, hearing, speaking |
| `docs/08_VA_DOMAIN_LITERATURE_AND_RESOURCES.md` | The VA rules the program is allowed to quote |
| `docs/09_OSS_TOOLING_AND_LICENSE_AUDIT.md` | Open-source parts and licenses |
| `pseudocode/` | The build steps, start to finish, still not code |

Two pseudocode files are both numbered 09. The one to build is `09_PORTABLE_PACKAGING_AND_API_KEY_MANAGER.pseudo.md` because it includes the USB copy. Leave the other file in place until a person merges them. Do not delete it in passing.

## Keys

A key is optional. The exam guide and the percent check work with no key.

The key is a private password from Google for the question box. It lives only on that veteran's computer. GitHub never contains a key. The program shows the last four characters so two keys can be told apart. It does not show the whole key again.

On the key screen, four big buttons:

1. Add a key. Paste it. Name it, such as "Home" or "Backup". Tap Test. The program says whether it worked.
2. Use this key. One tap switches the question box to that key.
3. Turn the question box off. The rest of the program keeps working.
4. Remove a key. Notes and exam answers stay.

If a key hits its limit, the program asks before it tries another saved key. If none work, it says the question box is off and the exam guide still works. It does not ask an 80-year-old to install a second program.

## License

The license is GPL-3.0-or-later. The full text is `LICENSE`.

Anyone may use the program, share it, and change it. If they share a changed copy, they must share the source under the same license. A company cannot take it private and sell a locked version.

GPL does not ban paying a person to copy it onto a computer or to sit with someone the first time. It bans closing the source. This project is for veterans and their families. The program stays free to inspect and to hand to the next veteran.

The speech engine planned here is Piper from OHF-Voice/piper1-gpl. Checked 2026-12-31, the engine is GPL-3.0-or-later. The engine license does not cover the voice files. The voice named in other notes, `en_US-lessac-medium`, comes from a research-only grant. That grant excludes commercial voice products and does not fit GPL. Do not pack that voice into the program. Use the computer's built-in voice, or a voice whose own card is GPL-compatible and travels with the file. That is the voice rule for the feature already in scope. It is not a new feature.

## What is frozen

The percent check is the part that has code. Do not add a button for a screen that is not there. The rest of the feature list stays closed.

In the first finished program:

- One copy on each person's own computer, including a USB copy
- Large type, one step on the screen, big buttons
- Hear the guide, slower, pause, hear it again
- Type, or tap Speak and talk
- Exam prep, percent check, official page on the computer, one-page print
- Optional question box with the person's own key, a source beside the answer, and private details stripped before anything is sent
- Add, test, switch, and remove keys on that computer only
- Tell the truth. No invented symptoms. No guess at the odds. No filing a claim. No diagnosis.

Out, and not added later as a surprise:

- A central computer that veterans log into
- A key checked into GitHub
- A second speech engine. The scope lock names one offline speech-to-text library. Do not also ship a second one.
- Asking the veteran to install an extra local chat program
- Filing forms, predicting a decision, or writing a medical opinion
- New screens after coding starts

After coding starts, the only changes are bug fixes and replacing a quoted VA rule when the official page has changed.

## Spoken guides

These are the words the Hear button speaks. The screen shows the same words. Every guide below is required. A build is not finished if one of these titles has no script.

The voice says "tap" for a button. It does not say "click" only.

### 1. First time the program opens

Welcome. This program helps you get ready for a VA exam. It stays on this computer. It does not send your notes to VA.

You do not have to have served in Vietnam. This percent check is for anyone who served, or is still serving, in the Army, Navy, Marine Corps, Air Force, Space Force, Coast Guard, National Guard, or Reserve. Women and men use the same check. A Gulf War veteran, a post-9/11 veteran, a peacetime veteran, and a person still in uniform can use it.

You can read the screen. You can tap Hear and I will say the same words. You can type. You can tap Speak and talk. Use whichever is easier. You can skip any question.

Three jobs are on the home screen. Get ready for my exam. Check my percents. Ask a question. Ask a question needs the internet. The other two do not.

Tap Hear on any screen if you do not want to read. Tap Slower if I am going too fast. Tap Pause if you need a moment. Tap Again to hear it from the start.

If you only want to get ready for tomorrow, tap Get ready for my exam.

### 2. What works with no internet

You can get ready for the exam with no internet. You can check percents with no internet. You can hear these guides with no internet. You can print your sheet with no internet.

The helper is different. The helper is Gemini, and Gemini is on Google’s computers, not this one. The key in Settings is only a password for that call. If the internet is off, the helper has no answer. The screen will say that. It will not pretend to think on its own.

If you tap Speak, this computer can write down your words. That is not the helper. Your words can sit in the box with no internet. An answer from the helper still waits until the internet is back.

If the internet is down, the exam guide stays open. Your notes stay on this computer. You do not lose the guide because the helper is unavailable.

Getting the program onto a computer the first time can use the internet once, if you download it. If someone brings it on a USB stick, that first copy does not need the internet either. After it is on the computer, appointment day does not depend on a connection.

### 3. Give this program to another person

You can give this program to another veteran. Put it on their computer, or hand them a USB stick that has the program on it.

Their notes are theirs. Your notes are yours. Do not copy your notes folder onto their computer. If you use a USB stick, know that the notes you type while the stick is plugged in can sit on that stick. Take those notes off before you give the stick away, or use a new stick for them.

They do not need your key. They can use the program with no key. If they want the question box, they add their own key on their computer.

### 4. Add a key

A key is optional. You can ignore this if you only want the exam guide.

A key lets the question box ask for a plain-language answer. The key is a private password you get from Google. It stays on this computer. It is not put in the public project files.

Here is the path. Tap Settings. Tap Add a key. If you do not have a key yet, tap Open the key page. That page is on the internet. Sign in. Create a key. Copy it. Come back to this program. Tap the big box. Paste. Type a name you will remember, such as Home. Tap Test this key.

Wait for the voice. If it says the key works, tap Save. If it says the key was not accepted, copy it again. Look for a missing letter or an extra space. If it says there is no internet, the exam guide still works today.

The screen then shows your name for the key and the last four characters. It does not show the whole key again.

### 5. Switch keys, or turn the question box off

Tap Settings. You will see each key by the name you gave it. Tap Use this key under the one you want. The voice says which name is on.

To stop using the question box, tap Turn the question box off. Getting ready and checking percents keep working.

If the program says this key has reached its limit, it will name any other key you already saved and ask before it switches. You can say no. If you say no, you still have the exam guide.

### 6. Remove a key

Tap Settings. Find the key by the name you gave it. Tap Remove under that name. The program asks you to confirm, so a stray tap does not throw the key away. Tap Remove again.

That key is gone from this computer. It is not kept in a hidden copy. Your exam notes stay. Your percent notes stay. If that was your only key, the question box turns off. Getting ready for the exam and checking percents stay on the home screen. You can add a different key later. You do not have to add one at all.

### 7. Get ready for the exam

Tap Get ready for my exam. Pick the problem your appointment is about. If you do not see it, tap I do not see it and use your own words.

The program asks one question at a time. Answer about your real life. A bad day counts. A good day counts. Do not invent pain. Do not copy someone else's story. Do not guess a diagnosis. If you do not know, say you do not know.

For each question you can type, or tap Speak and talk, or tap Skip. When you have said something, tap Next.

The program may say you have not yet talked about how often it happens, how long it lasts, or what a hard day stops you from doing. That is a reminder to tell the truth about the rest of the day. It is not a script to perform. Use your own words.

When the questions end, tap Hear my sheet or Print my sheet. Take the sheet to the exam if you want. You can also go with nothing printed. Your memory and your own words are enough.

This program does not file the claim and does not talk to VA for you.

### 8. Check my percents

Tap Check my percents. Enter one percent at a time. The percent is the number VA already uses, or the number you want to understand. This screen does math. It does not decide your claim.

VA does not add the numbers the way school does. The program uses the public VA method. It also checks the rule for both arms or both legs, and it keeps the result that the rule says is better for you. At the end it rounds once.

The screen shows the steps in plain words. Tap Hear the steps if you do not want to read them. The program does not promise that VA will grant those percents. It shows what the public math does with the numbers you typed.

If you want a person to look at your real file, use a free accredited helper. This program will show you where that list is.

### 9. Ask a question

Tap Ask a question. This is the helper. It needs the internet every time. Gemini is not stored on this computer. The key is only a password to Google. If there is no internet, the helper stops and says so. The exam guide is still there.

If the helper is off because no key is saved, the program says how to add one, or how to keep going without one.

Type a question, or tap Speak and ask it. Before anything leaves this computer, the program removes your name, claim number, date of birth, address, phone, and email if you typed them. Do not put those in the question.

The answer comes back in plain words. Beside it, the program opens the official page it used. Tap Hear the answer. Tap Hear the official page. If the program cannot point at a page that is on this computer, it says it does not know. It does not guess.

The answer is educational. It is not a decision from VA. It is not a doctor. It is not a lawyer.

### 10. Hear this screen

Every screen has Hear. Tap it. The voice reads the guide for this screen from the start. You do not have to read. You can sit and listen, then tap the same buttons the voice just named.

Tap Slower if the voice is too fast. Tap Pause if you need quiet. Tap Again to hear the whole guide from the first sentence. The words stay on the screen while the voice speaks, so a person who wants to read along can do that. A person who does not want to read can ignore the words and listen.

Hearing works with no internet. The voice is on this computer. If the voice cannot start, the same words remain on the screen in large type, and the buttons still work.

### 11. Speak instead of typing

When there is a box to fill, tap Speak. Talk in your normal voice. Tap Stop when you are done. The words land in the box. You can hear them back. You can change them. You can erase them.

The talking stays on this computer. It is not sent to a stranger as audio.

If the microphone does not work, the box still takes typing. You can also ask someone in the room to type while you talk to them. The program does not require a second person.

### 12. Print the one-page sheet

Tap Print my sheet. The sheet is one page in large type. It has the words you entered, the questions you still want to ask, and a reminder to tell the truth.

You can print it, or save it on this computer. It is not sent to VA by this program. Read it before you take it. If a line is wrong, tap Back and fix your own words. The program will not rewrite your life to sound worse or better than it is.

### 13. What this program will never do

This program will not tell you to lie. It will not tell you to exaggerate. It will not hand you a story to memorize. It will not file a claim. It will not tell you the odds. It will not say you have a disease. It will not send your notes to a central computer. It will not put your key on the internet project. It will not keep working on a new idea once the build has started. Fixes and updated official wording are the only changes after that.

If you want a person on your side for the claim, ask a free accredited representative. The program keeps a link to VA's list.

### 14. Presumptive conditions

Presumptive means VA may treat a condition as connected to service without a separate letter that says service caused it. You still need a diagnosis. You still need service in a place and a time the law covers. This program does not decide either one. It shows the list and the sentence in the law.

Hypertension, which is high blood pressure, and MGUS are named in title 38 of the United States Code, section 1116. The regulation text for section 3.309(e) dated August 27, 2026 does not print those two names. They still count under the statute. Do not let a missing line in that regulation printout talk you out of asking a service officer.

Other names on the herbicide list include type 2 diabetes, ischemic heart disease, and several cancers. Parkinsonism, bladder cancer, and hypothyroidism are also in section 1116. The August 27, 2026 regulation print does not name them. A missing name is not a no. A few conditions have to show up within one year of the last exposure. The screen says which ones.

Vietnam is one herbicide place. It is not the only door. The same screen can show a chronic-disease list for any era, a burn-pit or toxic-exposure list, the Gulf War undiagnosed-illness rule, Camp Lejeune, a prisoner-of-war list, a radiation list, ALS, or a tropical-disease list. If you are still serving, the percent check still works. This program does not file. A miss is not a denial. Direct service connection does not need a special place.

A match on the screen is not an approval and it is not a percent. Take the list to a free accredited veterans service officer. This program does not file the claim and does not promise a result.

### 15. Unemployability

Individual unemployability is a way some veterans are paid at the 100 percent rate when the service-connected conditions keep them from holding a steady job. The number rule is in section 4.16. One disability at 60 percent can meet it. A combined rating of 70 percent with one disability at 40 percent can meet it. One disability can be both arms, or both legs, or one cause, or one body system. Both arms include the bilateral factor.

Two unrelated conditions are not one body system just because nobody typed a body area. This program will not glue them together to force a yes.

A yes on the screen is not a grant. A no on the screen is not a denial. If the conditions stop you from working and the numbers fall short, the screen says to ask a service officer about the extraschedular note. The form people ask about is VA Form 21-8940. This program does not fill it in and does not send it.

### 16. Extra monthly pay

Special monthly compensation is extra pay on top of the combined percent. This program does not store dollar amounts. Dollar amounts change, and a wrong number on a screen is worse than no number. The current table is on VA's own site. Ask a service officer before you count on a figure.

SMC-K is a flag for loss of use, including a creative organ. A diagnostic code of 7522 can raise that flag even at zero percent. SMC-S is a flag when one condition is 100 percent, or one condition is the reason for unemployability, and the other conditions combine to 60 percent or more. SMC-L is a flag when a person needs regular help with daily living. The form people ask about for that help is VA Form 21-2680.

A flag is a reminder to ask. It is not an award. This program will not tell you that you qualify. It will not add up a dollar total.

### 17. Intent to file

An intent to file can hold a start date while you gather records. The rule is section 3.155. The form is VA Form 21-0966. VA can hold that date for up to one year. This program does not file the form. It does not promise a year of back pay. Back pay depends on decisions this program does not make.

If you already have an intent to file, say so, and the reminder stays quiet. If you do not, the screen tells you the form name and that a free accredited representative can help you send it. Your notes stay on this computer. The reminder is not sent to VA by this program.

### 18. Late additions after coding started

Ethan asked for these on 2026-12-31, after the build had started. They are written at the end so the original list above stays as it was, and so these additions stay visible.

He heard the guide three times. Three copies of the page were saying the same words. The page now stays quiet until Hear is tapped. Hear starts one voice. Another copy of this page in the same browser is told to stop.

He, or another person, can speak the walkthrough when the computer voice is annoying. The page offers Computer voice, A person's voice, or No voice. The recording stays on that computer. It is not sent to Google. The computer's own voice is still there for people who want it. No extra voice file is packed into the program. The Lessac voice stays out.

This does not file a claim. A match is not a grant. A miss is not a denial.

Asking for a section number, such as 38 CFR 3.309, opens that saved section from this copy. The print sheet repeats only the words the person typed. It does not write a service story for them. Notes stay on this computer. They are not sent to Google.
