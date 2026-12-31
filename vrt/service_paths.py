# ==============================================================================
# PROGRAM:       vrt/service_paths.py - Service paths for every era
# PROGRAMMER:    Magi 1 (grok)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Tell any veteran or service member which official list might
#                apply. Vietnam is one path. It is not the door to the program.
#                Lists are the words printed in eCFR title 38, issue 2026-08-27.
# ==============================================================================
"""Service-path notes for every era, not only the Vietnam era.

A missing list is not a denial. Direct service connection does not need a
special place. This module does not grant a claim and does not store dollars.
"""

from __future__ import annotations

from datetime import date

from vrt.engine import screen_presumptives


# How the lists are split. These constraints are why the paths are separate.
# The percent check works with no path and no place. That is direct service connection.
# Direct service connection does not need a special country, a war, or a discharge.
# A person still serving can use the percent check. This program does not file.
# The August 27, 2026 title 38 issue does not print "benefits delivery at discharge."
# Do not invent a day count for filing while still serving.
# Women and men use the same check. Guard and Reserve use the same check.
# A match on a list is not a grant. A miss is not a denial.
# 38 CFR 3.309(a) hypertension is the one-year chronic sentence.
# 38 U.S.C. 1116(a)(2)(M) hypertension is the herbicide statute.
# Those are different sentences. Do not collapse them.
# The August 27, 2026 print of 3.309(e) omits five statute names:
# parkinsonism (I), bladder cancer (J), hypothyroidism (K), MGUS (L), hypertension (M).
# They still count under the statute. Note 2 says ischemic heart disease is not hypertension.
# Korean DMZ: the regulation text says April 1, 1968 through August 31, 1971.
# The statute date used for that place starts September 1, 1967. A gap is not a no.
# Do not change the engine's stored window to hide the gap.
# C-123 repeated duty is in 3.307(a)(6). There is no separate button. Absence is not a no.
# 38 CFR 3.320 is titled fine particulate matter. It does not say "burn pit."
# Its disease print is asthma, rhinitis, sinusitis, and the rare cancers in the section.
# Do not add COPD, emphysema, or chronic bronchitis to that sentence.
# Its places are Southwest Asia on or after August 2, 1990, or Afghanistan, Syria,
# Djibouti, or Uzbekistan on or after September 19, 2001.
# Egypt, Jordan, Lebanon, Yemen, and Somalia are not on that location list.
# 38 CFR 3.320a and 3.320b use a wider covered-veteran list.
# Somalia is on that wider list from August 2, 1990, not on the asthma list.
# Egypt, Jordan, Lebanon, and Yemen are on that wider list from September 11, 2001.
# 3.320a prints urinary bladder cancer and ureter cancer.
# 3.320b prints leukemias, myeloma including MGUS, myelodysplastic syndromes, and myelofibrosis.
# That MGUS sentence is not the herbicide statute.
# VA's public burn-pit page names more cancers and breathing illnesses.
# A missing name on this screen is not a no. Do not copy an unconfirmed extra list into 3.320.
# 38 CFR 3.317 undiagnosed illness is Southwest Asia during the Persian Gulf War.
# Afghanistan is not that paragraph. Point that place at the toxic path.
# The printed manifest date in this issue is December 31, 2026.
# Do not say the window was extended. Do not say it is closed forever.
# 3.317(c) is a separate infectious-disease presumption.
# Camp Lejeune includes Marine Corps Air Station New River.
# The window is August 1, 1953 through December 31, 1987, at least 30 days.
# The page cannot add up separate visits. A date overlap is not a 30-day finding.
# Former prisoners of war have two lists. Only the second needs 30 days.
# Radiation activities A through H stay in the note, including Enewetak, Palomares, and Thule.
# ALS is any era and asks for 90 continuous active days.
# Tropical disease is war or peacetime. It is not a Vietnam list.
# The engine date check is used only for herbicide windows.
# Do not send a Gulf War place through the herbicide date table.


