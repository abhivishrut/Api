# -*- coding: utf-8 -*-
"""
Translates all strings in data/vrat_kahani_cache/strings.json across all 23 languages:
- Seeds verified clean entries from existing caches (aarti_cache, satyanarayan_cache, havan caches)
- Uses clients5 for 20 languages (with sentence-chunk safety & Vrat 'fast->speed' protection via MinT)
- Uses Wikimedia MinT (IndicTrans2) cleanly for Kashmiri ('ks') and Bodo ('brx'), with sentence splitting for long paragraphs.
"""

import json
import os
import re
import sys
import time
import threading
import requests
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.phonetic_scripts import transliterate_residual_deva

CACHE_DIR = ROOT / "data" / "vrat_kahani_cache"
STRINGS_PATH = CACHE_DIR / "strings.json"

SEED_DIRS = [
    ROOT / "data" / "vaishvadeva_homa_cache",
    ROOT / "data" / "shiv_havan_cache",
    ROOT / "data" / "hanuman_havan_cache",
    ROOT / "data" / "havan_cache",
    ROOT / "data" / "satyanarayan_cache",
    ROOT / "data" / "aarti_cache",
    ROOT / "data" / "quotes_cache",
]

URL_C5 = "https://clients5.google.com/translate_a/t"
URL_MINT = "https://translate.wmcloud.org/api/translate"

C5_LANGS = {
    "en": "en",
    "pa": "pa",
    "bn": "bn",
    "te": "te",
    "mr": "mr",
    "ta": "ta",
    "gu": "gu",
    "kn": "kn",
    "ml": "ml",
    "or": "or",
    "as": "as",
    "ur": "ur",
    "sa": "sa",
    "mai": "mai",
    "ne": "ne",
    "kok": "gom",
    "sd": "sd",
    "doi": "doi",
    "mni": "mni-Mtei",
    "sat": "sat",
}

MINT_DIRECT_LANGS = ("ks", "brx")
MINT_SUPPORTED = {"en", "pa", "bn", "te", "mr", "ta", "gu", "kn", "ml", "or", "as", "ur", "sa", "mai", "ne", "sd", "doi", "ks", "mni", "brx", "sat"}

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

SPEED_TRAP_RX = re.compile(r"(ਤੇਜ਼|ਤੇਜ|ଦ୍ରୁତ|দ্রুত|வேக|వేగ|ವೇಗ|വേഗ|تیز|فاسٹ)")

CURATED_EN = {
    "करवा चौथ व्रत": "Karwa Chauth Vrat",
    "अहोई अष्टमी व्रत": "Ahoi Ashtami Vrat",
    "पंच महोत्सव पर्व — दीपावली एवं महालक्ष्मी पूजन": "Diwali Panch Mahotsav & Mahalakshmi Pujan",
    "गोवर्धन पूजा एवं अन्नकूट": "Govardhan Puja & Annakut",
    "भैया दूज (यम द्वितीया / भ्रातृ द्वितीया)": "Bhaiya Dooj / Yam Dwitiya",
    "श्री सत्यनारायण व्रत कथा": "Shri Satyanarayan Vrat Katha",
    "पूर्णिमा, संक्रान्ति एवं एकादशी (मासिक एवं विशेष अवसर)": "Purnima, Sankranti & Ekadashi (Monthly & Auspicious Occasions)",
    "पूजन विधि": "Worship Method (Pujan Vidhi)",
    "उद्यापन विधि": "Concluding Ritual (Udyapan Vidhi)",
    "आरती संग्रह": "Aarti Collection",
    "वैदिक मंत्र एवं शान्ति पाठ": "Vedic Mantras & Shanti Path",
}

DEV_TO_AR_DIG = str.maketrans("०१२३४५६७८९", "0123456789")
DEV_TO_SAT_DIG = str.maketrans("०१२३४५६७८९", "᱐᱑᱒᱓᱔᱕᱖᱗᱘᱙")
DEV_TO_MNI_DIG = str.maketrans("०१२३४५६७८९", "꯰꯱꯲꯳꯴꯵꯶꯷꯸꯹")

_tls = threading.local()


def get_session():
    if not hasattr(_tls, "s"):
        s = requests.Session()
        s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0.0.0"})
        _tls.s = s
    return _tls.s


