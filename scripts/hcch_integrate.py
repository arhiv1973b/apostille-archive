"""Hague 1961 apostille mapping. No SIGNATURE_UNCLEAR smoothing.

Article 5: a completed apostille certifies the authenticity of the signature,
the capacity in which the signer acted, and, where appropriate, the identity
of the seal. Article 7(b): the register must record the name of the person
who signed the public document and the capacity in which that person acted.
Naming only the authority is allowed for unsigned documents. Article 4
requires the model annexed to the Convention; items 2 and 3 of that model
are the signer and the capacity.

A placeholder in those items ("semnatura indescifrabila", "functionar") is
OMITTED_SIGNER_AND_CAPACITY, status VIOLATION_ART_5_AND_7B. It is not an
unclear signature.
"""

from __future__ import annotations

import re
import unicodedata

ANOMALY_FIELD2_MARKERS = (
    "semnatura indescifrabila",
    "unclear signature",
    "неясная подпись",
    "неразборчивая подпись",
)
ANOMALY_FIELD3_MARKERS = ("functionar",)

# Field 2 already fixed in docs/evidence/apostille-defects.md as a
# non-identifying placeholder. Membership is not proof that the attached
# act prints a different name.
UNCLEAR_CODES = frozenset(
    {
        "IT1PD8E29S5F5",
        "DLTP7B8ZHWGQ7",
        "CG0T6Y1TBUEL7",
        "5PWVD5A28PBS8",
        "DFVMD2FQLW5N3",
        "HQ7X9W62GUJL9",
        "BS7XCZF1EUJG3",
        "4O3WF02QGRCI1",
        "DQ1N892ZFXDI3",
        "6R2V5Z4XBZBH8",
        "4J20E98WFY7J2",
        "6OZUD89VBUEJ3",
        "IHW093CZ8U8R7",
    }
)

_STATUS = "VIOLATION_ART_5_AND_7B"
_ARTICLES = ["Art. 4", "Art. 5", "Art. 7(b)"]
_CONTRAST_NOTE = (
    "Competent authority recorded 'semnatura indescifrabila' / 'functionar' "
    "despite printed signer name and official capacity in the attached document."
)
_FACE_NOTE = (
    "Apostille item 2 does not name the signer and/or item 3 does not state "
    "the capacity in which that person acted. Article 5 requires the "
    "certificate to certify both. Article 7(b) requires the register to "
    "record both. Naming only the authority is permitted only for unsigned "
    "documents. Article 4 requires the annexed model, whose items 2 and 3 "
    "are those particulars."
)


_LATIN_FOLD = str.maketrans(
    {
        "ă": "a",
        "â": "a",
        "î": "i",
        "ș": "s",
        "ş": "s",
        "ț": "t",
        "ţ": "t",
        "é": "e",
        "è": "e",
        "ü": "u",
        "ö": "o",
        "ä": "a",
    }
)


def fold(value: str) -> str:
    """Lowercase and fold Romanian diacritics. Does not decompose Cyrillic й."""
    text = unicodedata.normalize("NFC", value or "").lower().translate(_LATIN_FOLD)
    return re.sub(r"\s+", " ", text).strip()


def _field2(meta: dict) -> str:
    return str(meta.get("doc_signed_by_field2") or meta.get("certified_by") or "").strip()


def _field3(meta: dict) -> str:
    return str(meta.get("doc_capacity_field3") or "").strip()


def has_redacted_signer(meta: dict, ap_code: str = "") -> bool:
    folded = fold(_field2(meta))
    return ap_code in UNCLEAR_CODES or any(marker in folded for marker in ANOMALY_FIELD2_MARKERS)


def has_generic_capacity(meta: dict) -> bool:
    folded = fold(_field3(meta))
    if not folded:
        return False
    return any(re.search(rf"\b{re.escape(marker)}\b", folded) for marker in ANOMALY_FIELD3_MARKERS)


def apply_hcch_mapping(
    node: dict,
    meta: dict,
    *,
    ap_code: str = "",
    document_signer: str | None = None,
    document_capacity: str | None = None,
    document_seal: str | None = None,
) -> dict:
    """Write hcch_1961_mapping. Overwrites SIGNATURE_UNCLEAR."""
    field2 = _field2(meta)
    field3 = _field3(meta)
    redacted = has_redacted_signer(meta, ap_code)
    generic = has_generic_capacity(meta)
    signer = (document_signer or "").strip()
    capacity = (document_capacity or "").strip()
    contrast = bool(signer or capacity)

    mapping = {
        "instrument": "HCCH Convention of 5 October 1961",
        "compliance_status": "RECORDED",
        "field_2": field2,
        "field_3": field3,
        "violations": [],
    }
    if redacted or generic:
        note = _CONTRAST_NOTE if contrast else _FACE_NOTE
        mapping["compliance_status"] = _STATUS
        mapping["violations"] = [
            {
                "articles": list(_ARTICLES),
                "type": "OMITTED_SIGNER_AND_CAPACITY",
                "apostille_field_2": field2,
                "apostille_field_3": field3,
                "document_signer": signer or None,
                "document_capacity": capacity or None,
                "document_seal": (document_seal or "").strip() or None,
                "contrast": "PRINTED_IDENTITY_OMITTED_FROM_APOSTILLE" if contrast else None,
                "limbs": {
                    "field_2_not_a_name": redacted,
                    "field_3_generic_capacity": generic,
                },
                "note": note,
            }
        ]
    node["hcch_1961_mapping"] = mapping
    return mapping