# The page offers these checks. The first one needs no place and no era.
PATH_CHOICES: list[tuple[str, str]] = [
    ("anyone", "Just my percents. Any era. No special place."),
    ("chronic", "Chronic disease after I left service. Any era under that rule."),
    ("herbicide", "Herbicide places. Vietnam is one of them, not the only one."),
    ("toxic", "Burn pits, fine particles, or the 2025 toxic-exposure lists."),
    ("gulf", "Gulf War undiagnosed illness in Southwest Asia."),
    ("lejeune", "Camp Lejeune or New River water."),
    ("pow", "I was a prisoner of war."),
    ("radiation", "Radiation-risk activity."),
    ("als", "ALS (Lou Gehrig's disease). Any era."),
    ("tropical", "Tropical disease."),
]

# Places a person can pick. Labels say which rule the place belongs to.
PLACE_CHOICES: list[tuple[str, str]] = [
    ("", "No place, or the check does not need one"),
    ("vietnam", "Herbicide: Vietnam, including offshore waters"),
    ("thailand", "Herbicide: Thailand"),
    ("laos", "Herbicide: Laos"),
    ("cambodia_mimot_krek", "Herbicide: Cambodia, Mimot or Krek"),
    ("guam_american_samoa", "Herbicide: Guam or American Samoa"),
    ("johnston_atoll", "Herbicide: Johnston Atoll"),
    ("korean_dmz", "Herbicide: Korean DMZ"),
    ("iraq", "Southwest Asia: Iraq"),
    ("kuwait", "Southwest Asia: Kuwait"),
    ("saudi_arabia", "Southwest Asia: Saudi Arabia"),
    ("bahrain", "Southwest Asia: Bahrain"),
    ("qatar", "Southwest Asia: Qatar"),
    ("uae", "Southwest Asia: United Arab Emirates"),
    ("oman", "Southwest Asia: Oman"),
    ("gulf_waters", "Southwest Asia: Gulf of Aden, Gulf of Oman, Persian Gulf, Arabian Sea, or Red Sea"),
    ("somalia", "Somalia"),
    ("afghanistan", "Afghanistan"),
    ("syria", "Syria"),
    ("djibouti", "Djibouti"),
    ("uzbekistan", "Uzbekistan"),
    ("egypt", "Egypt"),
    ("jordan", "Jordan"),
    ("lebanon", "Lebanon"),
    ("yemen", "Yemen"),
]

# 38 CFR 3.320(a)(5) and (a)(6). Southwest Asia during the Persian Gulf War.
_SOUTHWEST_ASIA = {
    "iraq",
    "kuwait",
    "saudi_arabia",
    "bahrain",
    "qatar",
    "uae",
    "oman",
    "gulf_waters",
}
# 38 CFR 3.320(a)(5)(ii): these four, on or after September 19, 2001.
_PARTICULATE_SEP19 = {"afghanistan", "syria", "djibouti", "uzbekistan"}
# 38 CFR 3.320a(c)(2): on or after September 11, 2001. Includes the four above.
_COVERED_SEP11 = _PARTICULATE_SEP19 | {"egypt", "jordan", "lebanon", "yemen"}

# Names printed in 38 CFR 3.309(e), issue 2026-08-27. Statute-only names stay out.
_HERBICIDE_PRINTED = (
    "AL amyloidosis",
    "Chloracne or other acneform disease consistent with chloracne",
    "Type 2 diabetes",
    "Hodgkin's disease",
    "Ischemic heart disease",
    "All chronic B-cell leukemias",
    "Multiple myeloma",
    "Non-Hodgkin's lymphoma",
    "Parkinson's disease",
    "Early-onset peripheral neuropathy",
    "Porphyria cutanea tarda",
    "Prostate cancer",
    "Respiratory cancers (lung, bronchus, larynx, or trachea)",
    "Soft-tissue sarcoma (other than osteosarcoma, chondrosarcoma, Kaposi's sarcoma, or mesothelioma)",
)

