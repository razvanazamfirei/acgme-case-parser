"""
Anesthesia Type Mapping Rules.

This file contains mappings to convert various anesthesia type descriptions
from source data into standardized anesthesia type categories.

FIELDS EXTRACTED:
- Anesthesia Type (GA, MAC, Spinal, Epidural, CSE, DPE)
- Procedure-driven MAC inference (when no airway is documented)

MODIFICATION GUIDE:
The mapping uses keyword matching. If a keyword is found in the input text,
it maps to the corresponding standardized type.

To add a new mapping:
1. Add the keyword (in uppercase) as a key
2. Map it to one of the standardized types:
   - "GA" (General Anesthesia)
   - "MAC" (Monitored Anesthesia Care)
   - "Spinal"
   - "Epidural"
   - "CSE" (Combined Spinal-Epidural)
   - "DPE" (Dural Puncture Epidural)

MATCHING BEHAVIOR:
- Keywords are matched against UPPERCASE input text
- First matching keyword wins
- If no match found, original input is returned unchanged
"""

import re
from typing import Literal

# ============================================================================
# ANESTHESIA TYPE MAPPINGS
# ============================================================================
# Maps keywords found in anesthesia type field to standardized categories
CSE_LABELS = (
    "CSE",
    "COMBINED SPINAL-EPIDURAL",
    "COMBINED SPINAL EPIDURAL",
    "COMBINED SPINAL\u2013EPIDURAL",
)

_DPE_LABEL = re.compile(
    r"(?:DPE|DURAL[ \u2013-]PUNCTURE[ \u2013-]EPIDURAL(?:\s*\(DPE\))?)"
)


def dual_neuraxial_label(value: object) -> Literal["CSE", "DPE"] | None:
    """Match explicit technique labels only, never infer DPE from a plain epidural."""
    if not isinstance(value, str):
        return None
    label = value.strip().upper()
    if label in CSE_LABELS:
        return "CSE"
    if _DPE_LABEL.fullmatch(label):
        return "DPE"
    return None


ANESTHESIA_MAPPING = {
    # Combined techniques must match before either individual component.
    **dict.fromkeys(CSE_LABELS, "CSE"),
    # Epidural anesthesia
    "EPIDURAL": "Epidural",
    # Spinal anesthesia
    "SPINAL": "Spinal",
    # Monitored Anesthesia Care / Sedation
    "MAC": "MAC",
    "MONITORED ANESTHESIA CARE": "MAC",
    "CONSCIOUS SEDATION": "MAC",
    "MODERATE SEDATION": "MAC",
    "SEDATION": "MAC",
    # General Anesthesia
    "INTUBAT": "GA",  # Intubation routine/complex in CSV v2 airway field
    "LMA": "GA",  # Supraglottic device implies GA in this workflow
    "SUPRAGLOTTIC": "GA",
    "GENERAL": "GA",
    "GETA": "GA",
    "ENDOTRACHEAL": "GA",  # Endotracheal intubation implies GA
    "ETT": "GA",
    "DOUBLE LUMEN": "GA",
    "DOUBLE-LUMEN": "GA",
}


# Procedure keywords inferred as MAC only when no airway was documented.
MAC_WITHOUT_AIRWAY_PROCEDURE_KEYWORDS = (
    "AMPUTATION FOOT",
    "AMPUTATION METATARSAL",
    "AMPUTATION TOE",
    "COLONOSCOPY",
    "CYSTO",
    "CYSTOURETHROSCOPY",
    "DILATION AND CURETTAGE",
    "EGD FLEXIBLE",
    "HYSTEROSCOPY",
    "INDUCED ABORTION DILATION",
    "INSERTION INTRAUTERINE DEVICE",
    "MECHANICAL THROMBECTOMY",
    "PROSTATE NEEDLE BIOPSY",
    "SIGMOIDOSCOPY",
    "TREATMENT MISSED ABORTION",
    "VASECTOMY",
)


MAC_NOTE_KEYWORDS = (
    "MONITORED ANESTHESIA CARE",
    "CONSCIOUS SEDATION",
    "MODERATE SEDATION",
    "MINIMAL SEDATION",
    "TWILIGHT",
    "SEDATED BUT CONVERSANT",
    "REMAINED AWAKE",
    "AWAKE AND CONVERSANT",
)


GA_NOTE_KEYWORDS = (
    "GENERAL ANESTHESIA",
    "GETA",
    "GEN ENDOTRACHEAL",
    "DOUBLE LUMEN",
    "DOUBLE-LUMEN",
)
