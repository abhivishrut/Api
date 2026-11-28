# Bhagavad Gita Multilingual API Documentation

## Overview
This API provides authentic, structured, and complete access to the **Srimad Bhagavad Gita** (700 verses across 18 chapters) based on the classical Gita Press Sanskrit-Hindi edition, enriched with comprehensive multilingual data, full script transliterations, and optimized 16:9 landscape visual cards.

---

## Supported Languages (27 Total)

### All 22 Scheduled Indian Languages (Eighth Schedule to the Constitution of India):
1. **Sanskrit (संस्कृतम्)** - `sa` (Classical Devanagari)
2. **Hindi (हिन्दी)** - `hi` (Devanagari)
3. **Bengali (বাংলা)** - `bn` (Bengali script)
4. **Telugu (తెలుగు)** - `te` (Telugu script)
5. **Marathi (मराठी)** - `mr` (Devanagari)
6. **Tamil (தமிழ்)** - `ta` (Tamil script)
7. **Gujarati (ગુજરાતી)** - `gu` (Gujarati script)
8. **Kannada (ಕನ್ನಡ)** - `kn` (Kannada script)
9. **Malayalam (മലയാളം)** - `ml` (Malayalam script)
10. **Odia (ଓଡ଼ିଆ)** - `or` (Odia script)
11. **Punjabi (ਪੰਜਾਬੀ)** - `pa` (Gurmukhi script)
12. **Assamese (অসমীয়া)** - `as` (Bengali-Assamese script)
13. **Urdu (اردو)** - `ur` (Perso-Arabic script)
14. **Maithili (मैथिली)** - `mai` (Devanagari script)
15. **Nepali (नेपाली)** - `ne` (Devanagari script)
16. **Konkani (कोंकणी)** - `kok` (Devanagari script)
17. **Sindhi (सिन्धी / سنڌي)** - `sd` (Devanagari / Perso-Arabic)
18. **Dogri (डोगरी)** - `doi` (Devanagari script)
19. **Kashmiri (कॉशुर / كٲشُر)** - `ks` (Devanagari / Perso-Arabic)
20. **Manipuri (মৈতৈলোন্)** - `mni` (Bengali / Meetei Mayek script)
21. **Bodo (बर')** - `brx` (Devanagari script)
22. **Santali (ᱥᱟᱱᱛᱟᱲᱤ)** - `sat` (Ol Chiki script)

### Global & Major International Languages:
23. **English** - `en` (Latin script) - Swami Sivananda translation
24. **Russian (Русский)** - `ru` (Cyrillic script) - Authentic literary Russian translation
25. **Spanish (Español)** - `es` (Latin script)
26. **French (Français)** - `fr` (Latin script)
27. **German (Deutsch)** - `de` (Latin script)

---

## Verse Data Schema

Each shloka object in `bhagavadGita.json` contains:
```json
{
  "shloka_number": 1,
  "verse_id": "1.1",
  "speaker": "धृतराष्ट्र उवाच",
  "speaker_hindi": "धृतराष्ट्र बोले",
  "speaker_translations": {
    "sa": "धृतराष्ट्र उवाच",
    "hi": "धृतराष्ट्र बोले",
    "en": "Dhritarashtra said",
    "ru": "Дхритараштра сказал",
    "bn": "ধৃতরাষ্ট্র বললেন",
    "te": "ధృతరాష్ట్రుడు పలికెను",
    "ta": "திருதராஷ்டிரன் கூறினார்",
    "mr": "धृतराष्ट्र म्हणाले",
    "gu": "ધૃતરાષ્ટ્ર બોલ્યા",
    "kn": "ಧೃತರಾಷ್ಟ್ರನು ನುಡಿದನು",
    "ml": "ധൃതരാഷ്ട്രർ പറഞ്ഞു",
    "or": "ଧୃତରାଷ୍ଟ୍ର କହିଲେ",
    "pa": "ਧ੍ਰਿਤਰਾਸ਼ਟਰ ਬੋਲਿਆ",
    "as": "ধৃতৰাষ্ট্ৰই ক'লে",
    "ur": "دھرتراشٹر نے کہا",
    "mai": "धृतराष्ट्र कहलनि",
    "ne": "धृतराष्ट्रले भने",
    "kok": "धृतराष्ट्रान सांगलें",
    "es": "Dritarashtra dijo",
    "fr": "Dhritarashtra dit",
    "de": "Dhritarashtra sprach"
  },
  "topic": "सैन्य निरीक्षण एवं धृतराष्ट्र का प्रश्न",
  "slok": "धृतराष्ट्र उवाच |\nधर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः |\nमामकाः पाण्डवाश्चैव किमकुर्वत सञ्जय ||१-१||",
  "verse": "धृतराष्ट्र उवाच |\nधर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः |\nमामकाः पाण्डवाश्चैव किमकुर्वत सञ्जय ||१-१||",
  "padachheda": "धर्म-क्षेत्रे कुरु-क्षेत्रे समवेताः युयुत्सवः मामकाः पाण्डवाः च एव किम् अकुर्वत सञ्जय",
  "transliteration": "dhṛtarāṣṭra uvāca |\ndharmakṣetre kurukṣetre samavetā yuyutsavaḥ |\nmāmakāḥ pāṇḍavāścaiva kimakurvata sañjaya ||1-1||",
  "scripts": {
    "bengali": "ধৃতরাষ্ট্র উবাচ |\nধর্মক্ষেত্রে কুরুক্ষেত্রে সমবেতা যুযুত্সবঃ |\nমামকাঃ পাণ্ডবাশ্চৈব কিমকুর্বত সঞ্জয় ||১-১||",
    "gujarati": "ધૃતરાષ્ટ્ર ઉવાચ |\nધર્મક્ષેત્રે કુરુક્ષેત્રે સમવેતા યુયુત્સવઃ |\nમામકાઃ પાણ્ડવાશ્ચૈવ કિમકુર્વત સઞ્જય ||૧-૧||",
    "telugu": "ధృతరాష్ట్ర ఉవాచ |\nధర్మక్షేత్రే కురుక్షేత్రే సమవేతా యుయుత్సవః |\nమామకాః పాణ్డవాశ్చైవ కిమకుర్వత సఞ్జయ ||౧-౧||",
    "kannada": "ಧೃತರಾಷ್ಟ್ರ ಉವಾಚ |\nಧರ್ಮಕ್ಷೇತ್ರೇ ಕುರುಕ್ಷೇತ್ರೇ ಸಮವೇತಾ ಯುಯುತ್ಸವಃ |\nಮಾಮಕಾಃ ಪಾಣ್ಡವಾಶ್ಚೈವ ಕಿಮಕುರ್ವತ ಸಞ್ಜಯ ||೧-೧||",
    "malayalam": "ധൃതരാഷ്ട്ര ഉവാച |\nധര്മക്ഷേത്രേ കുരുക്ഷേത്രേ സമവേതാ യുയുത്സവഃ |\nമാമകാഃ പാണ്ഡവാശ്ചൈവ കിമകുര്വത സഞ്ജയ ||൧-൧||",
    "odia": "ଧୃତରାଷ୍ଟ୍ର ଉଵାଚ |\nଧର୍ମକ୍ଷେତ୍ରେ କୁରୁକ୍ଷେତ୍ରେ ସମଵେତା ଯୁଯୁତ୍ସଵଃ |\nମାମକାଃ ପାଣ୍ଡଵାଶ୍ଚୈଵ କିମକୁର୍ଵତ ସଞ୍ଜଯ ||୧-୧||",
    "gurmukhi": "ਧ੍ਰ਼ਿਤਰਾਸ਼੍ਟ੍ਰ ਉਵਾਚ |\nਧਰ੍ਮਕ੍ਸ਼ੇਤ੍ਰੇ ਕੁਰੁਕ੍ਸ਼ੇਤ੍ਰੇ ਸਮਵੇਤਾ ਯੁਯੁਤ੍ਸਵਃ |\nਮਾਮਕਾਃ ਪਾਣ੍ਡਵਾਸ਼੍ਚੈਵ ਕਿਮਕੁਰ੍ਵਤ ਸਞ੍ਜਯ ||੧-੧||",
    "tamil": "த்ருʼதராஷ்ட்ர உவாச |\nதர்மக்ஷேத்ரே குருக்ஷேத்ரே ஸமவேதா யுயுத்ஸவஃ |\nமாமகாஃ பாண்ட³வாஶ்சைவ கிமகுர்வத ஸஞ்ஜய ||௧-௧||"
  },
  "image_url": "https://abhivishrut.github.io/Api/img/gita/1_1.jpg",
  "image_path": "img/gita/1_1.jpg",
  "hindi_translation": "धृतराष्ट्र बोले—हे संजय! धर्मभूमि कुरुक्षेत्रमें एकत्रित, युद्धकी इच्छावाले मेरे और पाण्डुके पुत्रोंने क्या किया ? ॥ १ ॥",
  "english_translation": "Dhritarashtra said, \"What did my people and the sons of Pandu do when they had assembled together, eager for battle, on the holy plain of Kurukshetra, O Sanjaya?\"",
  "russian_translation": "Дхритараштра спросил: О Санджая, что стали делать мои сыновья и сыновья Панду, когда, горя желанием вступить в бой, собрались в месте паломничества, на поле Курукшетра?",
  "telugu_translation": "ఓ సంజయా! యుద్ధ సన్నద్ధులై ధర్మక్షేత్రమైన కురుక్షేత్రమునకు చేరియున్న నా కుమారులును, పాండవులును ఏమి చేసిరి?"
}
```

---

## Verse-Based Storybook Illustrations (700 Total)
- **Directory**: `img/gita/`
- **File Naming**: `{chapter}_{shloka}.jpg` (e.g., `1_1.jpg` to `18_78.jpg`)
- **Resolution**: 1200 x 675 (16:9 Landscape widescreen)
- **File Size**: Strictly $\le 200$ KB (all images between 98 KB and 189 KB, average ~161.6 KB)
- **Style**: Realistic cartoon / painted storybook illustration style with natural proportions, expressive facial anatomy, cinematic lighting, and rich atmospheric environments.
- **Strict Text-Free Design**: 100% pure visual storytelling without written Sanskrit shlokas, captions, headers, subtitles, numbers, watermarks, or logos. The visual narrative communicates the verse meaning directly through character expressions, action, and setting, allowing application UIs to render text independently.
- **Cinematic Camera Direction**: Diverse camera angles and compositions throughout the collection:
  - *Wide-Angle Environmental*: Vast battlefields, divine celestial realms, panoramic sunrise/twilight landscapes.
  - *Medium Character Interaction*: Dynamic two-shots and dialogues (e.g. Krishna instructing Arjuna, Dhritarashtra & Sanjaya).
  - *Close-Up Emotional*: Expressive facial focus for moments of intense grief, solemnity, awe, and devotion.
  - *Over-the-Shoulder & Side Angle*: Conversational depth and perspective across the chariot and battlefield.
  - *Low-Angle Heroic & Divine*: Upward perspectives capturing the splendor of the cosmic Vishwarupa and triumphant victory.
  - *Dynamic Action & Symbol Detail*: Focused framing on active elements (Panchajanya conch, fallen Gandiva bow, sacred yajna fire, blooming lotus, chariot reins).