# Printed chronic names in 38 CFR 3.309(a). Not a herbicide list.
_CHRONIC = (
    "Anemia, primary",
    "Arteriosclerosis",
    "Arthritis",
    "Atrophy, progressive muscular",
    "Brain hemorrhage",
    "Brain thrombosis",
    "Bronchiectasis",
    "Calculi of the kidney, bladder, or gallbladder",
    "Cardiovascular-renal disease, including hypertension",
    "Cirrhosis of the liver",
    "Coccidioidomycosis",
    "Diabetes mellitus",
    "Encephalitis lethargica residuals",
    "Endocarditis",
    "Endocrinopathies",
    "Epilepsies",
    "Hansen's disease",
    "Hodgkin's disease",
    "Leukemia",
    "Lupus erythematosus, systemic",
    "Myasthenia gravis",
    "Myelitis",
    "Myocarditis",
    "Nephritis",
    "Other organic diseases of the nervous system",
    "Osteitis deformans (Paget's disease)",
    "Osteomalacia",
    "Palsy, bulbar",
    "Paralysis agitans",
    "Psychoses",
    "Purpura idiopathic, hemorrhagic",
    "Raynaud's disease",
    "Sarcoidosis",
    "Scleroderma",
    "Sclerosis, amyotrophic lateral",
    "Sclerosis, multiple",
    "Syringomyelia",
    "Thromboangiitis obliterans (Buerger's disease)",
    "Tuberculosis, active",
    "Tumors, malignant, or of the brain or spinal cord or peripheral nerves",
    "Ulcers, peptic (gastric or duodenal)",
)

_TROPICAL = (
    "Amebiasis",
    "Blackwater fever",
    "Cholera",
    "Dracontiasis",
    "Dysentery",
    "Filariasis",
    "Leishmaniasis, including kala-azar",
    "Loiasis",
    "Malaria",
    "Onchocerciasis",
    "Oroya fever",
    "Pinta",
    "Plague",
    "Schistosomiasis",
    "Yaws",
    "Yellow fever",
)

# 38 CFR 3.309(c)(1) does not require 30 days. (c)(2) does.
_POW_ANY = (
    "Psychosis",
    "Any of the anxiety states",
    "Dysthymic disorder (or depressive neurosis)",
    "Organic residuals of frostbite, if the internment climate fits frostbite",
    "Post-traumatic osteoarthritis",
    "Atherosclerotic heart disease or hypertensive vascular disease and their complications",
    "Stroke and its complications",
    "Osteoporosis on or after October 10, 2008, if VA finds PTSD",
)
_POW_30 = (
    "Avitaminosis",
    "Beriberi (including beriberi heart disease)",
    "Chronic dysentery",
    "Helminthiasis",
    "Malnutrition (including optic atrophy associated with malnutrition)",
    "Pellagra",
    "Any other nutritional deficiency",
    "Irritable bowel syndrome",
    "Peptic ulcer disease",
    "Peripheral neuropathy except where directly related to infectious causes",
    "Cirrhosis of the liver",
    "Osteoporosis on or after September 28, 2009",
)

_RADIATION_DISEASES = (
    "Leukemia (other than chronic lymphocytic leukemia)",
    "Cancer of the thyroid",
    "Cancer of the breast",
    "Cancer of the pharynx",
    "Cancer of the esophagus",
    "Cancer of the stomach",
    "Cancer of the small intestine",
    "Cancer of the pancreas",
    "Multiple myeloma",
    "Lymphomas (except Hodgkin's disease)",
    "Cancer of the bile ducts",
    "Cancer of the gall bladder",
    "Primary liver cancer (except if cirrhosis or hepatitis B is indicated)",
    "Cancer of the salivary gland",
    "Cancer of the urinary tract",
    "Bronchiolo-alveolar carcinoma",
    "Cancer of the bone",
    "Cancer of the brain",
    "Cancer of the colon",
    "Cancer of the lung",
    "Cancer of the ovary",
)

_LEJEUNE = (
    "Kidney cancer",
    "Liver cancer",
    "Non-Hodgkin's lymphoma",
    "Adult leukemia",
    "Multiple myeloma",
    "Parkinson's disease",
    "Aplastic anemia and other myelodysplastic syndromes",
    "Bladder cancer",
)

_NOT_A_GRANT = "A match on this page is not a grant and not a denial. This program does not file."
_SOURCE = "Source text: eCFR title 38, issue 2026-08-27."


def _dates(start: date | None, end: date | None) -> tuple[date, date] | None:
    """Return a date pair, or None when both boxes were left empty.

    Args:
        start: First day, or None.
        end: Last day, or None.

    Returns:
        The pair, or None when the person did not enter dates.

    Raises:
        ValueError: One date is missing, or the start is after the end.
    """
    if start is None and end is None:
        return None
    # One filled box is not a service period.
    if start is None or end is None:
        raise ValueError("Add both dates, or leave both blank.")
    if start > end:
        raise ValueError("The start date has to be before the end date.")
    return start, end


