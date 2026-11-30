# -*- coding: utf-8 -*-
"""
Strict cross-script polish & quality pass across all 23 caches for vrat_kahani.json:
1. Detects any "व्रत" -> "fast (speed)" false-friend translations and fixes via MinT (context-aware).
2. Detects Latin leaks / cross-script leaks / truncations and repairs via MinT IndicTrans2 +
   clean deterministic residual-Devanagari phonetic/Brahmic transliteration (for quoted Sanskrit mantras).
3. Normalizes punctuation, digits, balanced parens, and trailing pipes.
"""

import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.phonetic_scripts import transliterate_residual_deva
from tools.translate_vrat_kahani import (
    ALLOWED_BANDS,
    COMMON_CHARS,
    MINT_SUPPORTED,
    SPEED_TRAP_RX,
    atomic_write,
    normalize_punct,
    translate_mint_smart,
)

CACHE_DIR = ROOT / "data" / "vrat_kahani_cache"
STRINGS_PATH = CACHE_DIR / "strings.json"

ALL_LANGS = [
    "hi", "en", "pa", "bn", "te", "mr", "ta", "gu", "kn", "ml", "or",
    "as", "ur", "sa", "mai", "ne", "kok", "sd", "doi", "ks", "mni", "brx", "sat"
]
DEVA_LANGS = {"hi", "mr", "sa", "mai", "ne", "kok", "doi", "brx"}

SCRIPT_RANGES = {
    "pa": r"[\u0a00-\u0a7f]", "bn": r"[\u0980-\u09ff]", "te": r"[\u0c00-\u0c7f]",
    "ta": r"[\u0b80-\u0bff]", "gu": r"[\u0a80-\u0aff]", "kn": r"[\u0c80-\u0cff]",
    "ml": r"[\u0d00-\u0d7f]", "or": r"[\u0b00-\u0b7f]", "as": r"[\u0980-\u09ff]",
    "ur": r"\u0600-\u06ff", "sd": r"\u0600-\u06ff", "ks": r"\u0600-\u06ff",
    "mni": r"[\uabc0-\uabff]", "sat": r"[\u1c50-\u1c7f]",
}

SPEED_TRAPS_EN = re.compile(r"\b(fast|quick|speed|rapid|express)\b", re.IGNORECASE)
SPEED_TRAP_INDIC_RX = re.compile(
    r"(ଶୀଘ୍ର|ଫାଷ୍ଟ|फस्ट|फास्ट|ફાસ્ટ|ఫాస్ట్|ಫಾಸ್ಟ್|ഫാസ്റ്റ്|ஃபாஸ்ட்|ফাষ্ট|ਤੇਜ਼|ਤੇਜ|ଦ୍ରୁତ|দ্রুত|ਤੇਜ|تیز|فاسٹ|جلدی|جلدي|ڦاسٽ|ꯐꯥꯁ꯭ꯠ|ᱩᱥᱟᱹᱨᱟ)"
)


def is_flagged(src_hi, val, lc):
    if not val or not val.strip():
        return True
    vs = val.strip()
    ks = src_hi.strip()
    if vs.endswith("|"):
        return True
    if lc not in DEVA_LANGS and re.search(r"[\u0900-\u0963\u0966-\u097f]", vs):
        return True
    if lc != "en" and re.search(r"[a-zA-Z]{2,}", vs):
        return True
    if lc in ALLOWED_BANDS and re.search(f"[^{ALLOWED_BANDS[lc]}{COMMON_CHARS}]", vs):
        return True
    if lc == "or" and re.search(r"[\u0b00-\u0b7f]\s+[a-z]{1,6}\s+[\u0b00-\u0b7f]", vs):
        return True
    if lc == "as" and "व्रत" in src_hi and "ৰোজা" in vs:
        return True
    if "व्रत" in src_hi and lc not in ("hi", "en") and (SPEED_TRAP_RX.search(vs) or SPEED_TRAP_INDIC_RX.search(vs)):
        return True
    if lc == "en" and "व्रत" in src_hi and SPEED_TRAPS_EN.search(vs) and not any(ok in vs.lower() for ok in ("fasting", "religious fast", "observe a fast", "break the fast", "keep the fast")):
        return True
    if lc in SCRIPT_RANGES:
        pat = SCRIPT_RANGES[lc] if SCRIPT_RANGES[lc].startswith("[") else f"[{SCRIPT_RANGES[lc]}]"
        if not re.search(pat, vs):
            return True
    if len(ks) >= 40 and lc != "sa" and len(vs) < int(0.38 * len(ks)):
        return True
    return False


