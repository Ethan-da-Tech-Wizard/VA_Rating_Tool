# ==============================================================================
# PROGRAM:       vrt/smc_and_presumptives.py - SMC, Intent to File & Presumptives
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Deterministic screeners for high-impact VA benefits:
#                - Intent to File (38 CFR § 3.155 / VA Form 21-0966)
#                - Special Monthly Compensation SMC-K, SMC-S, SMC-L (38 CFR § 3.350)
#                - Presumptive conditions: Agent Orange (38 CFR § 3.309(e)),
#                  PACT Act (38 U.S.C. § 1120), Gulf War (§ 3.317), Camp Lejeune,
#                  Radiation, and Former POW.
#                - Secondary service connection suggestions (38 CFR § 3.310).
# ==============================================================================
"""Deterministic screeners for intent to file, special monthly pay, and presumptions.

The percent page does not read the keyword lists in this file.
It reads vrt.service_paths. Keep these notes from contradicting that page.
A match is not a grant. A miss is not a denial. This program does not file.
Do not store a dollar amount. Pay tables change.
Hypertension in 38 CFR 3.309(a) is the one-year chronic sentence.
Hypertension in 38 U.S.C. 1116(a)(2)(M) is the herbicide statute.
The August 27, 2026 print of 3.309(e) does not name that statute list.
38 CFR 3.320 prints asthma, rhinitis, and sinusitis. It does not print COPD.
Do not cite 3.317 as the burn-pit section. 3.317 is Southwest Asia undiagnosed illness.
Afghanistan is not that undiagnosed paragraph.
The printed manifest date in that issue is December 31, 2026.
Do not say the sunset was removed.
Egypt is not on the 3.320 asthma location list.
Camp Lejeune includes New River and asks for 30 days.
The page cannot add up separate visits.
ALS asks for 90 continuous days and is not limited to one war.
A person still serving can use the percent check.
The words benefits delivery at discharge are not in the regulation issue we read.
Do not invent a day count in a new sentence on the page.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Dict, List

from vrt.va_math import Disability, combine_descending


@dataclass(frozen=True)
class BenefitAlert:
    """Plain-English alert for a high-impact VA benefit to discuss with a VSO."""

    title: str
    citation: str
    form: str
    plain_english_summary: str


@dataclass(frozen=True)
class PresumptiveMatch:
    """Verified presumptive condition list matching a veteran's service era/location."""

    program: str
    citation: str
    conditions: List[str]
    plain_english_note: str


# Curated 38 CFR § 3.309(e) + PACT Act Agent Orange / Herbicide presumptive list
AGENT_ORANGE_CONDITIONS = [
    "Type 2 Diabetes Mellitus",
    "Ischemic Heart Disease",
    "Hypertension (High Blood Pressure - PACT Act)",
    "Monoclonal Gammopathy of Undetermined Significance (MGUS - PACT Act)",
    "Peripheral Neuropathy (Early-Onset)",
    "Parkinson's Disease & Parkinsonism",
    "Prostate Cancer",
    "Respiratory Cancers (Lung, Bronchus, Larynx, Trachea)",
    "Bladder Cancer",
    "Hodgkin's Disease",
    "Non-Hodgkin's Lymphoma",
    "Multiple Myeloma",
    "AL Amyloidosis",
    "Soft-Tissue Sarcomas",
    "Chloracne",
    "Hypothyroidism",
    "Porphyria Cutanea Tarda",
]

# Curated PACT Act burn-pit / toxic exposure presumptives (38 U.S.C. § 1120)
PACT_ACT_BURN_PIT_CONDITIONS = [
    "Asthma (diagnosed after service)",
    "Chronic Rhinitis",
    "Chronic Sinusitis",
    "Constrictive / Obliterative Bronchiolitis",
    "Sleep Apnea (note: not automatic PACT presumptive; check direct/secondary link)",
    "Brain Cancer / Glioblastoma",
    "Gastrointestinal & Kidney Cancers",
    "Lymphoma & Melanoma",
    "Pancreatic & Reproductive Cancers",
    "Sarcoidosis & Pulmonary Fibrosis",
]

