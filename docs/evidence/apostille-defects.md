# APOSTILLE DEFECTS REGISTER
## Field 2 Violations — Art. 5 Hague Convention 1961

---

## Legal Basis

**Art. 5, Hague Convention 1961** requires that apostille **Field 2** contain:
> *"the name and surname or the title of the person who has signed the public document"*

**Field 7** identifies the head of the apostille authority (certified via e-signature/digital certificate).

**The violation:** Field 2 was left blank or filled with *"semnatura indescifrabila"* (illegible signature) — meaning the physical signature exists, but the **printed identification of the signatory was deliberately omitted**.

This makes independent verification (graphological comparison against specimen signatures at the Ministry of Justice) **impossible** — which is the legal effect sought by the omission.

---

## Defective Apostilles — Complete Register

| Code | Date | Authority | Signer Field 2 | Position | Violation |
|------|------|-----------|---------------|----------|-----------|
| `IT1PD8E29S5F5` | 30.01.2023 | Directia de Arhiva | **semnatura indescifrabila** | sef | ✗ Art. 5 |
| `DLTP7B8ZHWGQ7` | 08.07.2022 | Directia de Arhiva | **semnatura indescifrabila** | Functionar | ✗ Art. 5 |
| `CG0T6Y1TBUEL7` | 12.07.2022 | Curtea Suprema | **semnatura indescifrabila** | Functionar | ✗ Art. 5 |
| `5PWVD5A28PBS8` | 22.09.2022 | Directia de Arhiva | OK (no name) | Sef | ✗ Art. 5 |
| `DFVMD2FQLW5N3` | 14.12.2022 | Directia de Arhiva | **semnatura indescifrabila** | sef | ✗ Art. 5 |
| `HQ7X9W62GUJL9` | 20.04.2022 | Penitenciarul Nr.15 | **semnatura indescifrabila** | sef | ✗ Art. 5 |
| `BS7XCZF1EUJG3` | 15.07.2022 | Directia de Arhiva | **semnatura indescifrabila** | Functionar | ✗ Art. 4, 5, 7(b) |
| `4O3WF02QGRCI1` | 30.01.2023 | Directia de Arhiva | **semnatura indescifrabila** | sef | ✗ Art. 5 |
| `DQ1N892ZFXDI3` | 13.03.2023 | Directia de Arhiva | **semnatura indescifrabila** | Functionar | ✗ Art. 5 |
| `6R2V5Z4XBZBH8` | 20.07.2022 | Directia de Politie | **semnatura indescifrabila** | sef | ✗ Art. 5 |
| `4J20E98WFY7J2` | 03.10.2022 | Directia de Arhiva | **semnatura indescifrabila** | secretar | ✗ Art. 5 |
| `6OZUD89VBUEJ3` | 01.11.2022 | Directia Gen. Locativ | **semnatura indescifrabila** | sef | ✗ Art. 5 |
| `IHW093CZ8U8R7` | 03.08.2022 | Directia de Arhiva | **semnatura indescifrabila** | Functionar | ✗ Art. 5 |

**Total defective: 13 of 90 = 14.4%**

---

## Officials Identified (Pattern Analysis)

| Official | Count | Pattern |
|----------|-------|---------|
| Guzun Corneliu | 7 | Signed without printed name identification |
| Miron Aliona | 6 | Signed without printed name identification |
| Iordan Iurie | 6 | Signed without printed name identification |

The repetition across these three officials across multiple dates and authorities constitutes **systematic practice**, not individual error.

---

## Legal Consequence

Under Art. 5 Hague Convention, an apostille without legible signatory identification in Field 2:
1. **Cannot be verified** via graphological comparison
2. **Has no legal force abroad** — the certifying authority cannot be identified
3. Constitutes **defective performance** of a paid-for public service
4. May constitute **procedural fraud** where the defect is systematic and the victim status of the document holder was known to state authorities

---

## BS7XCZF1EUJG3 — not SIGNATURE_UNCLEAR

Status: **VIOLATION_ART_5_AND_7B**. Type: **OMITTED_SIGNER_AND_CAPACITY**.

`SIGNATURE_UNCLEAR` is rejected for this file. The certificate does not say that a signature could not be read. Item 2 is the placeholder `semnatura indescifrabila`. Item 3 is the generic `functionar`. The attached act prints both the name and the office.

| | Apostille, page 1 (Mirzac Iuliana, ARIJ, 15.07.2022) | Attached act, pages 2 and 6 |
|---|---|---|
| Signer | `semnatura indescifrabila` | Андрей Саракуца (Andrei Saracuta), printed |
| Capacity | `functionar` | Заместитель директора Пенитенциарного учреждения № 13 – Кишинэу, ведущий комиссар юстиции |
| Seal | not identified as the signer's office | PENITENCIARUL NR. 13 – CHIȘINĂU, IDNO 1006601004297 |

Security code `2013074500114`. Stated SHA-256 of `apostille_BS7XCZF1EUJG3_2013074500114 (1).pdf`: `d5f837a03a1a7689447506d4280da3978efca479acd6187abcf3ce8e0db109ad` (stated, not recomputed in this commit).

- **Art. 5** — the apostille certifies the signature and the capacity in which the signer acted. A placeholder plus a generic office certifies neither.
- **Art. 7(b)** — the register must record the name of the person who signed and the capacity. Naming only the authority is allowed only for unsigned documents. This act is signed, and the name is printed on it.
- **Art. 4** — the certificate must follow the annexed model. Items 2 and 3 of that model are the signer and the capacity. They were filled with non-identifying text.

Node: `nodes/BS7XCZF1EUJG3_hcch1961.json`. Classifier: `scripts/hcch_integrate.py`. Page-1 extractor and page-2+ compare: `scripts/build_apostille_provenance.py`.

---

*Last updated: 11 December 2026*
