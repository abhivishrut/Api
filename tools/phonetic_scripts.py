# -*- coding: utf-8 -*-
"""
Deterministic script & Hinglish helpers for Devanagari text:
- devanagari_to_hinglish(text): readable Romanized Hindi (Hinglish) with schwa cleanup
- transliterate_residual_deva(text, lc): replaces any residual Devanagari spans inside
  a non-Devanagari translation cleanly using sanscript native schemes.
"""

import re
import unicodedata
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate

TARGET_SCHEME_MAP = {
    "pa": sanscript.GURMUKHI,
    "bn": sanscript.BENGALI,
    "as": "assamese",
    "gu": sanscript.GUJARATI,
    "te": sanscript.TELUGU,
    "kn": sanscript.KANNADA,
    "ml": sanscript.MALAYALAM,
    "or": sanscript.ORIYA,
    "ta": sanscript.TAMIL,
    "mni": "manipuri",
    "sat": "ol_chiki",
    "ur": "urdu",
    "sd": "urdu",
    "ks": "urdu",
}

HINGLISH_WORDS = {
    "मैं": "main", "हूं": "hun", "हूँ": "hun", "है": "hai", "हैं": "hain",
    "था": "tha", "थी": "thi", "थे": "the", "थीं": "thin",
    "और": "aur", "तथा": "tatha", "एवं": "evam", "या": "ya", "अथवा": "athava",
    "में": "mein", "पर": "par", "से": "se", "को": "ko", "का": "ka", "की": "ki", "के": "ke",
    "ने": "ne", "ही": "hi", "भी": "bhi", "नहीं": "nahin", "न": "na", "तो": "to",
    "यह": "yah", "वह": "wah", "ये": "ye", "वे": "we", "इस": "is", "उस": "us",
    "एक": "ek", "दो": "do", "तीन": "teen", "चार": "char", "पांच": "panch", "पाँच": "panch",
    "छह": "chhah", "सात": "saat", "आठ": "aath", "नौ": "nau", "दस": "das", "तेरह": "terah",
    "श्री": "shri", "भगवान": "bhagwan", "भगवान्": "bhagwan", "व्रत": "vrat", "कथा": "katha",
    "पूजा": "puja", "पूजन": "pujan", "विधि": "vidhi", "आरती": "aarti", "मन्त्र": "mantra",
    "मंत्र": "mantra", "करवा": "karwa", "चौथ": "chauth", "अहोई": "ahoi", "अष्टमी": "ashtami",
    "दीपावली": "diwali", "गोवर्धन": "govardhan", "भैया": "bhaiya", "दूज": "dooj",
    "सत्यनारायण": "satyanarayan", "लक्ष्मी": "lakshmi", "गणेश": "ganesh", "विष्णु": "vishnu",
    "करें": "karen", "करते": "karte", "करता": "karta", "कहा": "kaha", "बोले": "bole",
    "बोली": "boli", "होगा": "hoga", "हुआ": "hua", "हुई": "hui", "गया": "gaya", "गई": "gai", "गए": "gae",
    "स्वाहा": "swaha", "नमः": "namah", "ॐ": "om", "जय": "jai", "माता": "mata",
}

_DEVA_TOK_RX = re.compile(r"([\u0900-\u097f]+)")
_AR_COMB_RX = re.compile(r"[\u064b-\u065f\u0670]")
_DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")


def _norm_dev(s):
    t = s.replace("\u200c", "").replace("\u200d", "")
    t = unicodedata.normalize("NFD", t).replace("\u093c", "")
    return unicodedata.normalize("NFC", t)


def _deva_word_to_hinglish(w):
    if w in HINGLISH_WORDS:
        return HINGLISH_WORDS[w]
    w_n = _norm_dev(w)
    if w_n in HINGLISH_WORDS:
        return HINGLISH_WORDS[w_n]
    raw = transliterate(w_n, sanscript.DEVANAGARI, sanscript.ITRANS)
    # Clean ITRANS conventions into natural Hinglish lowercase
    s = raw.replace("OM", "om").replace("~N", "n").replace("N^i", "n").replace("~n", "n")
    s = s.replace("Ch", "chh").replace("Sh", "sh").replace("shh", "sh")
    s = s.replace("GY", "gy").replace("dny", "gy").replace("x", "ksh")
    s = s.replace("R^i", "ri").replace("RRi", "ri").replace("LLi", "li")
    s = s.replace(".N", "n").replace(".n", "n").replace("M", "n").replace("H", "h")
    s = s.lower()
    s = re.sub(r"aa", "a", s)
    s = re.sub(r"ee", "ee", s)
    s = re.sub(r"uu", "oo", s)
    s = re.sub(r"v([aiueo])", r"v\1", s)
    # Natural Hindi final schwa deletion on multi-syllable words ending in consonant+'a' when source lacked आ
    if not w_n.endswith(("ा", "ो", "ौ", "े", "ै", "ि", "ी", "ु", "ू", "ः", "ं", "ँ", "्य", "्र")):
        if len(s) >= 4 and s.endswith("a") and not s.endswith(("iya", "aya", "wa", "ha")):
            s = s[:-1]
    return s


def devanagari_to_hinglish(text):
    if not isinstance(text, str) or not text:
        return ""
    out = text.translate(_DEV_DIGITS).replace("॥", ".").replace("।", ".")
    out = _DEVA_TOK_RX.sub(lambda m: _deva_word_to_hinglish(m.group(1)), out)
    out = re.sub(r"\.{2,}", ".", out)
    out = re.sub(r"\s+\.", ".", out)
    return out.strip()


def devanagari_span_to_script(span, lc):
    clean = _norm_dev(span)
    scheme = TARGET_SCHEME_MAP.get(lc)
    if not scheme:
        return span
    if lc == "pa":
        s = clean.replace("ॐ", "ੴ").replace("ष", "श").replace("ऋ", "रि").replace("ॠ", "री")
        s = s.replace("ृ", "्रि").replace("ॄ", "्री").replace("ँ", "ं")
        res = transliterate(s, sanscript.DEVANAGARI, sanscript.GURMUKHI).replace("ੴ", "ਓਮ").replace("ऽ", "'")
        return res.replace("॥", "।")
    if lc == "ta":
        res = transliterate(clean.replace("ँ", "ं"), sanscript.DEVANAGARI, sanscript.TAMIL).replace("ऽ", "'")
        return res.replace("॥", ".").replace("।", ".")
    res = transliterate(clean, sanscript.DEVANAGARI, scheme)
    if lc in ("ur", "sd", "ks"):
        res = _AR_COMB_RX.sub("", res).replace("۔", ".").replace("۔۔", ".")
        res = res.replace("॥", "۔").replace("।", "۔")
    elif lc == "mni":
        res = res.replace("॥", "꯫").replace("।", "꯫")
    elif lc == "sat":
        res = res.replace("᱿", "᱾").replace("॥", "᱾").replace("।", "᱾")
    elif lc in ("gu", "te", "kn", "ml"):
        res = res.replace("॥", ".").replace("।", ".")
    return res


def transliterate_residual_deva(text, lc):
    if lc in ("hi", "mr", "sa", "mai", "ne", "kok", "doi", "brx"):
        return text
    if lc == "en":
        return _DEVA_TOK_RX.sub(lambda m: devanagari_to_hinglish(m.group(1)).title(), text)
    return _DEVA_TOK_RX.sub(lambda m: devanagari_span_to_script(m.group(1), lc), text)