# Curated Secondary Service Connection Map (38 CFR § 3.310)
SECONDARY_LINKS: Dict[str, List[str]] = {
    "diabetes": ["Peripheral Neuropathy", "Erectile Dysfunction (SMC-K)", "Diabetic Retinopathy", "Hypertension", "Kidney Disease"],
    "ptsd": ["Sleep Apnea (aggravation)", "GERD / Acid Reflux", "Migraines / Headaches", "Bruxism / TMJ", "Erectile Dysfunction (SSRI side effect, SMC-K)"],
    "knee": ["Opposite Knee Strain (altered gait)", "Hip Strain", "Lower Back (Lumbar) Strain"],
    "back": ["Lower Extremity Radiculopathy / Sciatica (can trigger bilateral factor)", "Depression / Anxiety secondary to chronic pain"],
    "tinnitus": ["Sleep Disturbance / Insomnia", "Anxiety / Depression"],
}


def screen_smc_and_itf(disabilities: List[Disability], flags: Dict[str, object]) -> List[BenefitAlert]:
    """Screens for Intent to File, SMC-K, SMC-S (including Bradley v. Peake), and SMC-L.

    Args:
        disabilities: List of service-connected or candidate Disability objects.
        flags: Boolean/ID indicators (e.g., has_active_itf, tdiu_single_driver_id,
               smc_k_qualifying, housebound_in_fact, needs_adl_help_or_bedridden).

    Returns:
        List of BenefitAlert objects with exact CFR citations and VA forms.
    """
    alerts: List[BenefitAlert] = []

    # 1. Intent to File (38 CFR § 3.155 / VA Form 21-0966)
    if not flags.get("has_active_itf"):
        alerts.append(
            BenefitAlert(
                title="Intent to File (Protect Your Back-Pay Date)",
                citation="38 CFR § 3.155",
                form="VA Form 21-0966",
                plain_english_summary=(
                    "If you have not filed an Intent to File yet, submitting VA Form 21-0966 "
                    "locks in your effective date for up to 1 year while you gather records."
                ),
            )
        )

    # 2. SMC-K (38 U.S.C. § 1114(k) / 38 CFR § 3.350(a))
    if any(d.dc_code == "7522" for d in disabilities) or flags.get("smc_k_qualifying"):
        alerts.append(
            BenefitAlert(
                title="Special Monthly Compensation (SMC-K)",
                citation="38 U.S.C. § 1114(k); 38 CFR § 3.350(a)",
                form="Included on claim / VA Form 21-526EZ",
                plain_english_summary=(
                    "Extra monthly pay on top of your regular rating for loss or loss of use of a "
                    "creative organ (e.g., Erectile Dysfunction DC 7522), hand, foot, eye, or hearing."
                ),
            )
        )

    # 3. SMC-S Housebound (38 U.S.C. § 1114(s) / 38 CFR § 3.350(i); Bradley v. Peake)
    driver_id = flags.get("tdiu_single_driver_id") or next((d.id for d in disabilities if d.percent == 100), None)
    if driver_id is not None:
        remaining_vals = [Decimal(d.percent) for d in disabilities if d.id != driver_id and d.percent > 0]
        remaining_combined = int(combine_descending(remaining_vals))
        if remaining_combined >= 60 or flags.get("housebound_in_fact"):
            alerts.append(
                BenefitAlert(
                    title="Special Monthly Compensation — Housebound (SMC-S)",
                    citation="38 U.S.C. § 1114(s); 38 CFR § 3.350(i)",
                    form="Statutory / VA Form 21-2680 (if housebound-in-fact)",
                    plain_english_summary=(
                        "You may qualify for the higher Housebound rate (100% single condition "
                        "or single-condition TDIU, plus separate conditions combining to 60% or more)."
                    ),
                )
            )

    # 4. SMC-L Aid & Attendance (38 U.S.C. § 1114(l) / 38 CFR § 3.350(b))
    if flags.get("needs_adl_help_or_bedridden") or flags.get("bilateral_blind_or_both_feet"):
        alerts.append(
            BenefitAlert(
                title="Special Monthly Compensation — Aid & Attendance (SMC-L)",
                citation="38 U.S.C. § 1114(l); 38 CFR § 3.350(b) & § 3.352",
                form="VA Form 21-2680",
                plain_english_summary=(
                    "Higher monthly support if you need regular help from another person with "
                    "dressing, bathing, eating, or staying safe at home."
                ),
            )
        )

    return alerts