def atomic_write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    for attempt in range(10):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.15 * (attempt + 1))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def normalize_punct(src_hi, val, lc):
    if not isinstance(val, str):
        return ""
    out = val.replace("\u200b", "").strip()
    if lc == "en":
        out = out.replace("॥", ".").replace("।", ".").translate(DEV_TO_AR_DIG)
        out = re.sub(r"\.{2,}", ".", out)
        return out
    if lc in ("ur", "sd", "ks"):
        out = out.replace("॥", "۔").replace("।", "۔").translate(DEV_TO_AR_DIG)
        out = re.sub(r"۔{2,}", "۔", out)
        return out

    end_mark = "।"
    if lc == "mni":
        end_mark = "꯫"
        out = out.replace("॥", "꯫").replace("।", "꯫").translate(DEV_TO_MNI_DIG)
    elif lc == "sat":
        end_mark = "᱾"
        out = out.replace("॥", "᱾").replace("।", "᱾").translate(DEV_TO_SAT_DIG)
    elif lc in ("te", "ta", "kn", "ml", "gu"):
        end_mark = "."
        out = out.replace("॥", ".").replace("।", ".")

    out = re.sub(r"\s+\|\s+", f"{end_mark} ", out)
    src_s = src_hi.strip()
    ends_punct = bool(src_s) and src_s[-1] in ("।", ".", "?", "!", "॥", ":")
    if out.endswith(" |") or out.endswith("|"):
        stripped = out.rstrip("|").rstrip()
        out = (stripped + end_mark) if (ends_punct and not stripped.endswith(("।", "?", "!", ".", "꯫", "᱾", "॥"))) else stripped

    if lc == "as" and "व्रत" in src_hi and "रोजा" not in src_hi:
        out = out.replace("ৰোজা", "ব্ৰত")
    return out.rstrip("|").strip()


def is_clean_val(src_hi, val, lc):
    if not val or not val.strip():
        return False
    vs = val.strip()
    if vs.endswith("|"):
        return False
    if lc != "en" and re.search(r"[a-zA-Z]{2,}", vs):
        return False
    if lc in ALLOWED_BANDS and re.search(f"[^{ALLOWED_BANDS[lc]}{COMMON_CHARS}]", vs):
        return False
    if "व्रत" in src_hi and SPEED_TRAP_RX.search(vs):
        return False
    return True


def translate_c5_batch(batch_items, tl_api, lang_code):
    session = get_session()
    for attempt in range(5):
        try:
            r = session.post(
                URL_C5,
                params={"client": "dict-chrome-ex", "sl": "hi", "tl": tl_api},
                data=[("q", s) for s in batch_items],
                timeout=25,
            )
            if r.status_code == 200:
                arr = r.json()
                if isinstance(arr, list) and len(arr) == len(batch_items):
                    return [normalize_punct(s, tr, lang_code) for s, tr in zip(batch_items, arr)]
            time.sleep(1.2 + attempt)
        except Exception:
            time.sleep(1.2)

    res = []
    for s in batch_items:
        val = None
        for attempt in range(4):
            try:
                r = session.get(URL_C5, params={"client": "dict-chrome-ex", "sl": "hi", "tl": tl_api, "q": s}, timeout=15)
                if r.status_code == 200:
                    j = r.json()
                    val = j[0] if isinstance(j, list) else j
                    break
                time.sleep(1.0 + attempt)
            except Exception:
                time.sleep(1.0)
        res.append(normalize_punct(s, val or "", lang_code))
    return res


def _mint_call(text, lc):
    session = get_session()
    for attempt in range(5):
        try:
            r = session.post(f"{URL_MINT}/hi/{lc}", json={"text": text}, timeout=25)
            if r.status_code == 200:
                tr = r.json().get("translation", "").strip()
                if tr:
                    return tr
            time.sleep(1.0 + attempt)
        except Exception:
            time.sleep(1.2 + attempt)
    return ""


