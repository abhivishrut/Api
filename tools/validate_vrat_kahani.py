# -*- coding: utf-8 -*-
"""
Strict Validation & Certification Suite for unified vrat_kahani.json.
Verifies:
- BOM-free UTF-8
- Pure moral_stories.json category-keyed root layout (6 Vrat categories, 0 stray root keys)
- All 17 selectable stories/chapters (12 original Vrat stories + 5 Satyanarayan chapters)
- Complete 23-language coverage for category titles, story translations, flat lang keys, pujan/aartis
- Zero trailing single pipes, zero zero-width spaces, zero Devanagari/cross-script leaks across ALLOWED_BANDS
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VK_PATH = ROOT / "vrat_kahani.json"

EXPECTED_CATS = [
    "karwa-chauth",
    "ahoi-ashtami",
    "panch-mahotsav-diwali",
    "govardhan-puja",
    "bhaiya-dooj",
    "satyanarayan-vrat-katha",
]
EXPECTED_LANGS = [
    "hi", "en", "pa", "bn", "te", "mr", "ta", "gu", "kn", "ml", "or",
    "as", "ur", "sa", "mai", "ne", "kok", "sd", "doi", "ks", "mni", "brx", "sat"
]
INDIC_FULL_NAMES = [
    "bengali", "telugu", "marathi", "tamil", "gujarati", "kannada",
    "malayalam", "odia", "punjabi", "assamese", "urdu", "sanskrit",
    "maithili", "nepali", "konkani", "sindhi", "dogri", "kashmiri",
    "manipuri", "bodo", "santali"
]

ALLOWED_BANDS = {
    "hi": r"\u0900-\u097f", "mr": r"\u0900-\u097f", "sa": r"\u0900-\u097f",
    "mai": r"\u0900-\u097f", "ne": r"\u0900-\u097f", "kok": r"\u0900-\u097f",
    "doi": r"\u0900-\u097f", "brx": r"\u0900-\u097f",
    "pa": r"\u0a00-\u0a7f\u0964-\u0965",
    "bn": r"\u0980-\u09ff\u0964-\u0965", "as": r"\u0980-\u09ff\u0964-\u0965",
    "gu": r"\u0a80-\u0aff\u0964-\u0965", "or": r"\u0b00-\u0b7f\u0964-\u0965",
    "ta": r"\u0b80-\u0bff\u0964-\u0965", "te": r"\u0c00-\u0c7f\u0964-\u0965",
    "kn": r"\u0c80-\u0cff\u0964-\u0965", "ml": r"\u0d00-\u0d7f\u0964-\u0965",
    "ur": r"\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff",
    "sd": r"\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff",
    "ks": r"\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff",
    "mni": r"\uabc0-\uabff\uaae0-\uaaff\u0964-\u0965",
    "sat": r"\u1c50-\u1c7f\u0964-\u0965",
}
COMMON_CHARS = r"\s\d.,;:()?!\-—–'\"/।॥+|@#&%*\[\]\u200c\u200d\u2018\u2019\u201c\u201d،؛؟۔…°"
SPEED_TRAP_RX = re.compile(
    r"(ଶୀଘ୍ର|ଫାଷ୍ଟ|फस्ट|फास्ट|ફાસ્ટ|ఫాస్ట్|ಫಾಸ್ಟ್|ഫാസ്റ്റ്|ஃபாஸ்ட்|ফাষ্ট|ਤੇਜ਼|ਤੇਜ|ଦ୍ରୁତ|দ্রুত|ਤੇਜ|تیز|فاسٹ|فاسٽ|جلدی|جلدي|ڦاسٽ|ꯐꯥꯁ꯭ꯠ|ᱩᱥᱟᱹᱨᱟ|വേഗ|ವೇಗ|வேக|వేగ)"
)


def validate():
    raw = VK_PATH.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf"), "Unexpected UTF-8 BOM"
    data = json.loads(raw.decode("utf-8"))

    assert list(data.keys()) == EXPECTED_CATS, f"Root keys mismatch: {list(data.keys())}"

    warnings = []
    seen_story_ids = set()
    total_stories = 0

    for slug, cat in data.items():
        for k in ("id", "category_image_url", "category_title", "category_title_english", "category_title_translations", "stories"):
            assert k in cat, f"Missing {k} in category {slug}"

        for code in EXPECTED_LANGS:
            assert cat["category_title_translations"].get(code), f"Missing category_title_translations[{code}] in {slug}"
            assert cat.get(f"category_title_{code}"), f"Missing category_title_{code} in {slug}"
            assert code in cat["translations"], f"Missing category translations[{code}] in {slug}"
            ct = cat["category_title_translations"][code]
            if code in ALLOWED_BANDS:
                bad = re.findall(f"[^{ALLOWED_BANDS[code]}{COMMON_CHARS}]", ct)
                if bad:
                    warnings.append(f"Category title leak {slug}/{code}: {sorted(set(bad))[:4]}")
            if code != "hi" and SPEED_TRAP_RX.search(ct):
                warnings.append(f"Vrat->speed trap in {slug}/{code} category_title: {ct}")

        stories = cat["stories"]
        assert len(stories) >= 1, f"Empty stories in {slug}"
        if slug == "satyanarayan-vrat-katha":
            assert len(stories) == 5, f"Expected 5 Satyanarayan chapters, got {len(stories)}"

        for st in stories:
            total_stories += 1
            sid = st["id"]
            assert isinstance(sid, int) and sid not in seen_story_ids, f"Invalid/dup id {sid}"
            seen_story_ids.add(sid)
            for k in ("title", "content", "image_url", "title_english", "title_hinglish", "content_english", "content_hinglish", "translations"):
                assert isinstance(st.get(k), str) or k == "translations", f"Missing/bad {k} in story {sid}"
                if k != "image_url" and k != "translations":
                    assert st[k].strip(), f"Empty {k} in story {sid}"
            for fn in INDIC_FULL_NAMES:
                assert st.get(f"title_{fn}", "").strip(), f"Empty title_{fn} in story {sid}"
                assert st.get(f"content_{fn}", "").strip(), f"Empty content_{fn} in story {sid}"

            for code in EXPECTED_LANGS:
                tr = st["translations"].get(code, {})
                t_val = tr.get("title", "")
                c_val = tr.get("content", "")
                assert t_val.strip() and c_val.strip(), f"Empty title/content in story {sid} ({slug}) lang {code}"
                assert "\u200b" not in t_val and "\u200b" not in c_val, f"ZWSP in story {sid} lang {code}"
                assert not t_val.rstrip().endswith("|") and not c_val.rstrip().endswith("|"), f"Trailing pipe in story {sid} lang {code}"

                if code not in ("hi", "en") and "व्रत" in st["title"] and SPEED_TRAP_RX.search(t_val):
                    warnings.append(f"Vrat->speed trap in story {sid} ({slug}/{code}) title: {t_val}")
                comb = f"{t_val} {tr.get('synopsis','')} {c_val}"
                if code in ALLOWED_BANDS:
                    rx = re.compile(f"[^{ALLOWED_BANDS[code]}{COMMON_CHARS}]")
                    bad_ch = rx.findall(comb)
                    if bad_ch:
                        warnings.append(f"Story {sid} ({slug}) {code} cross-script leak: {sorted(set(bad_ch))[:5]}")
                if len(st["content"]) >= 120 and code != "sa" and len(c_val) < int(0.30 * len(st["content"])):
                    warnings.append(f"Possible truncated content in story {sid} {code} ({len(st['content'])}->{len(c_val)})")

        # Check ritual blocks (category translations, pujan_vidhi, ujman_vidhi, festivals, samagri, vyapar, aartis, vedic mantras)
        def scan_val(label, code, txt):
            if not txt or "\u200b" in txt or txt.rstrip().endswith("|"):
                warnings.append(f"Empty/ZWSP/pipe in {label} ({slug}/{code})")
                return
            if code in ALLOWED_BANDS:
                bad = re.findall(f"[^{ALLOWED_BANDS[code]}{COMMON_CHARS}]", txt)
                if bad:
                    warnings.append(f"Ritual leak {label} ({slug}/{code}): {sorted(set(bad))[:4]}")

        for code in EXPECTED_LANGS:
            ctr = cat["translations"][code]
            scan_val("cat.tr", code, f"{ctr['vrat_name']} {ctr['tithi']} {ctr['significance']}")
            if "pujan_vidhi" in cat:
                pv = cat["pujan_vidhi"]["translations"][code]
                scan_val("pujan_vidhi", code, f"{pv['title']} {pv['description']} {' '.join(pv['steps'])}")
            if "ujman_vidhi" in cat:
                uv = cat["ujman_vidhi"]["translations"][code]
                scan_val("ujman_vidhi", code, f"{uv['title']} {uv['procedure']}")
            for idx_d, d in enumerate(cat.get("five_days_festivals", [])):
                dtr = d["translations"][code]
                scan_val(f"day{idx_d+1}", code, " ".join(str(v) for k, v in dtr.items() if k != "language"))
            for idx_p, item_p in enumerate(cat.get("pujan_samagri_translations", {}).get(code, [])):
                if item_p.strip().isdigit() or not re.sub(r"[\d.\s]+", "", item_p).strip():
                    warnings.append(f"Empty/numeric samagri[{idx_p}] in {slug}/{code}: {item_p!r}")
                scan_val(f"samagri[{idx_p}]", code, item_p)
            for idx_vp, vp in enumerate(cat.get("vyapar_and_office_pujan", [])):
                vtr = vp["translations"][code]
                scan_val(f"vyapar[{idx_vp}]", code, " ".join(str(v) for k, v in vtr.items() if k != "language"))
            for mk, mv in cat.get("vedic_mantras_and_shanti_path", {}).items():
                mtr = mv["translations"][code]
                scan_val(f"vedic.{mk}", code, f"{mtr['title']} {mtr['mantra']} {mtr['meaning']}")

        for aa in cat.get("aartis", []):
            for code in EXPECTED_LANGS:
                atr = aa["translations"][code]
                scan_val(f"aarti.{aa['aarti_id']}", code, f"{atr['title']} {atr['deity']} {atr['lyrics']}")

    assert total_stories == 17, f"Expected 17 total stories/chapters, got {total_stories}"
    print(f"File size: {len(raw)/1024:.1f} KB (clean UTF-8 without BOM)")
    print(f"Categories verified: {len(data)} | Selectable stories/chapters: {total_stories} | Localized story entries: {total_stories * 23} (17 x 23)")
    print(f"Warnings: {len(warnings)}")
    if warnings:
        print("Sample warnings:", warnings[:12])
    assert len(warnings) == 0, f"Validation found {len(warnings)} warnings"
    print("\n[CERTIFIED] vrat_kahani.json passed 100% of moral_stories schema, Satyanarayan merge, and script purity checks!")


if __name__ == "__main__":
    validate()