# Keyword screen. The home page does not call this function.
# "gulf" returns both the toxic note and the Southwest Asia undiagnosed note.
# "afghanistan" returns the toxic note only. It must not return the undiagnosed note.
# "vietnam" returns the herbicide list, including the statute names.
# A keyword miss returns an empty list. An empty list is not a denial.
# COPD stays off the burn-pit condition array because 3.320 does not print it.
# Sleep apnea stays labeled as not an automatic presumptive.
# The chronic keyword "all" is a magic word from the older tests. Leave it working.
# Do not treat that magic word as a grant for every disease.
def screen_presumptives(era_or_location: str) -> List[PresumptiveMatch]:
    """Returns verified presumptive condition lists for a veteran's service location/era.

    Args:
        era_or_location: Lowercase keyword such as "vietnam", "thailand", "pact",
                         "burn_pit", "gulf_war", "camp_lejeune", "pow", or "radiation".

    Returns:
        List of matching PresumptiveMatch objects.
    """
    key = era_or_location.strip().lower()
    matches: List[PresumptiveMatch] = []

    # Vietnam / Thailand / Laos / Guam / Korean DMZ Agent Orange presumptives
    if any(k in key for k in ("vietnam", "thailand", "laos", "cambodia", "guam", "dmz", "agent_orange")):
        matches.append(
            PresumptiveMatch(
                program="Agent Orange / Herbicide Presumptives (incl. PACT Act)",
                citation="38 CFR § 3.307(a)(6) & § 3.309(e); 38 U.S.C. § 1116",
                conditions=list(AGENT_ORANGE_CONDITIONS),
                plain_english_note=(
                    "If you served in Vietnam (1962-01-09 to 1975-05-07) or other covered herbicide "
                    "areas, VA presumes these conditions are service-connected without a nexus letter. "
                    "Hypertension and MGUS are named in 38 U.S.C. § 1116(a)(2)(M) and (L). "
                    "The eCFR § 3.309(e) issue dated 2026-08-27 does not print those two names. "
                    "They still count under the statute. This is not a grant."
                ),
            )
        )

    # Post-9/11 & Gulf War Burn Pits / Toxic Exposure (PACT Act)
    if any(k in key for k in ("pact", "burn", "iraq", "afghanistan", "kuwait", "sw_asia", "gulf")):
        matches.append(
            PresumptiveMatch(
                program="PACT Act Burn Pit & Toxic Exposure Presumptives",
                citation="38 U.S.C. §§ 1119, 1120; 38 CFR §§ 3.320, 3.320a, 3.320b",
                conditions=list(PACT_ACT_BURN_PIT_CONDITIONS),
                plain_english_note=(
                    "38 CFR 3.320 prints asthma, rhinitis, and sinusitis for the places that section names. "
                    "It does not print COPD. VA's public page names more. A missing name is not a no."
                ),
            )
        )

    # Camp Lejeune contaminated water
    if "lejeune" in key:
        matches.append(
            PresumptiveMatch(
                program="Camp Lejeune Contaminated Water (1953-08-01 to 1987-12-31, 30+ days)",
                citation="38 CFR § 3.307(a)(7) & § 3.309(f)",
                conditions=[
                    "Adult Leukemia", "Aplastic Anemia", "Bladder Cancer", "Kidney Cancer",
                    "Liver Cancer", "Multiple Myeloma", "Non-Hodgkin's Lymphoma", "Parkinson's Disease",
                ],
                plain_english_note="Requires 30+ cumulative days at Camp Lejeune or MCAS New River during 1953–1987.",
            )
        )

    # Gulf War Undiagnosed Illness & MUCMI (38 CFR § 3.317 / 38 U.S.C. § 1117)
    # Afghanistan is not the Southwest Asia undiagnosed paragraph. Keep it off this keyword.
    if any(k in key for k in ("gulf", "sw_asia", "iraq", "kuwait", "mucmi", "undiagnosed")):
        matches.append(
            PresumptiveMatch(
                program="Gulf War Undiagnosed Illness & MUCMI (PACT Act Extended)",
                citation="38 CFR § 3.317; 38 U.S.C. § 1117",
                conditions=[
                    "Chronic Fatigue Syndrome (CFS)",
                    "Fibromyalgia",
                    "Irritable Bowel Syndrome (IBS) & Functional GI Disorders",
                    "Undiagnosed Chronic Joint/Muscle Pain, Fatigue, Headaches, or Sleep Issues (6+ months)",
                ],
                plain_english_note=(
                    "This is the Southwest Asia undiagnosed-illness rule in the August 27, 2026 text. "
                    "The printed manifest date is not later than December 31, 2026. This is not a grant."
                ),
            )
        )

    # Ionizing Radiation / Atomic Veterans (38 CFR § 3.309(d) & § 3.311)
    if any(k in key for k in ("radiation", "atomic", "nuclear", "hiroshima", "nagasaki", "enewetak", "thule")):
        matches.append(
            PresumptiveMatch(
                program="Ionizing Radiation / Atomic Veterans Presumptives",
                citation="38 CFR § 3.309(d) & § 3.311",
                conditions=[
                    "Leukemia (except CLL)", "Thyroid, Breast, Pharynx, Esophagus, Stomach, Small Intestine, Pancreas Cancers",
                    "Multiple Myeloma & Lymphomas (except Hodgkin's)",
                    "Lung, Bone, Brain, Colon, Ovary, Urinary Tract, Bile Duct, Gallbladder, Liver, Salivary Gland Cancers",
                ],
                plain_english_note=(
                    "Covers atmospheric nuclear tests, Hiroshima/Nagasaki occupation, and cleanup missions. "
                    "Non-presumptive cancers use DTRA dose reconstruction (highest-level range rule, § 3.311)."
                ),
            )
        )

    # Former Prisoners of War (38 CFR § 3.309(c))
    if any(k in key for k in ("pow", "prisoner")):
        matches.append(
            PresumptiveMatch(
                program="Former Prisoner of War (POW) Presumptives",
                citation="38 CFR § 3.309(c)(1)–(2)",
                conditions=[
                    "Any length: Psychosis, Anxiety States, Depression, Frostbite Residuals, Post-Traumatic Osteoarthritis, Heart/Hypertensive Disease, Stroke, Osteoporosis (with PTSD)",
                    "30+ days: IBS, Peptic Ulcer, Peripheral Neuropathy, Cirrhosis, Malnutrition/Beriberi/Pellagra",
                ],
                plain_english_note="Applies at 10%+ at any time after release.",
            )
        )

    # All-Era 1-Year / 3-Year / 7-Year / Lifetime Chronic Diseases (38 CFR § 3.307(a)(3) & § 3.309(a))
    if any(k in key for k in ("all", "chronic", "1_year", "discharge", "separation", "active", "bdd", "korea", "cold_war")):
        matches.append(
            PresumptiveMatch(
                program="All-Era Chronic Diseases Within 1 Year of Discharge (90+ Continuous Days)",
                citation="38 CFR § 3.307(a)(3) & § 3.309(a); § 3.318 (ALS)",
                conditions=[
                    "1 Year: Arthritis, Hypertension, Diabetes Mellitus, Peptic Ulcers, Epilepsy, Valvular Heart Disease, Nephritis, Sarcoidosis, Malignant Tumors",
                    "3 Years: Active Tuberculosis & Hansen's Disease",
                    "7 Years: Multiple Sclerosis (MS)",
                    "Lifetime (No Time Limit): Amyotrophic Lateral Sclerosis (ALS, § 3.318)",
                ],
                plain_english_note="Applies to veterans of ANY era with 90+ continuous active-duty days.",
            )
        )

    return matches