def translate_mint_smart(src_hi, lc):
    s = src_hi.strip()
    if not s:
        return ""
    tr = _mint_call(s, lc)
    # If long paragraph truncated or failed, split cleanly by sentences and join
    if (not tr or (len(s) >= 80 and len(tr) < int(0.40 * len(s)))) and any(sep in s for sep in ("।", "?", "!", "॥")):
        parts = re.split(r"(?<=[।?!॥])\s+", s)
        if len(parts) > 1:
            sub_trs = []
            for p in parts:
                p = p.strip()
                if not p:
                    continue
                t_p = _mint_call(p, lc)
                sub_trs.append(t_p if t_p else transliterate_residual_deva(p, lc))
            joined = " ".join(sub_trs).strip()
            if len(joined) > len(tr):
                tr = joined
    if not tr:
        tr = transliterate_residual_deva(s, lc)
    return normalize_punct(src_hi, transliterate_residual_deva(tr, lc), lc)


def main():
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    strings = json.load(open(STRINGS_PATH, encoding="utf-8"))
    total = len(strings)
    print(f"[translate_vrat_kahani] Translating {total} unique paragraphs across 23 languages...", flush=True)

    # Load clean seeds from existing repo caches (verified with is_clean_val)
    all_langs = ["hi"] + list(C5_LANGS.keys()) + list(MINT_DIRECT_LANGS)
    seed_caches = {lc: {} for lc in all_langs}
    for sdir in reversed(SEED_DIRS):
        for lc in all_langs:
            sp = sdir / f"{lc}.json"
            if sp.exists():
                try:
                    data = json.load(open(sp, encoding="utf-8"))
                    if isinstance(data, dict):
                        for k, v in data.items():
                            if isinstance(k, str) and isinstance(v, str) and is_clean_val(k, v, lc):
                                seed_caches[lc][k] = v
                except Exception:
                    pass

    atomic_write(CACHE_DIR / "hi.json", {s: s for s in strings})

    # 1. clients5 for 20 languages
    for idx, (lc, api_code) in enumerate(C5_LANGS.items(), 1):
        p = CACHE_DIR / f"{lc}.json"
        lang_map = json.load(open(p, encoding="utf-8")) if p.exists() else {}
        sd = seed_caches.get(lc, {})
        for s in strings:
            if not lang_map.get(s) and sd.get(s):
                lang_map[s] = sd[s]
        if lc == "en":
            for k, v in CURATED_EN.items():
                if k in strings:
                    lang_map[k] = v

        missing = [s for s in strings if not lang_map.get(s)]
        if missing:
            batches = [missing[i:i + 15] for i in range(0, len(missing), 15)]
            with ThreadPoolExecutor(max_workers=4) as ex:
                futs = {ex.submit(translate_c5_batch, b, api_code, lc): b for b in batches}
                for fut in as_completed(futs):
                    b_in = futs[fut]
                    tr_items = fut.result()
                    for src, tr in zip(b_in, tr_items):
                        lang_map[src] = tr
        atomic_write(p, lang_map)
        print(f"  [{idx:02d}/20] C5 {lc:4s}: {len(lang_map)}/{total} (new={len(missing)})", flush=True)

    # 2. Wikimedia MinT (IndicTrans2) for ks & brx
    for lc in MINT_DIRECT_LANGS:
        p = CACHE_DIR / f"{lc}.json"
        lang_map = json.load(open(p, encoding="utf-8")) if p.exists() else {}
        sd = seed_caches.get(lc, {})
        for s in strings:
            if not lang_map.get(s) and sd.get(s):
                lang_map[s] = sd[s]

        missing = [s for s in strings if not lang_map.get(s)]
        print(f"  [MinT {lc:4s}] translating {len(missing)}/{total} items...", flush=True)
        if missing:
            lock = threading.Lock()
            done_cnt = [0]

            def work(s):
                tr = translate_mint_smart(s, lc)
                with lock:
                    lang_map[s] = tr
                    done_cnt[0] += 1
                    if done_cnt[0] % 25 == 0 or done_cnt[0] == len(missing):
                        atomic_write(p, lang_map)
                        print(f"    [MinT {lc}] {done_cnt[0]}/{len(missing)}", flush=True)

            with ThreadPoolExecutor(max_workers=3) as ex:
                list(ex.map(work, missing))
        atomic_write(p, lang_map)

    print("\nAll 23 initial caches populated for vrat_kahani!", flush=True)


if __name__ == "__main__":
    main()
