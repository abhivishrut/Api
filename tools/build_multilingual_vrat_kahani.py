# -*- coding: utf-8 -*-
"""
Builds unified c:\\Users\\DMT\\Documents\\GitHub\\Api\\vrat_kahani.json:
- Top-level keys are pure selectable Vrat categories matching moral_stories.json
  ("karwa-chauth", "ahoi-ashtami", "panch-mahotsav-diwali", "govardhan-puja",
   "bhaiya-dooj", "satyanarayan-vrat-katha")
- Every category exposes category_image_url, category_title, category_title_english,
  category_title_translations (23 langs), category_title_<code> (23 langs),
  category ritual fields (tithi, significance, pujan_vidhi, ujman_vidhi, aartis, etc. with
  23-language translations), and stories: [...]
- Satyanarayan Vrat Katha (from satyanarayan_vrat_katha.json) is seamlessly added as
  the 6th selectable Vrat category with its 5 selectable chapters (Adhyay 1..5) in stories
  and all 23 languages cleaned & preserved.
"""

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.phonetic_scripts import devanagari_to_hinglish

VK_PATH = ROOT / "vrat_kahani.json"
SK_PATH = ROOT / "satyanarayan_vrat_katha.json"
CACHE_DIR = ROOT / "data" / "vrat_kahani_cache"
RAW_BACKUP_PATH = CACHE_DIR / "raw_vrat_kahani.json"

LANGUAGE_CATALOG = [
    ("hi", "Hindi", "हिन्दी", "hindi"),
    ("en", "English", "English", "english"),
    ("pa", "Punjabi", "ਪੰਜਾਬੀ", "punjabi"),
    ("bn", "Bengali", "বাংলা", "bengali"),
    ("te", "Telugu", "తెలుగు", "telugu"),
    ("mr", "Marathi", "मराठी", "marathi"),
    ("ta", "Tamil", "தமிழ்", "tamil"),
    ("gu", "Gujarati", "ગુજરાતી", "gujarati"),
    ("kn", "Kannada", "ಕನ್ನಡ", "kannada"),
    ("ml", "Malayalam", "മലയാളം", "malayalam"),
    ("or", "Odia", "ଓଡ଼ିଆ", "odia"),
    ("as", "Assamese", "অসমীয়া", "assamese"),
    ("ur", "Urdu", "اردو", "urdu"),
    ("sa", "Sanskrit", "संस्कृतम्", "sanskrit"),
    ("mai", "Maithili", "मैथिली", "maithili"),
    ("ne", "Nepali", "नेपाली", "nepali"),
    ("kok", "Konkani", "कोंकणी", "konkani"),
    ("sd", "Sindhi", "سنڌي", "sindhi"),
    ("doi", "Dogri", "डोगरी", "dogri"),
    ("ks", "Kashmiri", "کٲشُر", "kashmiri"),
    ("mni", "Manipuri", "ꯃꯩꯇꯩꯂꯣꯟ", "manipuri"),
    ("brx", "Bodo", "बर'", "bodo"),
    ("sat", "Santali", "ᱥᱟᱱᱛᱟᱲᱤ", "santali"),
]

SLUG_MAP = {
    "karwa_chauth": "karwa-chauth",
    "ahoi_ashtami": "ahoi-ashtami",
    "panch_mahotsav_diwali": "panch-mahotsav-diwali",
    "govardhan_puja": "govardhan-puja",
    "bhaiya_dooj": "bhaiya-dooj",
}

SATYA_CATEGORY_IMG = "https://raw.githubusercontent.com/abhivishrut/Api/main/img/icons/png_satyanarayan.png"


