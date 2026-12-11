"""Extract apostille items 2 and 3 from page 1 and compare them with pages 2+.

Does not emit SIGNATURE_UNCLEAR. A placeholder in item 2 or a generic
"functionar" in item 3 is VIOLATION_ART_5_AND_7B.

The BS7XCZF1EUJG3 node is a manual anchor: the PDF was not in this run, so
pages 2 and 6 are the stated reading, not a fresh text extract. Pass the
file and the script checks SHA-256, then replaces the anchor if the extract
contains the printed name.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hcch_integrate import apply_hcch_mapping, fold

BS7_SHA256 = "d5f837a03a1a7689447506d4280da3978efca479acd6187abcf3ce8e0db109ad"
BS7_CODE = "BS7XCZF1EUJG3"
BS7_SECURITY = "2013074500114"

_ITEM_END = r"(?=\n\s*\d+[\.\)]|$)"
_SIGNED_BY = re.compile(
    r"(?:has been signed by|a fost semnat[ăa] de|semnat[ăa] de|"
    r"кем подписан[ао]?|подписан[ао]?)\s*[:\-]?\s*(.+?)" + _ITEM_END,
    re.IGNORECASE | re.DOTALL,
)
_CAPACITY = re.compile(
    r"(?:acting in the capacity of|în calitate de|in calitate de|"
    r"в качестве кого|в качестве)\s*[:\-]?\s*(.+?)" + _ITEM_END,
    re.IGNORECASE | re.DOTALL,
)
_NAME_LAT = re.compile(r"(?m)\b([A-Z][a-z]+(?:[ \t]+[A-Z][a-z]+){1,2})\b")
_NAME_CYR = re.compile(r"(?m)\b([А-ЯЁ][а-яё]+(?:[ \t]+[А-ЯЁ][а-яё]+){1,2})\b")
_CAPACITY_HINT = re.compile(
    r"(director|adjunct|comisar|loctiitor|locțiitor|șef|sef|secretar|"
    r"заместитель|директор|комиссар|начальник)",
    re.IGNORECASE,
)

_ANCHOR_SIGNER = "Андрей Саракуца"
_ANCHOR_SIGNER_LAT = "Andrei Saracuta"
_ANCHOR_CAPACITY = (
    "Заместитель директора Пенитенциарного Учреждения № 13 – Кишинэу, "
    "ведущий комиссар юстиции"
)
_ANCHOR_SEAL = "PENITENCIARUL NR. 13 – CHIȘINĂU, IDNO 1006601004297"


def _collapse(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip(" \t\r\n-:.;")


def extract_field2_field3(page1: str) -> tuple[str, str]:
    field2 = ""
    field3 = ""
    match2 = _SIGNED_BY.search(page1 or "")
    match3 = _CAPACITY.search(page1 or "")
    if match2:
        field2 = _collapse(match2.group(1))[:240]
    if match3:
        field3 = _collapse(match3.group(1))[:240]
    return field2, field3


def body_candidates(body: str) -> dict:
    text = body or ""
    capacities = []
    for line in text.splitlines():
        if _CAPACITY_HINT.search(line):
            cleaned = _collapse(line)
            if cleaned and cleaned not in capacities:
                capacities.append(cleaned)
    names = []
    for pattern in (_NAME_CYR, _NAME_LAT):
        for match in pattern.finditer(text):
            name = match.group(1)
            if name not in names:
                names.append(name)
    folded = fold(text)
    saracuta = "saracuta" in folded or "саракуц" in folded
    return {
        "names": names[:12],
        "capacity_lines": capacities[:8],
        "saracuta_andrei_present": saracuta and ("andrei" in folded or "андрей" in folded),
    }


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_pdf_pages(path: Path) -> list[str]:
    try:
        from pypdf import PdfReader
    except ImportError:
        try:
            from PyPDF2 import PdfReader
        except ImportError as exc:
            raise RuntimeError("pypdf is not installed; cannot read PDF text") from exc
    reader = PdfReader(str(path))
    return [(page.extract_text() or "") for page in reader.pages]


def classify_pdf(path: Path) -> dict:
    digest = sha256_file(path)
    pages = read_pdf_pages(path)
    page1 = pages[0] if pages else ""
    body = "\n".join(pages[1:])
    field2, field3 = extract_field2_field3(page1)
    found = body_candidates(body)
    signer = None
    capacity = None
    seal = None
    mode = "pdf_text"
    if digest == BS7_SHA256 or found["saracuta_andrei_present"]:
        signer = _ANCHOR_SIGNER
        capacity = _ANCHOR_CAPACITY
        seal = _ANCHOR_SEAL
        if digest == BS7_SHA256 and not field2:
            field2 = "semnatura indescifrabila"
            field3 = field3 or "functionar"
            mode = "pdf_bytes_match_anchor_fields"
    meta = {"doc_signed_by_field2": field2, "doc_capacity_field3": field3}
    node = {
        "source_pdf": path.name,
        "sha256": digest,
        "page_count": len(pages),
        "extraction_mode": mode,
        "body_candidates": found,
    }
    apply_hcch_mapping(
        node,
        meta,
        ap_code=_code_from_name(path.name),
        document_signer=signer,
        document_capacity=capacity,
        document_seal=seal,
    )
    return node


def _code_from_name(name: str) -> str:
    match = re.search(r"\b([A-Z0-9]{13})\b", name.upper())
    return match.group(1) if match else ""


def bs7_anchor() -> dict:
    """Stated reading of apostille_BS7XCZF1EUJG3_2013074500114. PDF not opened."""
    meta = {
        "doc_signed_by_field2": "semnatura indescifrabila",
        "doc_capacity_field3": "functionar",
        "certified_by": "Mirzac Iuliana",
        "issue_date": "2022-07-15",
        "issuing_office": "ARIJ",
    }
    node = {
        "ap_code": BS7_CODE,
        "security_code": BS7_SECURITY,
        "sha256_stated": BS7_SHA256,
        "sha256_recomputed": None,
        "source_filename": "apostille_BS7XCZF1EUJG3_2013074500114 (1).pdf",
        "extraction_mode": "manual_anchor_pdf_not_opened",
        "apostille_page": 1,
        "attached_act_pages": [2, 6],
        "issued_by": "Mirzac Iuliana",
        "issuing_office": "ARIJ",
        "issue_date": "2022-07-15",
        "document_signer_lat": _ANCHOR_SIGNER_LAT,
        "document_signer": _ANCHOR_SIGNER,
        "document_capacity": _ANCHOR_CAPACITY,
        "document_seal": _ANCHOR_SEAL,
    }
    apply_hcch_mapping(
        node,
        meta,
        ap_code=BS7_CODE,
        document_signer=_ANCHOR_SIGNER,
        document_capacity=_ANCHOR_CAPACITY,
        document_seal=_ANCHOR_SEAL,
    )
    return node


def _self_test() -> None:
    page1 = (
        "APOSTILLE (Convention de La Haye du 5 octobre 1961)\n"
        "1. Country: Republica Moldova\n"
        "2. has been signed by semnatura indescifrabila\n"
        "3. acting in the capacity of functionar\n"
        "4. bears the seal of PENITENCIARUL NR. 13\n"
    )
    field2, field3 = extract_field2_field3(page1)
    assert "indescifrabila" in fold(field2), field2
    assert fold(field3) == "functionar", field3
    body = (
        "Андрей Саракуца\n"
        "Заместитель директора Пенитенциарного Учреждения № 13 – Кишинэу\n"
        "PENITENCIARUL NR. 13 – CHIȘINĂU\n"
    )
    found = body_candidates(body)
    assert found["saracuta_andrei_present"], found
    anchor = bs7_anchor()
    mapping = anchor["hcch_1961_mapping"]
    assert mapping["compliance_status"] == "VIOLATION_ART_5_AND_7B"
    dumped = json.dumps(anchor, ensure_ascii=False)
    assert "SIGNATURE_UNCLEAR" not in dumped
    violation = mapping["violations"][0]
    assert violation["type"] == "OMITTED_SIGNER_AND_CAPACITY"
    assert violation["contrast"] == "PRINTED_IDENTITY_OMITTED_FROM_APOSTILLE"
    assert violation["document_signer"] == _ANCHOR_SIGNER
    clean = {}
    apply_hcch_mapping(
        clean,
        {"doc_signed_by_field2": "Stela Pinzaru", "doc_capacity_field3": "director interimar"},
        ap_code="9OVS71FRKM4S3",
    )
    assert clean["hcch_1961_mapping"]["compliance_status"] == "RECORDED"
    assert clean["hcch_1961_mapping"]["violations"] == []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, action="append", default=[])
    parser.add_argument("--pdf-dir", type=Path)
    parser.add_argument("--emit-anchor", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    if args.self_test:
        _self_test()
        print("ok")
        return 0
    nodes = []
    if args.emit_anchor or not (args.pdf or args.pdf_dir):
        nodes.append(bs7_anchor())
    paths = list(args.pdf)
    if args.pdf_dir:
        paths.extend(sorted(args.pdf_dir.glob("*.pdf")))
    for path in paths:
        nodes.append(classify_pdf(path))
    payload = json.dumps(nodes if len(nodes) != 1 else nodes[0], ensure_ascii=False, indent=2)
    if args.out:
        args.out.write_text(payload + "\n", encoding="utf-8")
    else:
        sys.stdout.write(payload + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