# Active-duty, Guard, and Reserve guidance.
# The percent page covers them with the anyone path instead of this function.
# A veteran status returns no alert from this function. That is not a denial.
# The percent check still works for that person.
# Women and men are not separate statuses here.
# Peacetime service is not rejected here.
# This function must not be the only door onto the program.
# Direct service connection needs no special place.
# A Guard or Reserve member uses the same percent check.
# Still serving is allowed on the percent check.
# The program does not file a pre-separation claim from this note.
# Dollar amounts stay out of every alert in this file.
# Take a list to a free accredited representative. This file does not decide the claim.
# A blank keyword is not a person who failed to qualify.
# Leave the older test words "all" and "atomic" working.
# Do not add a phone number or a pay rate to an alert.
def screen_service_member_pathway(
    service_status: str,
    days_until_separation: int | None = None,
) -> List[BenefitAlert]:
    """Guides active-duty, Reserve/Guard, and separated veterans on their filing pathway.

    Args:
        service_status: "active_duty", "reserve_guard", or "veteran".
        days_until_separation: Optional days remaining before ETS/retirement (for active duty).

    Returns:
        List of BenefitAlert objects tailored to the user's military status.
    """
    status = service_status.strip().lower()
    alerts: List[BenefitAlert] = []

    if status == "active_duty":
        # Benefits Delivery at Discharge (BDD): 180 to 90 days before separation
        if days_until_separation is not None and 90 <= days_until_separation <= 180:
            alerts.append(
                BenefitAlert(
                    title="BDD Window Open (180–90 Days Before Separation)",
                    citation="VA Pre-Discharge BDD Program; 38 CFR § 3.303",
                    form="BDD Claim + Separation Health Assessment (SHA Part A)",
                    plain_english_summary=(
                        "You are in the Benefits Delivery at Discharge (BDD) window! Submit your "
                        "Service Treatment Records and SHA Part A now to aim for a rating right at separation."
                    ),
                )
            )
        else:
            alerts.append(
                BenefitAlert(
                    title="Active-Duty Direct Service Connection & Presumption of Soundness",
                    citation="38 U.S.C. § 1111; 38 CFR § 3.303 & § 3.304(b)",
                    form="VA Form 21-526EZ (or BDD at 180–90 days out)",
                    plain_english_summary=(
                        "Get every symptom documented in your Service Treatment Records before separation. "
                        "Conditions not noted at entrance are presumed sound unless clearly pre-existing and not aggravated."
                    ),
                )
            )
    elif status == "reserve_guard":
        alerts.append(
            BenefitAlert(
                title="National Guard & Reserve Line-of-Duty (LOD) Rules",
                citation="38 U.S.C. § 101(24); 38 CFR § 3.6(c)–(e)",
                form="Line of Duty (LOD) Determination + DD-214 / Drill Orders",
                plain_english_summary=(
                    "Active Duty for Training (ADT) covers diseases and injuries in the line of duty; "
                    "weekend drills (IDT) cover injuries, heart attacks, and strokes (including direct travel)."
                ),
            )
        )

    return alerts


def suggest_secondaries(primary_condition_keyword: str) -> List[str]:
    """Suggests recognized 38 CFR § 3.310 secondary conditions to ask a doctor/VSO about.

    Args:
        primary_condition_keyword: Plain-English primary condition (e.g., "diabetes", "ptsd", "knee").

    Returns:
        List of secondary condition strings.
    """
    q = primary_condition_keyword.strip().lower()
    results: List[str] = []
    for key, items in SECONDARY_LINKS.items():
        if key in q:
            results.extend(items)
    return results
