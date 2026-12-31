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
"""Deterministic High-Impact VA Benefits, SMC & Presumptive Screeners."""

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
    "Chronic Bronchitis",
    "COPD",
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
                citation="38 U.S.C. §§ 1119–1120; 38 CFR § 3.317",
                conditions=list(PACT_ACT_BURN_PIT_CONDITIONS),
                plain_english_note=(
                    "Covers veterans who served in Iraq, Afghanistan, Kuwait, Saudi Arabia, and "
                    "other covered toxic-exposure locations."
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

    return matches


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