def _overlaps(start: date, end: date, win_start: date, win_end: date) -> bool:
    """True when the person's dates share at least one day with the window.

    Args:
        start: Person's first day.
        end: Person's last day.
        win_start: First day of the official window.
        win_end: Last day of the official window.

    Returns:
        Whether the two ranges overlap.
    """
    return not (end < win_start or start > win_end)


def _anyone() -> list[str]:
    """The door is open for every branch and every era.

    Returns:
        Sentences that do not require Vietnam, a war, or a discharge.
    """
    return [
        "This is for anyone who served, or is still serving, in the U.S. armed forces. "
        "That includes the Army, Navy, Marine Corps, Air Force, Space Force, Coast Guard, "
        "National Guard, and Reserve. Women and men use the same check. "
        "You do not have to have served in Vietnam.",
        "A condition can still count when it started in service, was caused by service, "
        "or was made worse by service. No special place is required for that path. "
        "The percent check above works either way.",
        "If you are still serving, you can use the percent check. Filing while you are "
        "still in follows different rules. This program does not file.",
        _NOT_A_GRANT,
    ]


def _chronic() -> list[str]:
    """38 CFR 3.309(a) and the time limits in 3.307(a)(1) and (a)(3).

    Returns:
        The chronic list and who the paragraph covers.
    """
    return [
        "38 CFR § 3.309(a) is a chronic-disease list for wartime service, or peacetime "
        "service on or after January 1, 1947. Section 3.307(a)(1) asks for 90 days or more. "
        "It is not a Vietnam list.",
        "The disease must show to 10 percent or more within 1 year after separation. "
        "Hansen's disease and tuberculosis have 3 years. Multiple sclerosis has 7 years. "
        "That time rule is 38 CFR § 3.307(a)(3).",
        "Printed names: " + "; ".join(_CHRONIC) + ".",
        "Hypertension is inside the chronic name \"cardiovascular-renal disease, including "
        "hypertension,\" on this one-year list. That is a different sentence from the "
        "herbicide statute. Direct service connection can still apply if you served before "
        "the dates in this paragraph.",
        _SOURCE + " " + _NOT_A_GRANT,
    ]


def _herbicide(place: str, span: tuple[date, date] | None) -> list[str]:
    """Herbicide places. Vietnam is one window. Other places have their own dates.

    Args:
        place: Location key, or empty.
        span: Date pair, or None.

    Returns:
        Notes for this place, or a request to pick a place and dates.
    """
    notes = [
        "Herbicide service is one path. Thailand, Laos, a short window in Cambodia, "
        "Guam or American Samoa, Johnston Atoll, and the Korean DMZ are on the same "
        "kind of list. You do not have to have served in Vietnam to use this program.",
        "Air Force or Air Force Reserve members who regularly worked on C-123 aircraft "
        "that sprayed herbicide are named in 38 CFR § 3.307(a)(6). There is no separate "
        "C-123 button. That absence is not a no.",
    ]
    if place == "korean_dmz":
        # The CFR paragraph and the statute date are not the same day. Say both.
        notes.append(
            "The regulation text says April 1, 1968 through August 31, 1971 for units "
            "the Department of Defense lists near the Korean DMZ. A statute date used "
            "for that place starts September 1, 1967. If you served in the gap, ask a "
            "service officer. This page will not call the gap a no."
        )
    if not place or span is None:
        notes.append("Pick the place and both dates. This page will not guess them.")
        notes.append(_NOT_A_GRANT)
        return notes
    match = screen_presumptives(place, span[0], span[1])
    if match is None:
        notes.append(
            "Those dates do not fall inside the window this program has for that place. "
            "This is not a denial."
        )
    else:
        # The date window comes from the engine. The names come from the regulation print.
        printed = "; ".join(_HERBICIDE_PRINTED)
        notes.append(
            "Those dates overlap the window this program has for that place. "
            f"Citation for the window: {match.citation}."
        )
        notes.append(
            "Names printed in 38 CFR § 3.309(e) in the August 27, 2026 issue: " + printed + "."
        )
        notes.append(
            "Chloracne, porphyria cutanea tarda, and early-onset peripheral neuropathy "
            "must show to 10 percent within one year after the last exposure. "
            "38 CFR § 3.307(a)(6)."
        )
        # 38 U.S.C. § 1116(a)(2)(I) through (M). The regulation print omits all five.
        notes.append(
            "38 U.S.C. § 1116(a)(2) also names parkinsonism (I), bladder cancer (J), "
            "hypothyroidism (K), monoclonal gammopathy of undetermined significance (L), "
            "and hypertension (M). That regulation print does not name those five. "
            "They still count under the statute. Note 2 says ischemic heart disease "
            "does not include hypertension."
        )
    notes.append(_SOURCE + " " + _NOT_A_GRANT)
    return notes