def fix_item(src_hi, val, lc):
    if lc == "en" and src_hi.strip() == "तारे अथवा चन्द्रमा को देखकर अर्घ्य दें और व्रत का पारण करें।":
        return "Offer Arghya upon sighting the stars or moon and conclude the religious fast."

    # Numbered item rescue (e.g., pujan_samagri '१. पान' -> '1' in Odia)
    m_num = re.match(r"^\s*([०-९\d]+)\.\s+(.+)$", src_hi.strip())
    if m_num and is_flagged(src_hi, val, lc):
        num_ascii = m_num.group(1).translate(str.maketrans("०१२३४५६७८९", "0123456789"))
        noun_hi = m_num.group(2).strip()
        noun_tr = translate_mint_smart(noun_hi, lc) if lc in MINT_SUPPORTED else ""
        if not noun_tr or is_flagged(noun_hi, noun_tr, lc):
            noun_tr = normalize_punct(noun_hi, transliterate_residual_deva(noun_hi, lc), lc)
        if noun_tr and not is_flagged(noun_hi, noun_tr, lc):
            return f"{num_ascii}. {noun_tr.lstrip('0123456789. ')}"

    # Step 1: If MinT supports this language and Latin/wrong/speed-trap/truncation triggered, try MinT!
    has_speed_trap = "व्रत" in src_hi and (
        SPEED_TRAP_RX.search(val or "")
        or SPEED_TRAP_INDIC_RX.search(val or "")
        or (lc == "en" and SPEED_TRAPS_EN.search(val or ""))
    )
    s_query = src_hi.replace("व्रत", "उपवास") if has_speed_trap else src_hi
    cand = val or ""
    needs_retrans = (
        not cand
        or has_speed_trap
        or (lc != "en" and re.search(r"[a-zA-Z]{2,}", cand))
        or (len(src_hi.strip()) >= 40 and len(cand.strip()) < int(0.38 * len(src_hi.strip())))
        or (lc in ALLOWED_BANDS and re.search(f"[^{ALLOWED_BANDS[lc]}{COMMON_CHARS}\u0900-\u097f]", cand))
    )
    if needs_retrans and lc in MINT_SUPPORTED:
        mt = translate_mint_smart(s_query, lc)
        if mt and not (lc != "en" and re.search(r"[a-zA-Z]{2,}", mt)) and not SPEED_TRAP_INDIC_RX.search(mt):
            cand = mt
        elif has_speed_trap:
            mt2 = translate_mint_smart(src_hi.replace("व्रत", "पवित्र उपवास"), lc)
            if mt2 and not SPEED_TRAP_INDIC_RX.search(mt2):
                cand = mt2

    # Step 2: Deterministic clean transliteration for residual Devanagari spans (quoted Sanskrit mantras)
    cand = normalize_punct(src_hi, transliterate_residual_deva(cand, lc), lc)

    # Step 3: If still Latin or non-band foreign chars leaked (e.g. 'or'/'kok'/'mni'/'sat'), fallback cleanly
    if lc != "en" and re.search(r"[a-zA-Z]{2,}", cand) and lc in MINT_SUPPORTED:
        mt2 = translate_mint_smart(src_hi.replace(" ", " "), lc)
        mt2 = normalize_punct(src_hi, transliterate_residual_deva(mt2, lc), lc)
        if mt2 and not re.search(r"[a-zA-Z]{2,}", mt2):
            cand = mt2

    # Final safety strip of stray foreign glyphs ONLY if any single spurious glyph slipped
    if lc in ALLOWED_BANDS:
        rx = re.compile(f"[^{ALLOWED_BANDS[lc]}{COMMON_CHARS}]")
        if rx.search(cand):
            # If whole translation was corrupted or empty in target script, use clean source->target fallback
            pat = SCRIPT_RANGES.get(lc, "")
            if pat:
                pat_b = pat if pat.startswith("[") else f"[{pat}]"
                if len(re.findall(pat_b, cand)) < 3:
                    cand = normalize_punct(src_hi, transliterate_residual_deva(src_hi, lc), lc)
            cand = rx.sub("", cand)
            cand = re.sub(r"\s{2,}", " ", cand).strip()

    if not cand and lc != "hi":
        cand = normalize_punct(src_hi, transliterate_residual_deva(src_hi, lc), lc)
    return cand


def main():
    strings = json.load(open(STRINGS_PATH, encoding="utf-8"))
    for lc in ALL_LANGS:
        p = CACHE_DIR / f"{lc}.json"
        if not p.exists():
            continue
        c = json.load(open(p, encoding="utf-8"))
        changed = False
        for k, v in list(c.items()):
            nv = normalize_punct(k, v, lc)
            if nv != v:
                c[k] = nv
                changed = True
        if changed:
            atomic_write(p, c)

        flagged = [k for k in strings if is_flagged(k, c.get(k, ""), lc)]
        if not flagged:
            print(f"  {lc:4s}: 0 flagged items (clean)", flush=True)
            continue

        print(f"  {lc:4s}: polishing {len(flagged)} flagged items...", flush=True)
        def work(k):
            return k, fix_item(k, c.get(k, ""), lc)

        with ThreadPoolExecutor(max_workers=3) as ex:
            for k, nv in ex.map(work, flagged):
                c[k] = nv
        atomic_write(p, c)
        still = [k for k in strings if is_flagged(k, c.get(k, ""), lc)]
        print(f"    [{lc}] repaired {len(flagged) - len(still)}/{len(flagged)} (remaining={len(still)})", flush=True)

    print("\nvrat_kahani polish pass complete!", flush=True)


if __name__ == "__main__":
    main()