def atomic_write(path, obj):
    tmp = path.with_suffix(".json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def clean_satya_text(s, code, hi_ref=""):
    if not isinstance(s, str):
        return s
    t = s.replace("\u200b", "").strip()
    if code == "or":
        t = t.replace("ପବିត្រ", "ପବିତ୍ର").replace("ଭଗବାنଙ୍କ", "ଭଗବାନଙ୍କ").replace("ପ୍ରାپତ", "ପ୍ରାପ୍ତ")
    if code == "brx":
        t = t.replace("Harinaam", "हारिनाम").replace("(हारिनाम)", "(हारिनाम)")
    if code == "ks":
        t = t.replace("Harinaam", "ہرینام")
    if code == "sat" and "ᱩᱥᱟᱹᱨᱟ" in t and hi_ref and "व्रत" in hi_ref and not any(w in hi_ref for w in ("जल्द", "शीघ्र", "तुरंत")):
        t = t.replace("ᱩᱥᱟᱹᱨᱟ", "ᱩᱯᱟᱹᱥ")
    return t


def main():
    vk_src = json.load(open(VK_PATH, encoding="utf-8"))
    if "vrats" not in vk_src:
        if RAW_BACKUP_PATH.exists():
            vk_src = json.load(open(RAW_BACKUP_PATH, encoding="utf-8"))
        else:
            raise RuntimeError("Source vrat_kahani.json already converted or missing 'vrats'; restore raw before rebuild if needed.")
    sk_src = json.load(open(SK_PATH, encoding="utf-8"))

    caches = {}
    for code, _, _, _ in LANGUAGE_CATALOG:
        caches[code] = json.load(open(CACHE_DIR / f"{code}.json", encoding="utf-8"))

    def tr(hi_text, code):
        s = (hi_text or "").strip()
        if not s:
            return ""
        val = caches[code].get(s)
        if not val:
            if code == "hi":
                return hi_text
            raise KeyError(f"Missing translation lang={code!r} key={s[:60]!r}")
        return val

    def tr_ml(hi_text, code):
        if not isinstance(hi_text, str):
            return ""
        return "\n".join(tr(ln, code) if ln.strip() else "" for ln in hi_text.split("\n"))

    out_root = {}
    story_counter = 1

    # Helper to attach full moral_stories.json flat + nested story fields cleanly
    def build_story_record(sid_int, story_str_id, image_url, hi_title, hi_syn, hi_content, tr_dict, extra_fields=None):
        rec = {
            "id": sid_int,
            "story_id": story_str_id,
            "image_url": image_url or "",
            "title": hi_title,
            "synopsis": hi_syn,
            "content": hi_content,
            "title_english": tr_dict["en"]["title"],
            "title_hinglish": devanagari_to_hinglish(hi_title),
            "content_english": tr_dict["en"]["content"],
            "content_hinglish": devanagari_to_hinglish(hi_content),
            "translations": tr_dict,
        }
        for code, _, _, full_name in LANGUAGE_CATALOG:
            if code in ("hi", "en"):
                continue
            rec[f"title_{full_name}"] = tr_dict[code]["title"]
            rec[f"content_{full_name}"] = tr_dict[code]["content"]
        if extra_fields:
            rec.update(extra_fields)
        return rec

    # 1. Convert the 5 existing Vrats from vrat_kahani.json
    for vr in vk_src["vrats"]:
        slug = SLUG_MAP[vr["id"]]
        v_name = vr["vrat_name"]
        v_name_en = vr.get("vrat_name_en") or tr(v_name, "en")
        cat_title_tr = {code: (v_name_en if code == "en" else tr(v_name, code)) for code, _, _, _ in LANGUAGE_CATALOG}

        cat_tr = {}
        for code, eng, nat, _ in LANGUAGE_CATALOG:
            cat_tr[code] = {
                "language": eng,
                "native_name": nat,
                "vrat_name": cat_title_tr[code],
                "tithi": tr_ml(vr.get("tithi", ""), code),
                "significance": tr_ml(vr.get("significance", ""), code),
            }

        cat_obj = {
            "id": vr["id"],
            "category_image_url": vr.get("images", {}).get("card_image") or vr.get("images", {}).get("banner_image", ""),
            "category_title": v_name,
            "category_title_english": v_name_en,
            "category_title_translations": cat_title_tr,
        }
        for code, _, _, _ in LANGUAGE_CATALOG:
            cat_obj[f"category_title_{code}"] = cat_title_tr[code]

        cat_obj["tithi"] = vr.get("tithi", "")
        cat_obj["significance"] = vr.get("significance", "")
        cat_obj["images"] = vr.get("images", {})
        cat_obj["translations"] = cat_tr

        # Localize pujan_vidhi
        if "pujan_vidhi" in vr:
            pv = vr["pujan_vidhi"]
            pv_tr = {}
            for code, eng, nat, _ in LANGUAGE_CATALOG:
                pv_tr[code] = {
                    "language": eng,
                    "title": tr_ml(pv.get("title", ""), code),
                    "description": tr_ml(pv.get("description", ""), code),
                    "steps": [tr_ml(s, code) for s in pv.get("steps", [])],
                }
            cat_obj["pujan_vidhi"] = {**pv, "translations": pv_tr}

        # Localize optional ujman_vidhi
        if "ujman_vidhi" in vr:
            uv = vr["ujman_vidhi"]
            uv_tr = {}
            for code, eng, nat, _ in LANGUAGE_CATALOG:
                uv_tr[code] = {
                    "language": eng,
                    "title": tr_ml(uv.get("title", ""), code),
                    "procedure": tr_ml(uv.get("procedure", ""), code),
                }
            cat_obj["ujman_vidhi"] = {**uv, "translations": uv_tr}

        # Localize Diwali-specific sections if present
        if "five_days_festivals" in vr:
            f_list = []
            for d in vr["five_days_festivals"]:
                d_tr = {}
                for code, eng, nat, _ in LANGUAGE_CATALOG:
                    entry = {"language": eng, "name": tr_ml(d.get("name", ""), code), "tithi": tr_ml(d.get("tithi", ""), code), "description": tr_ml(d.get("description", ""), code)}
                    for mk in ("deepdan_mantra", "snan_mantra", "deep_mantra"):
                        if mk in d:
                            entry[mk] = tr_ml(d[mk], code)
                    d_tr[code] = entry
                f_list.append({**d, "translations": d_tr})
            cat_obj["five_days_festivals"] = f_list

        if "pujan_samagri" in vr:
            cat_obj["pujan_samagri"] = vr["pujan_samagri"]
            cat_obj["pujan_samagri_translations"] = {
                code: [tr_ml(item, code) for item in vr["pujan_samagri"]]
                for code, _, _, _ in LANGUAGE_CATALOG
            }

        if "vyapar_and_office_pujan" in vr:
            vp_list = []
            for vp in vr["vyapar_and_office_pujan"]:
                vp_tr = {}
                for code, eng, nat, _ in LANGUAGE_CATALOG:
                    entry = {"language": eng, "title": tr_ml(vp.get("title", ""), code), "vidhi": tr_ml(vp.get("vidhi", ""), code)}
                    for mk in ("mantra", "avahan_mantra", "prarthana_mantra", "pushpanjali_mantra"):
                        if mk in vp:
                            entry[mk] = tr_ml(vp[mk], code)
                    vp_tr[code] = entry
                vp_list.append({**vp, "translations": vp_tr})
            cat_obj["vyapar_and_office_pujan"] = vp_list

        if vr["id"] == "panch_mahotsav_diwali" and "vedic_mantras_and_shanti_path" in vk_src:
            vm_out = {}
            for m_key, m_obj in vk_src["vedic_mantras_and_shanti_path"].items():
                m_tr = {
                    code: {
                        "language": eng,
                        "title": tr_ml(m_obj.get("title", ""), code),
                        "mantra": tr_ml(m_obj.get("mantra", ""), code),
                        "meaning": tr_ml(m_obj.get("meaning", ""), code),
                    }
                    for code, eng, nat, _ in LANGUAGE_CATALOG
                }
                vm_out[m_key] = {**m_obj, "translations": m_tr}
            cat_obj["vedic_mantras_and_shanti_path"] = vm_out

        # Convert stories matching moral_stories.json structure
        stories_out = []
        for idx_s, st in enumerate(vr.get("stories", []), 1):
            st_tr = {}
            for code, eng, nat, full_name in LANGUAGE_CATALOG:
                st_tr[code] = {
                    "language": full_name,
                    "title": tr_ml(st.get("title", ""), code),
                    "synopsis": tr_ml(st.get("synopsis", ""), code),
                    "content": tr_ml(st.get("content", ""), code),
                }
            stories_out.append(
                build_story_record(
                    story_counter,
                    st.get("story_id", f"{vr['id']}_story_{idx_s}"),
                    st.get("image", ""),
                    st.get("title", ""),
                    st.get("synopsis", ""),
                    st.get("content", ""),
                    st_tr,
                    extra_fields={"chapter_number": idx_s},
                )
            )
            story_counter += 1
        cat_obj["stories"] = stories_out

        # Localize aartis
        aartis_out = []
        for aa in vr.get("aartis", []):
            aa_tr = {
                code: {
                    "language": eng,
                    "title": tr_ml(aa.get("title", ""), code),
                    "deity": tr_ml(aa.get("deity", ""), code),
                    "lyrics": tr_ml(aa.get("lyrics", ""), code),
                }
                for code, eng, _, _ in LANGUAGE_CATALOG
            }
            aartis_out.append({**aa, "translations": aa_tr})
        cat_obj["aartis"] = aartis_out

        out_root[slug] = cat_obj

    # 2. Merge Satyanarayan Vrat Katha as the 6th selectable Vrat category ("satyanarayan-vrat-katha")
    satya_slug = "satyanarayan-vrat-katha"
    satya_title_hi = "श्री सत्यनारायण व्रत कथा"
    satya_title_en = "Shri Satyanarayan Vrat Katha"
    satya_tithi_hi = "पूर्णिमा, संक्रान्ति एवं एकादशी (मासिक एवं विशेष अवसर)"
    satya_sig_hi = "श्रद्धा, सत्य, वचनपालन और प्रसाद-सम्मान का संदेश देने वाली श्री सत्यनारायण व्रत-कथा (स्कन्दपुराण, रेवाखण्ड) पाँच अध्यायों में प्रस्तुत है।"

    book_tr = sk_src["book"]["translations"]
    open_tr = sk_src["opening"]["translations"]
    satya_cat_title_tr = {
        code: (satya_title_en if code == "en" else clean_satya_text(book_tr[code]["title_display"], code))
        for code, _, _, _ in LANGUAGE_CATALOG
    }
    satya_cat_tr = {
        code: {
            "language": eng,
            "native_name": nat,
            "vrat_name": satya_cat_title_tr[code],
            "tithi": tr_ml(satya_tithi_hi, code),
            "significance": clean_satya_text(open_tr[code]["intro"], code) if code in open_tr else tr_ml(satya_sig_hi, code),
        }
        for code, eng, nat, _ in LANGUAGE_CATALOG
    }

    satya_stories = []
    for ch in sk_src["chapters"]:
        ch_num = ch["number"]
        hi_ch = ch["translations"]["hi"]
        hi_title = f"{clean_satya_text(hi_ch['heading'], 'hi')} — {clean_satya_text(hi_ch['title'], 'hi')}"
        hi_syn = clean_satya_text(hi_ch["summary"], "hi")
        hi_blocks_txt = "\n\n".join(
            f"**{clean_satya_text(b['translations']['hi']['title'], 'hi')}**\n{clean_satya_text(b['translations']['hi']['text'], 'hi')}"
            for b in ch["content_blocks"]
        )
        hi_closing = clean_satya_text(hi_ch.get("closing", ""), "hi")
        hi_content = f"{hi_blocks_txt}\n\n---\n\n{hi_closing}".strip()

        ch_tr_dict = {}
        for code, _, _, full_name in LANGUAGE_CATALOG:
            tr_c = ch["translations"][code]
            c_title = f"{clean_satya_text(tr_c['heading'], code, hi_ch['heading'])} — {clean_satya_text(tr_c['title'], code, hi_ch['title'])}"
            c_syn = clean_satya_text(tr_c["summary"], code, hi_ch["summary"])
            c_blocks_txt = "\n\n".join(
                f"**{clean_satya_text(b['translations'][code]['title'], code, b['translations']['hi']['title'])}**\n{clean_satya_text(b['translations'][code]['text'], code, b['translations']['hi']['text'])}"
                for b in ch["content_blocks"]
            )
            c_closing = clean_satya_text(tr_c.get("closing", ""), code, hi_ch.get("closing", ""))
            c_content = f"{c_blocks_txt}\n\n---\n\n{c_closing}".strip()
            ch_tr_dict[code] = {
                "language": full_name,
                "title": c_title,
                "synopsis": c_syn,
                "content": c_content,
            }

        cleaned_blocks = []
        for b in ch["content_blocks"]:
            nb_tr = {}
            hi_bt = b["translations"]["hi"]
            for code in [c for c, _, _, _ in LANGUAGE_CATALOG]:
                bt = b["translations"][code]
                nb_tr[code] = {
                    "type_label": clean_satya_text(bt.get("type_label", ""), code),
                    "title": clean_satya_text(bt.get("title", ""), code, hi_bt.get("title", "")),
                    "text": clean_satya_text(bt.get("text", ""), code, hi_bt.get("text", "")),
                }
            cleaned_blocks.append({
                "block_id": b["block_id"],
                "sequence": b["sequence"],
                "type": b["type"],
                "title_hi": b["title_hi"],
                "text": b["text"],
                "translations": nb_tr,
            })

        satya_stories.append(
            build_story_record(
                story_counter,
                ch["id"],
                ch.get("media", {}).get("image_url") or SATYA_CATEGORY_IMG,
                hi_title,
                hi_syn,
                hi_content,
                ch_tr_dict,
                extra_fields={
                    "chapter_number": ch_num,
                    "slug": ch["slug"],
                    "heading_sa": ch["heading_sa"],
                    "characters": ch.get("characters", []),
                    "key_teachings": ch.get("key_teachings", []),
                    "closing": hi_closing,
                    "content_stats": ch.get("content_stats", {}),
                    "content_blocks": cleaned_blocks,
                    "navigation": ch.get("navigation", {}),
                },
            )
        )
        story_counter += 1

    satya_obj = {
        "id": "satyanarayan_vrat_katha",
        "category_image_url": SATYA_CATEGORY_IMG,
        "category_title": satya_title_hi,
        "category_title_english": satya_title_en,
        "category_title_translations": satya_cat_title_tr,
    }
    for code, _, _, _ in LANGUAGE_CATALOG:
        satya_obj[f"category_title_{code}"] = satya_cat_title_tr[code]

    satya_obj["tithi"] = satya_tithi_hi
    satya_obj["significance"] = satya_sig_hi
    satya_obj["images"] = {
        "banner_image": SATYA_CATEGORY_IMG,
        "card_image": SATYA_CATEGORY_IMG,
        "thumbnail": SATYA_CATEGORY_IMG,
    }
    satya_obj["translations"] = satya_cat_tr
    satya_obj["opening"] = sk_src["opening"]
    satya_obj["footer"] = sk_src["footer"]
    satya_obj["source"] = sk_src["source"]
    satya_obj["stories"] = satya_stories

    # Clean \u200b/or/brx inside Satyanarayan opening/footer/source translations too
    for sec in ("opening", "footer", "source"):
        for code in satya_obj[sec].get("translations", {}):
            for k, v in list(satya_obj[sec]["translations"][code].items()):
                if isinstance(v, str):
                    satya_obj[sec]["translations"][code][k] = clean_satya_text(v, code)
                elif isinstance(v, list):
                    satya_obj[sec]["translations"][code][k] = [clean_satya_text(x, code) for x in v]

    out_root[satya_slug] = satya_obj

    atomic_write(VK_PATH, out_root)
    size_kb = os.path.getsize(VK_PATH) / 1024
    print(f"[SUCCESS] Built unified {VK_PATH} ({size_kb:.1f} KB) with {len(out_root)} Vrat categories & {story_counter - 1} selectable stories/chapters x 23 languages!", flush=True)


if __name__ == "__main__":
    main()