def _toxic(place: str, span: tuple[date, date] | None) -> list[str]:
    """Split 38 CFR 3.320 from 3.320a and 3.320b. The location lists differ.

    Args:
        place: Location key.
        span: Date pair, or None.

    Returns:
        The list that actually names this place.
    """
    notes = [
        "Burn pits and other toxic exposure are not a Vietnam-only path. "
        "38 CFR § 3.320, § 3.320a, and § 3.320b name different places.",
    ]
    if not place or span is None:
        notes.append(
            "Pick the place and both dates. Somalia, Egypt, Jordan, Lebanon, and Yemen "
            "are not on every one of those three sections."
        )
        notes.append(_NOT_A_GRANT)
        return notes
    start, end = span
    gulf_open = date(9999, 12, 31)
    in_sw = place in _SOUTHWEST_ASIA and _overlaps(start, end, date(1990, 8, 2), gulf_open)
    in_sep19 = place in _PARTICULATE_SEP19 and _overlaps(start, end, date(2001, 9, 19), gulf_open)
    in_somalia = place == "somalia" and _overlaps(start, end, date(1990, 8, 2), gulf_open)
    in_sep11 = place in _COVERED_SEP11 and _overlaps(start, end, date(2001, 9, 11), gulf_open)
    if in_sw or in_sep19:
        # 3.320's own disease list. Do not add COPD here. The section does not print it.
        notes.append(
            "38 CFR § 3.320 prints asthma, rhinitis, and sinusitis, including rhinosinusitis, "
            "plus these rare cancers: squamous cell carcinoma of the larynx; squamous cell "
            "carcinoma of the trachea; adenocarcinoma of the trachea; salivary gland-type "
            "tumors of the trachea; adenosquamous carcinoma of the lung; large cell carcinoma "
            "of the lung; salivary gland-type tumors of the lung; sarcomatoid carcinoma of "
            "the lung; typical and atypical carcinoid of the lung."
        )
    else:
        notes.append(
            "38 CFR § 3.320's location list for asthma, rhinitis, and sinusitis does not "
            "name this place. That is not a no on every toxic-exposure list."
        )
    if in_sw or in_somalia or in_sep11:
        notes.append(
            "38 CFR § 3.320a prints urinary bladder cancer, including overlapping sites of "
            "the bladder, and ureter cancer, including the ureteric orifice and urachus."
        )
        notes.append(
            "38 CFR § 3.320b prints acute leukemias, chronic leukemias, multiple myelomas "
            "including monoclonal gammopathy of undetermined significance (MGUS), "
            "myelodysplastic syndromes, and myelofibrosis. This MGUS sentence is the "
            "toxic-exposure paragraph, not the herbicide statute."
        )
    if not (in_sw or in_sep19 or in_somalia or in_sep11):
        notes.append(
            "Those dates do not fall inside the windows in § 3.320, § 3.320a, or § 3.320b "
            "for that place. This is not a denial."
        )
    notes.append(
        "VA's public burn-pit page names more cancers and breathing illnesses under the "
        "PACT Act than these three regulation sections print. A missing name here is not a no."
    )
    notes.append(_SOURCE + " " + _NOT_A_GRANT)
    return notes


