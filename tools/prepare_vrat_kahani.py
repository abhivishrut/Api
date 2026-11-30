# -*- coding: utf-8 -*-
"""
Step 1 for unified vrat_kahani.json:
Extracts all unique translatable paragraphs/strings from vrat_kahani.json
plus additional localized category labels/titles for the merged
satyanarayan-vrat-katha section, writing data/vrat_kahani_cache/strings.json.
"""

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VK_PATH = ROOT / "vrat_kahani.json"
CACHE_DIR = ROOT / "data" / "vrat_kahani_cache"
RAW_BACKUP_PATH = CACHE_DIR / "raw_vrat_kahani.json"
STRINGS_PATH = CACHE_DIR / "strings.json"

SATYA_CATEGORY_STRINGS = [
    "श्री सत्यनारायण व्रत कथा",
    "पूर्णिमा, संक्रान्ति एवं एकादशी (मासिक एवं विशेष अवसर)",
    "श्रद्धा, सत्य, वचनपालन और प्रसाद-सम्मान का संदेश देने वाली श्री सत्यनारायण व्रत-कथा (स्कन्दपुराण, रेवाखण्ड) पाँच अध्यायों में प्रस्तुत है।",
    "वैदिक मंत्र एवं शान्ति पाठ",
    "पूजन विधि",
    "उद्यापन विधि",
    "आरती संग्रह",
]


def atomic_write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def extract_all_strings():
    vk = json.load(open(VK_PATH, encoding="utf-8"))
    if "vrats" in vk:
        atomic_write(RAW_BACKUP_PATH, vk)
    elif RAW_BACKUP_PATH.exists():
        vk = json.load(open(RAW_BACKUP_PATH, encoding="utf-8"))
    else:
        raise RuntimeError("vrat_kahani.json does not appear to be in original source format ('vrats' missing)")

    seen = set()
    strings = []

    def add_line(val):
        if isinstance(val, str):
            s = val.strip()
            if s and s not in seen:
                seen.add(s)
                strings.append(s)

    def add_multiline(val):
        if isinstance(val, str):
            for ln in val.split("\n"):
                add_line(ln)

    add_multiline(vk.get("title"))
    add_multiline(vk.get("description"))

    for vr in vk["vrats"]:
        add_multiline(vr.get("vrat_name"))
        add_multiline(vr.get("tithi"))
        add_multiline(vr.get("significance"))

        pv = vr.get("pujan_vidhi", {})
        add_multiline(pv.get("title"))
        add_multiline(pv.get("description"))
        for step in pv.get("steps", []):
            add_multiline(step)

        uv = vr.get("ujman_vidhi", {})
        if uv:
            add_multiline(uv.get("title"))
            add_multiline(uv.get("procedure"))

        for st in vr.get("stories", []):
            add_multiline(st.get("title"))
            add_multiline(st.get("synopsis"))
            add_multiline(st.get("content"))

        for aa in vr.get("aartis", []):
            add_multiline(aa.get("title"))
            add_multiline(aa.get("deity"))
            add_multiline(aa.get("lyrics"))

        for d in vr.get("five_days_festivals", []):
            for k in ("name", "tithi", "description", "deepdan_mantra", "snan_mantra", "deep_mantra"):
                add_multiline(d.get(k))

        for item in vr.get("pujan_samagri", []):
            add_multiline(item)

        for vp in vr.get("vyapar_and_office_pujan", []):
            for k in ("title", "mantra", "avahan_mantra", "prarthana_mantra", "pushpanjali_mantra", "vidhi"):
                add_multiline(vp.get(k))

    vm = vk.get("vedic_mantras_and_shanti_path", {})
    for mobj in vm.values():
        add_multiline(mobj.get("title"))
        add_multiline(mobj.get("mantra"))
        add_multiline(mobj.get("meaning"))

    for s in SATYA_CATEGORY_STRINGS:
        add_line(s)

    return strings


def main():
    strings = extract_all_strings()
    atomic_write(STRINGS_PATH, strings)
    print(f"[prepare_vrat_kahani] Extracted {len(strings)} unique paragraphs/strings to {STRINGS_PATH}", flush=True)


if __name__ == "__main__":
    main()