def _gulf(place: str, span: tuple[date, date] | None) -> list[str]:
    """38 CFR 3.317 undiagnosed illness. Southwest Asia, not every deployment.

    Args:
        place: Location key.
        span: Date pair, or None.

    Returns:
        The undiagnosed-illness rule, or a pointer to the other path.
    """
    notes = [
        "38 CFR § 3.317 is the Southwest Asia undiagnosed-illness rule. "
        "It is not the herbicide list and it is not the only path for a Gulf War veteran.",
        "It covers an undiagnosed illness, and a medically unexplained chronic multisymptom "
        "illness such as chronic fatigue syndrome, fibromyalgia, or a functional "
        "gastrointestinal disorder. The illness must show during that service, or to "
        "10 percent or more not later than December 31, 2026, in the August 27, 2026 text. "
        "This program does not know if a later official page moved that day.",
    ]
    if place in {"afghanistan", "egypt", "jordan", "lebanon", "yemen", "syria", "djibouti", "uzbekistan"}:
        notes.append(
            "Service in that country is not this Southwest Asia paragraph. "
            "Use the burn-pit check for that place."
        )
    elif not place or span is None:
        notes.append("Pick a Southwest Asia place and both dates.")
    elif place not in _SOUTHWEST_ASIA:
        notes.append("That place is not on the Southwest Asia list in this paragraph.")
    elif not _overlaps(span[0], span[1], date(1990, 8, 2), date(9999, 12, 31)):
        notes.append("Those dates are before August 2, 1990. This is not a denial.")
    else:
        notes.append(
            "Those dates meet the service window this paragraph uses for Southwest Asia, "
            "from August 2, 1990 onward. The places are Iraq, Kuwait, Saudi Arabia, the "
            "neutral zone between Iraq and Saudi Arabia, Bahrain, Qatar, the United Arab "
            "Emirates, Oman, the Gulf of Aden, the Gulf of Oman, the Persian Gulf, the "
            "Arabian Sea, the Red Sea, and the airspace above them."
        )
    notes.append(_SOURCE + " " + _NOT_A_GRANT)
    return notes


def _lejeune(span: tuple[date, date] | None) -> list[str]:
    """38 CFR 3.309(f) and 3.307(a)(7). Guard and Reserve are in the sentence.

    Args:
        span: Date pair, or None.

    Returns:
        The water-contamination list and the 30-day rule.
    """
    notes = [
        "Camp Lejeune and Marine Corps Air Station New River are for veterans, former "
        "Reservists, and former National Guard members. Vietnam service is not required. "
        "38 CFR § 3.307(a)(7) and § 3.309(f).",
        "The window in the regulation is August 1, 1953 through December 31, 1987. "
        "The rule asks for at least 30 days, consecutive or not. This page cannot add "
        "up separate visits.",
        "Printed diseases: " + "; ".join(_LEJEUNE) + ".",
    ]
    if span is None:
        notes.append("Add both dates if you want this page to check the window.")
    elif _overlaps(span[0], span[1], date(1953, 8, 1), date(1987, 12, 31)):
        notes.append("Those dates overlap the Camp Lejeune window. The 30-day rule still applies.")
    else:
        notes.append("Those dates are outside the Camp Lejeune window. This is not a denial.")
    notes.append(_SOURCE + " " + _NOT_A_GRANT)
    return notes


def _pow() -> list[str]:
    """38 CFR 3.309(c). Two lists. Only the second needs 30 days.

    Returns:
        Both prisoner-of-war lists.
    """
    return [
        "Former prisoners of war have their own list in 38 CFR § 3.309(c). "
        "Any era can use the percent check. This list does not ask for Vietnam.",
        "With no minimum number of days: " + "; ".join(_POW_ANY) + ".",
        "If the internment was at least 30 days, the regulation also names: "
        + "; ".join(_POW_30) + ".",
        _SOURCE + " " + _NOT_A_GRANT,
    ]


def _radiation() -> list[str]:
    """38 CFR 3.309(d). Activities A through H, shortened but not dropped.

    Returns:
        The disease list and the radiation-risk activities.
    """
    return [
        "38 CFR § 3.309(d) is for a radiation-exposed veteran, including a Reserve "
        "member on a covered duty period. It is not limited to one war.",
        "Printed diseases: " + "; ".join(_RADIATION_DISEASES) + ".",
        "Radiation-risk activities printed in that paragraph include: onsite participation "
        "in an atmospheric nuclear test, and underwater detonations count as atmospheric; "
        "occupation of Hiroshima or Nagasaki from August 6, 1945 through July 1, 1946; "
        "certain World War II internment in Japan; at least 250 days before February 1, 1992 "
        "at the gaseous diffusion plants in Paducah, Portsmouth, or K25 at Oak Ridge, with "
        "the monitoring rule in the paragraph; Amchitka Island before January 1, 1974 for "
        "the Long Shot, Milrow, or Cannikin tests; the Special Exposure Cohort cross-reference; "
        "Enewetak Atoll cleanup from January 1, 1977 through December 31, 1980; Palomares, "
        "Spain, from January 17, 1966 through March 31, 1967; and Thule Air Force Base, "
        "Greenland, from January 21, 1968 through September 25, 1968.",
        _SOURCE + " " + _NOT_A_GRANT,
    ]


def _als() -> list[str]:
    """38 CFR 3.318. Ninety continuous days. Any later diagnosis date.

    Returns:
        The ALS rule in plain words.
    """
    return [
        "38 CFR § 3.318 is amyotrophic lateral sclerosis, also called ALS or Lou Gehrig's "
        "disease. It can manifest at any time after release from active service. "
        "The paragraph asks for 90 days of active, continuous service. It does not ask "
        "for a particular war or country.",
        "The presumption does not apply if the evidence shows it was not incurred in "
        "service, or if it is due to willful misconduct, or if the 90 days are missing.",
        _SOURCE + " " + _NOT_A_GRANT,
    ]


def _tropical() -> list[str]:
    """38 CFR 3.309(b) and the time rule in 3.307(a)(4).

    Returns:
        The tropical-disease names and the time rule.
    """
    return [
        "38 CFR § 3.309(b) is for tropical service, in war or in peacetime. "
        "It is not a Vietnam list.",
        "Section 3.307(a)(4) says the disease must show to 10 percent within 1 year "
        "after separation, or during an incubation period that standard treatises put "
        "in the service. A disease caused by treatment of a tropical disease can count too.",
        "Printed names: " + "; ".join(_TROPICAL) + ".",
        _SOURCE + " " + _NOT_A_GRANT,
    ]


# Date rules shared by every path.
# Both dates empty means the person did not ask for a window check.
# One filled date is refused. A start after the end is refused.
# The anyone path is called without dates so a leftover box cannot block the percent.
# Unknown path keys fall through to anyone. That is the open door, not an error page.
# Herbicide dates go through the existing engine window. Other paths do not.
# A dollar sign in any sentence stops the page. Pay amounts are not stored here.
# The source line names eCFR title 38, issue 2026-08-27.
# Do not replace that line with a blog list or a VA.gov extra cancer list.
# Guard, Reserve, and a person still in uniform stay on the anyone path.
# Peacetime service can use the chronic list when the 1947 date fits.
# Space Force is a branch on the anyone path. It is not a separate presumptive.
# The page must keep saying a match is not a grant and a miss is not a denial.
# Offshore Vietnam waters use the same herbicide window as the engine key "vietnam."
# A sailor who never went ashore is not told the path is closed.
# Johnston Atoll is a herbicide place. It is not a burn-pit place.
# Somalia on the toxic path can meet 3.320a and 3.320b and still miss 3.320.
# Say that split in the note. Do not hide it to make one shorter sentence.
# The Gulf War path does not end the war on a date this issue does not print.
# A neutral zone between Iraq and Saudi Arabia is part of the Southwest Asia list.
# Airspace over those waters is part of the same paragraph.
# Do not drop a place to make the menu shorter.
def explain_service(path: str, place: str = "", start: date | None = None, end: date | None = None) -> list[str]:
    """Return the plain notes for one service path.

    Args:
        path: A key from PATH_CHOICES. Unknown keys use the anyone path.
        place: A key from PLACE_CHOICES, or empty.
        start: Optional first day.
        end: Optional last day.

    Returns:
        Sentences safe to show. None contain a dollar sign.

    Raises:
        ValueError: The dates are half filled or backwards.
    """
    # Dates are checked once so every path treats a backwards range the same way.
    span = _dates(start, end)
    chosen = path or "anyone"
    if chosen == "chronic":
        notes = _chronic()
    elif chosen == "herbicide":
        notes = _herbicide(place, span)
    elif chosen == "toxic":
        notes = _toxic(place, span)
    elif chosen == "gulf":
        notes = _gulf(place, span)
    elif chosen == "lejeune":
        notes = _lejeune(span)
    elif chosen == "pow":
        notes = _pow()
    elif chosen == "radiation":
        notes = _radiation()
    elif chosen == "als":
        notes = _als()
    elif chosen == "tropical":
        notes = _tropical()
    else:
        notes = _anyone()
    # A pay table must not sneak into a service note.
    for line in notes:
        if "$" in line:
            raise RuntimeError("A service note contained a dollar amount.")
    return notes
