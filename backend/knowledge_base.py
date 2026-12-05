"""
backend/knowledge_base.py
Domain knowledge for the PlantVision multilingual chatbot.

Each intent holds several paraphrases of the same farmer question written in
English, Kannada and Hindi, plus the answer in all three languages. The chatbot
retrieval engine (backend/chatbot.py) vectorises the paraphrases of an intent as
a single document, which is what allows a Kannada question to match a Kannada
answer even though the knowledge base itself is language-agnostic.

Sources for the agronomy content: jasmine cultivation extension material for
Karnataka (jasmine is a commercial flower crop of Mandya and Mysuru districts).
"""

LANGUAGES = ("en", "kn", "hi")

LANGUAGE_NAMES = {
    "en": "English",
    "kn": "ಕನ್ನಡ",
    "hi": "हिन्दी",
}

INTENTS = [
    {
        "id": "rust_treatment",
        "keywords": {
            "en": ["rust", "rust disease", "orange spot", "fungus", "fungal", "brown spot",
                   "mancozeb", "copper", "spray", "fungicide"],
            "kn": ["ಗಂಟೆ", "ಗಂಟು", "ರಸ್ಟ್", "ಶಿಲೀಂಧ್ರ", "ಕಿತ್ತಿ", "ಔಷಧಿ", "ಸಿಂಪಡಣೆ",
                   "ಮ್ಯಾಂಕೋಜೆಬ್", "ಅಂಟು", "ಕಲೆ"],
            "hi": ["रतुआ", "स्याँसी", "फफूंद", "नारंगी", "छिड़काव", "दवा", "मैंकोजेब",
                   "धब्बा", "भूरा"],
        },
        "suggested_page": "/",
        "questions": {
            "en": [
                "How do I treat rust disease on jasmine?",
                "My jasmine leaves have orange rust spots, what should I do?",
                "rust fungus treatment for jasmine plant",
                "brown spots on jasmine leaves and yellowing",
            ],
            "kn": [
                "ಮಲ್ಲಿಗೆ ಹೂವಿನ ಎಲೆಗಳಲ್ಲಿ ಗಂಟೆ ರೋಗ ಹೇಗೆ ಚಿಕಿತ್ಸೆ ಮಾಡುವುದು?",
                "ಎಲೆಗಳ ಮೇಲೆ ಕಿತ್ತಿ ಬಣ್ಣದ ಗಂಟೆ ಕಲೆಗಳಿವೆ, ಏನು ಮಾಡಬೇಕು?",
                "ಮಲ್ಲಿಗೆ ಗಂಟು ರೋಗಕ್ಕೆ ಔಷಧಿ ಏನು?",
                "ಗಂಟೆ ನಂತರ ಎಲೆಗಳನ್ನು ಹೇಗೆ ಉಗುರಬೇಕು?",
                "ಎಲೆಗಳು ಕಂದು ಬಣ್ಣಕ್ಕೆ ತಿರುಗುತ್ತಿವೆ ಏಕೆ?",
            ],
            "hi": [
                "जैस्मिन में रतुआ रोग का उपचार कैसे करें?",
                "पत्तियों पर नारंगी भूरे धब्बे हैं, क्या करूं?",
                "जैस्मिन के पौधे में रतुआ फफूंद का इलाज क्या है?",
                "जैस्मिन की पत्तियां पीली पड़ रही हैं, रतुआ है क्या?",
            ],
        },
        "answers": {
            "en": (
                "Rust (gymnosporangium) shows up as small orange-yellow powdery spots on the "
                "upper surface of leaves. Remove and burn all infected leaves first, then spray "
                "a copper-based fungicide such as Mancozeb 75% WP at 2 g per litre, repeating "
                "after 10-15 days. Avoid overhead watering and improve air movement by thinning "
                "crowded growth. You can upload a photo of the leaf on the Disease Detection page "
                "to confirm the diagnosis before spraying."
            ),
            "kn": (
                "ಗಂಟೆ ರೋಗ ಎಲೆಗಳ ಮೇಲ್ಭಾಗದಲ್ಲಿ ಕಿತ್ತಿ-ಹಳದಿ ಬಣ್ಣದ ಪುಡಿ ಗಂಟುಗಳನ್ನು ಹಾಡುತ್ತದೆ. "
                "ಮೊದಲು ಸೋಂಕಿತ ಎಲೆಗಳನ್ನು ಕಿತ್ತು ಸುಟ್ಟುಹಾಕಿ, ನಂತರ ಮ್ಯಾಂಕೋಜೆಬ್ 75% WP ಲೀಟರಿಗೆ 2 ಗ್ರಾಂ "
                "ದಿನದ ತೋಟದಲ್ಲಿ ಸಿಂಪಡಿಸಿ, 10-15 ದಿನಗಳ ನಂತರ ಮತ್ತೆ ಮಾಡಿ. "
                "ಮೇಲಿನಿಂದಲೇ ನೀರು ಹಾಯಿಸುವುದು ತಪ್ಪಿಸಿ, ಗಾಳಿಯೋಳುವಿಕೆಗೆ ಒಳಗೆ ಬಿಡುಗಡೆ ಮಾಡಿ. "
                "ಸಿಂಪಡಣೆಗೆ ಮೊದಲು ರೋಗ ಖಚಿತಪಡಿಸಲು ರೋಗ ಪತ್ತ ಪುಟದಲ್ಲಿ ಎಲೆಯ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ."
            ),
            "hi": (
                "रतुआ रोग ऊपरी पत्ती सतह पर नारंगी-पीले चूर्ण जैसे धब्बे बनाता है। "
                "पहले सभी संक्रमित पत्तियों को तोड़कर जला दें, फिर मैंकोजेब 75% WP "
                "को 2 ग्राम प्रति लीटर पानी में घोलकर छिड़काव करें और 10-15 दिन बाद दोहराएं। "
                "ऊपर से पानी देने से बचें और पौधों की छँटाई करके हवा का आवागमन बढ़ाएं। "
                "छिड़काव से पहले पत्ती की फोटो रोग पहचान पेज पर अपलोड करके पुष्टि कर लें।"
            ),
        },
    },
    {
        "id": "multiple_disease_treatment",
        "keywords": {
            "en": ["multiple disease", "several disease", "many symptom", "broad spectrum",
                   "several at once", "mixed symptom"],
            "kn": ["ಬಹು ರೋಗ", "ಹಲವು ರೋಗ", "ಅನೇಕ ಲಕ್ಷಣ", "ವಿಭಿನ್ನ ಲಕ್ಷಣ",
                   "ಒಂದೇ ಸಮಯದಲ್ಲಿ", "ಬೆಳೆಯ ರೋಗನಾಶಕ"],
            "hi": ["बहु रोग", "कई बीमारी", "कई लक्षण", "अलग अलग", "एक साथ",
                   "व्यापक"],
        },
        "suggested_page": "/",
        "questions": {
            "en": [
                "My jasmine plant has multiple diseases, what should I do?",
                "leaves show several different symptoms at the same time",
                "multiple disease treatment for jasmine",
                "jasmine leaves have spots, holes and powder together",
            ],
            "kn": [
                "ಮಲ್ಲಿಗೆ ಸಸ್ಯಕ್ಕೆ ಹಲವು ರೋಗಗಳು ಒಂದೇ ಸಮಯದಲ್ಲಿ ಇವೆ, ಏನು ಮಾಡಬೇಕು?",
                "ಒಂದೇ ಸಮಯದಲ್ಲಿ ಹಲವು ವಿಭಿನ್ನ ಲಕ್ಷಣಗಳು ಕಾಣುತ್ತಿವೆ",
                "ಮಲ್ಲಿಗೆ ಬಹು ರೋಗಕ್ಕೆ ಚಿಕಿತ್ಸೆ ಏನು?",
                "ಎಲೆಗಳ ಮೇಲೆ ಕಲೆ, ರಂಧ್ರ ಮತ್ತು ಬಣ್ಣ ಎಲ್ಲಾ ಇವೆ",
            ],
            "hi": [
                "जैस्मिन के पौधे में कई बीमारियां एक साथ हैं, क्या करें?",
                "एक साथ कई अलग-अलग लक्षण दिख रहे हैं",
                "जैस्मिन का बहु रोग उपचार क्या है?",
                "पत्तियों पर धब्बे, छेद और पाउडर सब एक साथ हैं",
            ],
        },
        "answers": {
            "en": (
                "When several symptoms appear together the plant is usually under stress from a "
                "combination of fungal infection, nutrient deficiency and watering problems, so a "
                "single spray will not fix it. Isolate the affected plant, remove diseased leaves, "
                "apply a broad-spectrum fungicide once, and correct the growing conditions: keep "
                "soil moisture between 40-60%, soil pH near 6.5, and water at the base only in the "
                "morning. Upload a leaf photo on the Disease Detection page for a specific opinion."
            ),
            "kn": (
                "ಹಲವು ಲಕ್ಷಣಗಳು ಒಟ್ಟಿಗೆ ಕಾಣಿಸಿದರೆ, ಸಾಮಾನ್ಯವಾಗಿ ಶಿಲೀಂಧ್ರ ಸೋಂಕು, ಪೋಷಕಾಂಶದ "
                "ಕೊರತೆ ಮತ್ತು ನೀರಾವರಿ ಸಮಸ್ಯೆ ಒಟ್ಟಿಗೆ ಕಾರಣವಾಗಿದೆ; ಒಂದೇ ಸಿಂಪಡಣೆಯಿಂದ ಪರಿಹಾರವಾಗುವುದಿಲ್ಲ. "
                "ಬಾಧಿತ ಸಸ್ಯವನ್ನು ಬೇರ್ ಸಸ್ಯಗಳಿಂದ ಪ್ರತ್ಯೇಕಿಸಿ, ರೋಗಪೀಡಿತ ಎಲೆಗಳನ್ನು ತೆಗೆದುಹಾಕಿ "
                "ಮತ್ತು ವ್ಯಾಪ್ತ ಶಿಲೀಂಧ್ರನಾಶಕವನ್ನು ಒಮ್ಮೆ ಸಿಂಪಡಿಸಿ. "
                "ಮಣ್ಣಿನ ತೇವಾಂಶ 40-60%, pH 6.5 ಸುತ್ತಲ ಇರಲಿ ಮತ್ತು ಬೆಳಗಿನ ಜಾವ ಮೂಲಕೆ ಮಾತ್ರ ನೀರು ಹಾಯಿಸಿ."
            ),
            "hi": (
                "कई लक्षण साथ दिखें तो आमतौर पर फफूंद संक्रमण, पोषक तत्वों की कमी और "
                "सिंचाई की समस्या एक साथ मिलकर पौधे को परेशान कर रहे होते हैं, इसलिए एक "
                "छिड़काव से ठीक नहीं होगा। प्रभावित पौधे को अलग करें, बीमार पत्तियां हटाएं "
                "और एक बार व्यापक-स्पेक्ट्रम फफूंदनाशी डालें। "
                "मिट्टी की नमी 40-60% और pH लगभग 6.5 रखें तथा केवल सुबह जड़ में पानी दें।"
            ),
        },
    },
    {
        "id": "disease_prevention",
        "keywords": {
            "en": ["prevent", "prevention", "preventive", "healthy plant", "keep healthy",
                   "avoid disease", "protect from disease", "recur"],
            "kn": ["ತಡೆಗಟ್ಟು", "ತಡೆಗಟ್ಟುವ", "ರೋಗ ತಡೆ", "ಆರೋಗ್ಯಕರ", "ಆರೋಗ್ಯ",
                   "ತಪ್ಪಿಸಿ", "ರಕ್ಷಣೆ", "ಮತ್ತೆ ಬರುತ್ತದೆ"],
            "hi": ["बचाव", "बचें", "रोकथाम", "बचाना", "स्वस्थ", "रक्षा",
                   "दोबारा आता"],
        },
        "suggested_page": "/",
        "questions": {
            "en": [
                "how to prevent disease in jasmine plants",
                "how to keep jasmine plants healthy",
                "prevention tips for fungal disease on jasmine",
                "how do I stop rust from coming back every year",
            ],
            "kn": [
                "ಮಲ್ಲಿಗೆ ಸಸ್ಯಗಳಲ್ಲಿ ರೋಗ ತಡೆಗಟ್ಟುವುದು ಹೇಗೆ?",
                "ಮಲ್ಲಿಗೆ ಸಸ್ಯಗಳನ್ನು ಆರೋಗ್ಯಕರವಾಗಿ ಇಡುವುದು ಹೇಗೆ?",
                "ಶಿಲೀಂಧ್ರ ರೋಗವನ್ನು ತಡೆಗಟ್ಟುವ ಸಲಹೆ ಏನು?",
                "ಗಂಟೆ ರೋಗ ಪ್ರತಿ ವರ್ಷ ಮರುಕಂತೆ ಬರುತ್ತದೆ, ಹೇಗೆ ತಡೆಯುವುದು?",
            ],
            "hi": [
                "जैस्मिन के पौधों में बीमारी से कैसे बचें?",
                "जैस्मिन के पौधे को स्वस्थ कैसे रखें?",
                "फफूंद रोग से बचाव के क्या सुझाव हैं?",
                "रतुआ रोग हर साल दोबारा क्यों आता है, इसे कैसे रोकें?",
            ],
        },
        "answers": {
            "en": (
                "Most jasmine fungal diseases are prevented by growing conditions rather than "
                "chemicals. Space plants at least 90 cm apart so leaves dry quickly, water only at "
                "the base early in the morning, remove fallen leaves from the soil every fortnight, "
                "and keep the canopy open by light pruning after the flowering season. A preventive "
                "Mancozeb spray at 2 g/litre before the monsoon is enough when combined with these "
                "practices. Always start with clean planting material."
            ),
            "kn": (
                "ಮಲ್ಲಿಗೆ‌ನಲ್ಲಿನ ಬಹುತೇಕ ಶಿಲೀಂಧ್ರ ರೋಗಗಳನ್ನು ರಾಸಾಯನಿಕಗಳಿಂದಲ್ಲ, ಬೆಳೆಯುವ "
                "ಪರಿಸರಗಳಿಂದ ತಡೆಗಟ್ಟಬಹುದು. ಸಸ್ಯಗಳಿಗೆ ಕನಿಷ್ಠ 90 ಸೆ.ಮೀ ಅಂತರದಲ್ಲಿ "
                "ನೆಡೆಸಿ, ಎಲೆಗಳು ಬೇಗ ಒಣಗುವಂತೆ ಮಾಡಿ; ಬೆಳಗಿನ ಜಾವ ಮೂಲಕೆ ಮಾತ್ರ ಮೂಲಕ್ಕೆ ನೀರು "
                "ಹಾಯಿಸಿ, ಹದಿನೈದು ಎಲೆಗಳನ್ನು ಸ್ವಚ್ಛಗೊಳಿಸಿ ಮತ್ತು ಹೂ ಬಿಡುವ ಋತುದ ನಂತರ "
                "ಹಗುರ ಕೊಳೆಯುವಿಕೆ ಮಾಡಿ. ಮಾನ್ಸೂನ್ ಮೊದಲು ಮ್ಯಾಂಕೋಜೆಬ್ ಸಿಂಪಡಣೆಯೊಂದಿಗೆ "
                "ಸಾಕಷ್ಟು. ಯಾವಾಗಲೂ ರೋಗಮುಕ್ತ ನೆಡುವ ಸಾಮಗ್ರಿ ಬಳಸಿ."
            ),
            "hi": (
                "जैस्मिन के अधिकतर फफूंद रोग रासायनिक उपचार से नहीं, उचित ज growing "
                "स्थितियों से रोके जा सकते हैं। पौधों के बीच कम से कम 90 सेमी दूरी "
                "रखें ताकि पत्तियां जल्दी सूखें, केवल सुबह जड़ में पानी दें, हर पखवाड़े "
                "गिरे हुए पत्ते हटाएं और फूल आने के बाद हल्की छँटाई करें। मानसून से पहले "
                "मैंकोजेब 2 ग्राम/लीटर का एक बचाव छिड़काव पर्याप्त है।"
            ),
        },
    },
    {
        "id": "soil_ph",
        "keywords": {
            "en": ["soil ph", "ph", "acidic", "alkaline", "acidity", "soil test",
                   "soil testing", "sulphur", "lime"],
            "kn": ["ಮಣ್ಣು", "ಮಣ್ಣಿನ", "ಆಮ್ಲೀಯ", "ಕ್ಷಾರೀಯ", "ಆಮ್ಲೀಯತೆ", "ಪರೀಕ್ಷೆ",
                   "ಸಲ್ಫರ್", "ಸುಣ್ಣ", "ph"],
            "hi": ["मिट्टी", "अम्लीय", "क्षारीय", "अम्लता", "जांच", "परीक्षण",
                   "सल्फर", "चूना", "ph"],
        },
        "suggested_page": "/weather-soil",
        "questions": {
            "en": [
                "what soil pH is best for jasmine?",
                "how do I check the acidity of my garden soil?",
                "soil test needed for jasmine cultivation",
                "my soil is alkaline, can I still grow jasmine?",
            ],
            "kn": [
                "ಮಲ್ಲಿಗೆ‌ಗೆ ಮಣ್ಣಿನ pH ಎಷ್ಟಿರಬೇಕು?",
                "ಮನೆಯ ಮಣ್ಣಿನ ಆಮ್ಲೀಯತೆ ಹೇಗೆ ಪರಿಶೀಲಿಸುವುದು?",
                "ಮಲ್ಲಿಗೆ ಬೆಳೆಗಾಗಿ ಮಣ್ಣಿನ ಪರೀಕ್ಷೆ ಅಗತ್ಯವೇ?",
                "ನನ್ನ ಮಣ್ಣು ಕ್ಷಾರೀಯವಾಗಿದೆ, ಇನ್ನೂ ಮಲ್ಲಿಗೆ ಬೆಳೆಯಬಹುದೇ?",
            ],
            "hi": [
                "जैस्मिन के लिए मिट्टी का pH कितना होना चाहिए?",
                "मेरे बगीचे की मिट्टी की अम्लता कैसे जांचें?",
                "जैस्मिन की खेती के लिए मिट्टी जांच जरूरी है?",
                "मेरी मिट्टी क्षारीय है, क्या फिर भी जैस्मिन उगाऊं सकता हूं?",
            ],
        },
        "answers": {
            "en": (
                "Jasmine grows best in a neutral to slightly acidic soil between pH 6.0 and 7.5, "
                "with 6.5 as the ideal value. Use a soil testing kit or take a sample to your local "
                "agriculture office for a free test. If the pH is above 7.5 apply elemental sulphur "
                "at 100-150 kg per hectare about six weeks before planting, and if it is below 6.0 "
                "apply agricultural lime. Incorporate it evenly and re-test after three months. "
                "Poor pH is one of the most common reasons for low flowering."
            ),
            "kn": (
                "ಮಲ್ಲಿಗೆ ಸಸ್ಯಕ್ಕೆ pH 6.0 ರಿಂದ 7.5 ರ ನಡುವಿನ ಸ್ವಲ್ಪ ಆಮ್ಲೀಯ ಮಣ್ಣು ಬೆಸ್ತು; "
                "ಆದರೆ 6.5 ಅತಿ ಸೂಕ್ತ. ಮಣ್ಣು ಪರೀಕ್ಷಾ ಕಿಟ್ ಬಳಸಿ ಅಥವಾ ಸಾಮೀಪದ ಕೃಷಿ ಕಚೇರಿಗೆ "
                "ಉತ್ತರವನ್ನು ಕೊಡಿಸಿ. pH 7.5 ಕ್ಕಿಂತ ಹೆಚ್ಚಿದರೆ ನೆಡುವ ಆರು ವಾರಗಳ ಮೊದಲು "
                "ಹೆಕ್ಟರಿಗೆ 100-150 ಕೆಜಿ ಸಲ್ಫರ್ ಬೆಳೆಯಿರಿ ಮತ್ತು 6.0 ಕ್ಕಿಂತ ಕಡಿಮೆಯಿದರೆ "
                "ಸುಣ್ಣ ಬಳಸಿ. ಮೂರು ತಿಂಗಳ ನಂತರ ಮತ್ತೆ ಪರೀಕ್ಷೆ ಮಾಡಿ. ಕೆಲವು ಹೂ ಕಡಿಮೆಯಿರುವ "
                "ಸಮಸ್ಯೆಗಳಲ್ಲಿ pH ಸಹ ಮುಖ್ಯ ಕಾರಣ."
            ),
            "hi": (
                "जैस्मिन के लिए pH 6.0 से 7.5 के बीच का उदासीन से हल्का अम्लीय मिट्टी सबसे "
                "उत्तम है, आदर्श मान 6.5 है। मिट्टी परीक्षण किट का उपयोग करें या नमूना "
                "अपने निकटतम कृषि कार्यालय में जांच के लिए दें। pH 7.5 से ऊपर हो तो रोपाई "
                "से छह सप्ताह पहले 100-150 किग्रा/हेक्टेयर सल्फर और 6.0 से नीचे हो तो चूना "
                "डालें। तीन महीने बाद दोबारा जांच करें। कम फूल आने का यह एक बड़ा कारण है।"
            ),
        },
    },
    {
        "id": "fertilizer",
        "keywords": {
            "en": ["fertilizer", "fertiliser", "npk", "19:19:19", "urea", "manure",
                   "compost", "nutrient", "boron", "dosing", "schedule", "yellow",
                   "pale"],
            "kn": ["ಗೊಬ್ಬರ", "npk", "ಯೂರಿಯಾ", "ಕೊಳೆ ಗೊಬ್ಬರ", "ಪೋಷಕ", "ಬೋರಾನ್",
                   "ವೇಳಾಪಟ್ಟಿ", "ಪ್ರಮಾಣ", "ಹಳದಿ", "ತಿಳಿ", "ಪೋಷಕಾಂಶ"],
            "hi": ["खाद", "उर्वरक", "npk", "यूरिया", "गोबर", "पोषक", "बोरोन",
                   "अनुसूची", "मात्रा", "पीले", "हल्के पीले"],
        },
        "suggested_page": "/yield",
        "questions": {
            "en": [
                "which fertilizer is best for jasmine?",
                "how much NPK fertilizer should I use for jasmine?",
                "when should I apply fertilizer to jasmine plants?",
                "jasmine fertilizer schedule and dose",
                "my jasmine leaves are pale yellow, is it a fertilizer problem?",
            ],
            "kn": [
                "ಮಲ್ಲಿಗೆ‌ಗೆ ಯಾವ ಗೊಬ್ಬರ ಬೆಸ್ತು?",
                "ಮಲ್ಲಿಗೆ‌ಗೆ ಎಷ್ಟು NPK ಗೊಬ್ಬರ ಬಳಸಬೇಕು?",
                "ಮಲ್ಲಿಗೆ ಸಸ್ಯಗಳಿಗೆ ಗೊಬ್ಬರ ಯಾವಾಗ ಹಾಕಬೇಕು?",
                "ಮಲ್ಲಿಗೆ ಗೊಬ್ಬರ ವೇಳಾಪಟ್ಟಿ ಮತ್ತು ಪ್ರಮಾಣ",
                "ಎಲೆಗಳು ತಿಳಿ ಹಳದಿಯಾಗಿದೆ, ಗೊಬ್ಬರದ ಸಮಸ್ಯೆಯೇ?",
            ],
            "hi": [
                "जैस्मिन के लिए कौन सा खाद सबसे अच्छा है?",
                "जैस्मिन में कितना NPK खाद डालना चाहिए?",
                "जैस्मिन के पौधों में खाद कब डालें?",
                "जैस्मिन की खाद अनुसूची और मात्रा क्या है?",
                "पत्ते हल्के पीले पड़ रहे हैं, क्या यह खाद की कमी है?",
            ],
        },
        "answers": {
            "en": (
                "Jasmine responds well to balanced NPK. For a mature garden apply 200 g of 19:19:19 "
                "per plant in two splits, once just before the flowering season and once after "
                "harvest, plus 5 kg of well-rotted farmyard manure per plant each year. Add boron "
                "at 1 g per plant if flowers are few and buds drop, since jasmine is boron "
                "sensitive. Never apply fertiliser to dry soil and do not fertilise within two "
                "weeks of a spray. Pale yellow new leaves usually mean nitrogen deficiency."
            ),
            "kn": (
                "ಮಲ್ಲಿಗೆ ಸಮತುಲಿತ NPK ಗೊಬ್ಬರಕ್ಕೆ ಉತ್ತಮ ಪ್ರತಿಕ್ರಿಯೆ ನೀಡುತ್ತದೆ. "
                "ಬಲಿಷ್ಠ ತೋಟಕ್ಕೆ ಪ್ರತಿ ಸಸ್ಯಕ್ಕೆ 200 ಗ್ರಾಂ 19:19:19 ಎರಡು ಕಂತುಗಳಲ್ಲಿ, "
                "ಒಂದು ಹೂ ಬಿಡುವ ಋತುಕ್ಕೆ ಮೊದಲು ಮತ್ತು ಒಂದು ಕೊಯ್ಲು ನಂತರ, "
                "ಜೊತೆಗೆ ವರ್ಷಕ್ಕೊಮ್ಮೆ 5 ಕೆಜಿ ಕೊಳೆ ಗೊಬ್ಬರ ಸೇರಿಸಿ. ಹೂ ಕಡಿಮೆಯಿದ್ದರೆ "
                "ಪ್ರತಿ ಸಸ್ಯಕ್ಕೆ 1 ಗ್ರಾಂ ಬೋರಾನ್ ಸೇರಿಸಿ, ಏಕೆಂದರೆ ಮಲ್ಲಿಗೆ ಬೋರಾನ್‌ಗೆ "
                "ಹೆಚ್ಚು ಸಂವೇದನಶೀಲ. ಒಣ ಮಣ್ಣಿಗೆ ಗೊಬ್ಬರ ಹಾಕಬೇಡಿ ಮತ್ತು ಸಿಂಪಡಣೆಯ "
                "ಎರಡು ವಾರಗಳ ಒಳಗೆ ಗೊಬ್ಬರ ಬೇಡಿ."
            ),
            "hi": (
                "जैस्मिन संतुलित NPK खाद का अच्छा प्रतिक्रिया देता है। परिपक्व बगीचे में "
                "प्रति पौधा 200 ग्राम 19:19:19 दो बार में दें, एक बार फूल अवस्था से पहले "
                "और एक बार कटाई के बाद, साथ में प्रति पौधा 5 किग्रा सड़ी गोबर खाद "
                "सालाना दें। फूल कम या कली गिरने पर प्रति पौधा 1 ग्राम बोरोन दें, "
                "क्योंकि जैस्मिन बोरोन के प्रति संवेदनशील है। सूखी मिट्टी में खाद न डालें "
                "और छिड़काव के दो सप्ताह के भीतर खाद न दें।"
            ),
        },
    },
    {
        "id": "watering",
        "keywords": {
            "en": ["water", "watering", "irrigate", "irrigation", "moisture", "drought",
                   "overwatering", "too much water", "yellow", "dry soil"],
            "kn": ["ನೀರು", "ನೀರಿನ", "ಸಿಂಚನೆ", "ತೇವಾಂಶ", "ಹಾಕಬೇಕು", "ಹೆಚ್ಚು ನೀರು",
                   "ಒಣ", "ಹಳದಿ"],
            "hi": ["पानी", "सिंचाई", "नमी", "पानी देना", "सूखा", "ज्यादा पानी",
                   "पीले", "सिंचित"],
        },
        "suggested_page": "/weather-soil",
        "questions": {
            "en": [
                "how often should I water jasmine plants?",
                "jasmine watering schedule in summer and monsoon",
                "my jasmine leaves are turning yellow, is watering the problem?",
                "overwatering jasmine plants, signs and fixes",
            ],
            "kn": [
                "ಮಲ್ಲಿಗೆ ಸಸ್ಯಗಳಿಗೆ ಎಷ್ಟು ಬಾರಿ ನೀರು ಹಾಕಬೇಕು?",
                "ಬೇಸಿಗಿನಲ್ಲಿ ಮತ್ತು ಮಾನ್ಸೂನ್‌ನಲ್ಲಿ ಮಲ್ಲಿಗೆ ನೀರಿನ ವೇಳಾಪಟ್ಟಿ",
                "ಎಲೆಗಳು ಹಳದಿಯಾಗುತ್ತಿವೆ, ನೀರಿನ ಸಮಸ್ಯೆಯೇ?",
                "ಮಲ್ಲಿಗೆ‌ಗೆ ಹೆಚ್ಚು ನೀರು ಹಾಯಿಸಿದರೆ ಏನಾಗುತ್ತದೆ?",
            ],
            "hi": [
                "जैस्मिन के पौधों में कितनी बार पानी देना चाहिए?",
                "गर्मी और मानसून में जैस्मिन की सिंचाई का शेड्यूल",
                "जैस्मिन के पत्ते पीले हो रहे हैं, क्या यह पानी की कमी है?",
                "जैस्मिन में ज्यादा पानी देने के लक्षण और उपाय",
            ],
        },
        "answers": {
            "en": (
                "Water jasmine deeply two to three times a week in summer and about once a week in "
                "winter, but always check the soil first: dig 5 cm and water only if it feels dry. "
                "Soil moisture should stay between 40 and 60 percent. Yellowing lower leaves with "
                "soft, dark soil means too much water, whereas yellowing with dry, hard soil and "
                "wilting means too little. Water at the base in the early morning and never let "
                "water sit on the leaves overnight."
            ),
            "kn": (
                "ಬೇಸಿಗಿನಲ್ಲಿ ಮಲ್ಲಿಗೆ‌ಗೆ ವಾರಕ್ಕೆ ಎರಡರಿಂದ ಮೂರು ಬಾರಿ ಆಳವಾಗಿ ನೀರು ಹಾಯಿಸಿ ಮತ್ತು "
                "ಚಳಿಗಾಲದಲ್ಲಿ ವಾರಕ್ಕೆ ಒಮ್ಮೆ. ಆದರೆ ಮೊದಲು ಮಣ್ಣು ಪರಿಶೀಲಿಸಿ: 5 ಸೆ.ಮೀ "
                "ಆಳಕ್ಕೆ ಕೊಳೆಯಿದರೆ ಮಾತ್ರ ನೀರು ಹಾಯಿಸಿ. ಮಣ್ಣಿನ ತೇವಾಂಶ 40-60% "
                "ಇರಬೇಕು. ಕೆಳಗಿನ ಎಲೆಗಳು ಹಳದಿಯಾಗಿ ಮಣ್ಣು ಒದ್ದೆಯಾಗಿದ್ದರೆ ನೀರು "
                "ಹೆಚ್ಚು, ಒಣಗಿದ್ದು ಬಾಡಿದರೆ ನೀರು ಕಡಿಮೆ ಎಂದರೆ. ಬೆಳಗಿನ ಜಾವ ಮೂಲಕ್ಕೆ "
                "ಮಾತ್ರ ನೀರು ಹಾಯಿಸಿ, ರಾತ್ರಿ ಎಲೆಗಳ ಮೇಲೆ ನೀರು ನಿಂತುರಿಕೆಯಾಗದೆ."
            ),
            "hi": (
                "गर्मी में जैस्मिन को सप्ताह में दो-तीन बार गहरा पानी दें और सर्दियों में "
                "सप्ताह में एक बार, लेकिन हमेशा पहले मिट्टी जांचें: 5 सेमी खोदकर "
                "सूखी लगे तभी पानी दें। मिट्टी की नमी 40-60% रहनी चाहिए। नीचे के "
                "पत्ते पीले और मिट्टी गीली-नरम हों तो ज्यादा पानी, और मिट्टी सूखी व "
                "पौधा मुरझाया हो तो कम पानी का संकेत है। सुबह जड़ में ही पानी दें और "
                "रातभर पत्तों पर पानी न रुकने दें।"
            ),
        },
    },
    {
        "id": "harvesting",
        "keywords": {
            "en": ["harvest", "harvesting", "pick", "picking", "pluck", "collect",
                   "yield per plant", "grade", "morning", "bud"],
            "kn": ["ಕೊಯ್ಲು", "ಕೊಯ್ಳುವ", "ಕೊಯ್ಳಿ", "ಸಂಗ್ರಹ", "ಇಳುವರಿ", "ಗ್ರೇಡ್",
                   "ಬೆಳಗು", "ಕಮ್ಮಳ"],
            "hi": ["तुड़ाई", "तोड़", "चुनना", "इकट्ठा", "उपज", "ग्रेड",
                   "सुबह", "कली"],
        },
        "suggested_page": "/yield",
        "questions": {
            "en": [
                "how do I harvest jasmine flowers?",
                "when is the best time of day to pick jasmine flowers?",
                "how much jasmine flower yield per plant can I expect?",
                "what are the grades of jasmine flowers?",
            ],
            "kn": [
                "ಮಲ್ಲಿಗೆ ಹೂವನ್ನು ಹೇಗೆ ಕೊಯ್ಳಬೇಕು?",
                "ಮಲ್ಲಿಗೆ ಹೂ ಕೊಯ್ಳುವುದು ದಿನದ ಯಾವ ಸಮಯ ಸೂಕ್ತ?",
                "ಒಂದು ಸಸ್ಯಕ್ಕೆ ಎಷ್ಟು ಮಲ್ಲಿಗೆ ಹೂ ಸಿಗುತ್ತದೆ?",
                "ಮಲ್ಲಿಗೆ ಹೂವಿನ ಗ್ರೇಡ್ ಗಳೇನು?",
            ],
            "hi": [
                "जैस्मिन के फूल की तुड़ाई कैसे करें?",
                "जैस्मिन फूल तोड़ने का दिन में सबसे अच्छा समय कौन सा है?",
                "प्रति पौधा कितने जैस्मिन फूल मिल सकते हैं?",
                "जैस्मिन फूल के ग्रेड क्या होते हैं?",
            ],
        },
        "answers": {
            "en": (
                "Pick jasmine flowers early in the morning between 5 and 8 am, when the buds are "
                "fully open but the oil has not evaporated, because this gives the highest "
                "fragrance oil yield. Pluck only unopened buds and at least two mature leaves "
                "should remain on each branch after picking. Collect in a clean bamboo basket, "
                "never plastic, and keep the material in shade. A well-managed mature plant gives "
                "roughly 150-200 g of flowers per day during peak season. Flowers are graded by "
                "size into three grades, and only grade 1 and 2 are used for essential oil."
            ),
            "kn": (
                "ಮಲ್ಲಿಗೆ ಹೂವನ್ನು ಬೆಳಗಿನ ಜಾವ 5 ರಿಂದ 8 ರ ನಡುವೆ ಕೊಯ್ಳಿ, "
                "ಏಕೆಂದರೆ ಆಗ ಎಣ್ಣೆಯ ಹೆಚ್ಚು ಪರಿಮಾಣ ಸಿಗುತ್ತದೆ. ತೆರೆದಿರುವ ಕಮ್ಮಳಗಳನ್ನು ಮಾತ್ರ "
                "ಕೊಯ್ಳಿ ಮತ್ತು ಪ್ರತಿ ಕೊಂಡು ಕೊಯ್ಳಿದ ನಂತರ ಕನಿಷ್ಠ ಎರಡು ಬಲಿಷ್ಠ ಎಲೆಗಳು "
                "ಉಳಿಯಬೇಕು. ಸ್ವಚ್ಛವಾದ ಭರಂಗಿ ಪೆಟ್ಟಿಯಲ್ಲಿ ಸಂಗ್ರಹಿಸಿ, ಪ್ಲಾಸ್ಟಿಕ್ "
                "ಬೇಡ, ನೆರವನ್ನು ಎಲ್ಲಾವಗೂ ನೆರಳಿನಲ್ಲಿಿಡಿ. ಚೆನ್ನಾಗಿ ನಿರ್ವಹಿಸಿದ ಬಲಿಷ್ಠ "
                "ಸಸ್ಯ ಋತುಮಾನದಲ್ಲಿ ದಿನಕ್ಕೆ ಸುಮಾರು 150-200 ಗ್ರಾಂ ಹೂ ಸಿಗುತ್ತದೆ. "
                "ಹೂಗಳನ್ನು ಗಾತ್ರದ ಪ್ರಕಾರ ಮೂರು ಗ್ರೇಡ್‌ಗಳಾಗಿ ವಿಂಗಡಿಸಲಾಗುತ್ತದೆ."
            ),
            "hi": (
                "जैस्मिन के फूल सुबह 5 से 8 बजे के बीच तोड़ें, जब कली पूरी खुली हो "
                "पर तेल उड़ न चुका हो, क्योंकि इससे सुगंध तेल अधिक मिलता है। केवल बंद "
                "कलियां तोड़ें और हर शाखा पर कम से कम दो पके पत्ते बचे रहें। साफ बांस की "
                "टोकरी में इकट्ठा करें, प्लास्टिक का उपयोग न करें और छाया में रखें। "
                "अच्छी तरह संचालित पके पौधे से मौसम में प्रतिदिन लगभग 150-200 ग्राम फूल "
                "मिलते हैं। फूलों को आकार के अनुसार तीन ग्रेड में बांटा जाता है।"
            ),
        },
    },
    {
        "id": "yield_improvement",
        "keywords": {
            "en": ["more yield", "increase yield", "more flower", "few flower",
                   "not flowering", "boost", "flowering bud", "no flower",
                   "increase production"],
            "kn": ["ಇಳುವರಿ", "ಹೆಚ್ಚಿಸಿ", "ಕಡಿಮೆ ಹೂ", "ಹೂ ಬಿಡುತ್ತಿಲ್ಲ", "ಹೂ ಹೆಚ್ಚು",
                   "ಹೂವಿನ", "ಬೆಳವಣಿಗೆ"],
            "hi": ["पैदावार", "उपज बढ़ा", "कम फूल", "फूल नहीं", "अधिक फूल",
                   "बढ़वार", "कली"],
        },
        "suggested_page": "/yield",
        "questions": {
            "en": [
                "how can I increase jasmine flower yield?",
                "my jasmine gives very few flowers, why?",
                "how to get more flowering buds on jasmine",
                "jasmine plant is healthy but not flowering, what should I do?",
            ],
            "kn": [
                "ಮಲ್ಲಿಗೆ ಇಳುವರಿ ಹೆಚ್ಚಿಸಿ ಹೇಗೆ?",
                "ಮಲ್ಲಿಗೆ‌ಗೆ ತುಂಬಾ ಕಡಿಮೆ ಹೂ ಬಿಡುತ್ತದೆ, ಏಕೆ?",
                "ಮಲ್ಲಿಗೆ ಸಸ್ಯಕ್ಕೆ ಹೆಚ್ಚು ಹೂವಿನ ಕಮ್ಮಳ ಹೇಗೆ ಬೆಳೆಸುವುದು?",
                "ಸಸ್ಯ ಆರೋಗ್ಯಕರವಾಗಿದೆ ಆದರೆ ಹೂ ಬಿಡುತ್ತಿಲ್ಲ, ಏನು ಮಾಡಬೇಕು?",
            ],
            "hi": [
                "जैस्मिन की पैदावार कैसे बढ़ाएं?",
                "जैस्मिन में बहुत कम फूल आ रहे हैं, क्यों?",
                "जैस्मिन में अधिक फूल की कलियां कैसे पाएं?",
                "पौधा स्वस्थ है लेकिन फूल नहीं आ रहे, क्या करें?",
            ],
        },
        "answers": {
            "en": (
                "A healthy jasmine that does not flower is usually short of boron, phosphorus or "
                "pruning. Add boron at 1 g per plant and superphosphate at 200 g per plant before "
                "flowering, and prune the plant after harvest by cutting back one-third of the "
                "previous season's growth, which forces fresh flowering shoots. Full sun of at "
                "least six hours and a soil pH near 6.5 are equally important. Check for thrips "
                "and mites, which damage buds and reduce flowering. Use the Yield Prediction page "
                "to compare the estimate against what you actually harvest."
            ),
            "kn": (
                "ಆರೋಗ್ಯಕರವಾದ ಮಲ್ಲಿಗೆ ಹೂ ಬಿಡದಿರುವುದರೆ ಸಾಮಾನ್ಯವಾಗಿ ಬೋರಾನ್ ಅಥವಾ "
                "ಫಾಸ್ಪರಸ್ ಕಡಿಮೆಯಿದ್ದು ಅಥವಾ ಕೊಳೆಯುವಿಕೆ ಮಾಡಿರದ್ದು. ಹೂ ಬಿಡುವ ಮೊದಲು ಪ್ರತಿ "
                "ಸಸ್ಯಕ್ಕೆ 1 ಗ್ರಾಂ ಬೋರಾನ್ ಮತ್ತು 200 ಗ್ರಾಂ ಸೂಪರ್ ಫಾಸ್ಫೇಟ್ ಸೇರಿಸಿ. "
                "ಕೊಯ್ಲು ನಂತರ ಮೊದಲ ಋತುದ ಬೆಳವಣಿಗೆಯ ಮೂರನೇ ಭಾಗವನ್ನು ಕತ್ತರಿಸಿ, "
                "ಹೀಗೆ ಹೊಸ ಹೂ ಬಿಡುವ ಕೊಂಡು ಉದ್ದೆಯಾಗುತ್ತದೆ. ಕನಿಷ್ಠ ಆರು ಗಂಟೆ "
                "ಪೂರ್ಣ ಬಿಸಿಲು ಮತ್ತು pH 6.5 ಸಹ ಅತ್ಯಂತ ಮುಖ್ಯ. ಕಮ್ಮಳ ಹಾಳು ಮಾಡುವ "
                "ತೆರಿಳೆ ಮತ್ತು ಇರುಳೆಗಳನ್ನೂ ಪರಿಶೀಲಿಸಿ."
            ),
            "hi": (
                "स्वस्थ जैस्मिन का फूल न आना आमतौर पर बोरोन या फॉस्फोरस की कमी या "
                "छँटाई न होने से होता है। फूल अवस्था से पहले प्रति पौधा 1 ग्राम बोरोन और "
                "200 ग्राम सुपरफॉस्फेट दें। कटाई के बाद पिछले मौसम की एक-तिहाई बढ़वार "
                "काट दें, इससे नई फूल वाली शाखाएं निकलती हैं। कम से कम छह घंटे की पूरी "
                "धूप और pH 6.5 भी उतने ही जरूरी हैं। थ्रिप्स और माइट की जांच करें क्योंकि "
                "ये कलियों को क्षति पहुंचाकर फूल घटाते हैं।"
            ),
        },
    },
    {
        "id": "climate",
        "keywords": {
            "en": ["temperature", "weather", "sunlight", "sun", "cold", "heat", "season",
                   "monsoon", "hot", "winter", "summer", "climate"],
            "kn": ["ತಾಪಮಾನ", "ಹವಾಮಾನ", "ಬಿಸಿಲು", "ತಂಪು", "ಬೇಸಿಗಿ", "ಋತು", "ಮಾನ್ಸೂನ್",
                   "ಚಳಿಗಾಲ", "ಉಷ್ಣ"],
            "hi": ["तापमान", "मौसम", "धूप", "ठंड", "गर्मी", "ऋतु", "मानसून",
                   "सर्दी", "जलवायु"],
        },
        "suggested_page": "/weather-soil",
        "questions": {
            "en": [
                "what temperature is best for jasmine growth?",
                "jasmine growing season and monsoon in Karnataka",
                "does jasmine need full sunlight?",
                "can jasmine survive cold weather?",
            ],
            "kn": [
                "ಮಲ್ಲಿಗೆ ಬೆಳವಣಿಗೆಗೆ ಯಾವ ತಾಪಮಾನ ಬೆಸ್ತು?",
                "ಕರ್ನಾಟಕದಲ್ಲಿ ಮಲ್ಲಿಗೆ ಬೆಳೆಗಳ ಋತು ಮತ್ತು ಮಾನ್ಸೂನ್",
                "ಮಲ್ಲಿಗೆ‌ಗೆ ಪೂರ್ಣ ಬಿಸಿಲು ಬೇಕೇ?",
                "ಮಲ್ಲಿಗೆ ತಂಪಾದ ಹವಾಮಾನದಲ್ಲಿ ಬದುಕುತ್ತದೆಯೇ?",
            ],
            "hi": [
                "जैस्मिन की बढ़वार के लिए कौन सा तापमान सही है?",
                "कर्नाटक में जैस्मिन की बढ़वार का मौसम और मानसून",
                "क्या जैस्मिन को पूरी धूप चाहिए?",
                "क्या जैस्मिन ठंडे मौसम में बच सकता है?",
            ],
        },
        "answers": {
            "en": (
                "Jasmine grows best between 25 and 32 degrees Celsius and does not tolerate "
                "temperatures below 5 degrees, so protect young plants with a thatch or "
                "polythene sheet in December and January. In Karnataka the main flowering and "
                "harvesting season runs from August to March, with peak flowering in November and "
                "December. Give at least six hours of direct sunlight daily; plants grown in shade "
                "flower poorly. Humidity above 70 percent combined with rain raises rust risk "
                "sharply, so check the Weather and Soil Advisory page before spraying."
            ),
            "kn": (
                "ಮಲ್ಲಿಗೆ 25 ರಿಂದ 32 ಡಿಗ್ರಿ ಸೆಲ್ಸಿಯಸ್ ನಡುವಿನ ತಾಪಮಾನದಲ್ಲಿ "
                "ಬೆಳೆಯುತ್ತದೆ ಮತ್ತು 5 ಡಿಗ್ರಿಗಿಂತ ಕಡಿಮೆ ತಾಪಮಾನವನ್ನು ತಡೆಕೊಳ್ಳುವುದಿಲ್ಲ; "
                "ಡಿಸೆಂಬರ್-ಜನವರಿಯಲ್ಲಿ ಎಳೆಯ ಚಾಲು ಅಥವಾ ಪೊಲಿಥೀನ್ ಚೀಲದಿಂದ ರಕ್ಷಿಸಿ. "
                "ಕರ್ನಾಟಕದಲ್ಲಿ ಮುಖ್ಯ ಹೂ ಬಿಡುವ ಮತ್ತು ಕೊಯ್ಲು ಋತು ಆಗಸ್ಟರ್‌ನಿಂದ ಮಾರ್ಚ್ "
                "ವರೆಗೆ, ಗರಿಷ್ಠ ಹೂ ನವೆಂಬರ್-ಡಿಸೆಂಬರ್‌ನಲ್ಲಿ. ದಿನಕ್ಕೆ ಕನಿಷ್ಠ ಆರು ಗಂಟೆ "
                "ನೇರ ಬಿಸಿಲು ನೀಡಿ; ನೆರಳಲ್ಲಿ ಬೆಳೆದವು ಕಡಿಮೆ ಹೂ ಬಿಡುತ್ತದೆ. 70% ಮೇಲಿನ "
                "ಆರ್ದ್ರತೆಯೊಂದಿಗೆ ಮಳೆ ಗಂಟೆ ಅಪಾಯ ಹೆಚ್ಚಿಸುತ್ತದೆ."
            ),
            "hi": (
                "जैस्मिन 25 से 32 डिग्री सेंटीग्रेड के बीच सबसे अच्छी बढ़वार करती है और "
                "5 डिग्री से नीचे के तापमान को सहन नहीं करती, इसलिए दिसंबर-जनवरी में "
                "छोटे पौधों को पत्ती या पॉलीथीन से बचाएं। कर्नाटक में फूल और तुड़ाई का "
                "मुख्य मौसम अगस्त से मार्च तक होता है, सर्वाधिक फूल नवंबर-दिसंबर में "
                "आते हैं। रोजाना कम से कम छह घंटे सीधी धूप दें, छाया में उगाए पौधे कम "
                "फूल देते हैं। 70% से अधिक नमी के साथ बारिश होने पर रतुआ का खतरा "
                "तेजी से बढ़ता है।"
            ),
        },
    },
    {
        "id": "pest_control",
        "keywords": {
            "en": ["insect", "insects", "pest", "pests", "whitefly", "mite", "mites",
                   "thrips", "aphid", "mealybug", "bug", "sticky", "honeydew", "neem"],
            "kn": ["ಕೀಟ", "ಕೀಟಗಳು", "ನೊಣೆ", "ಇರುಳೆ", "ತೆರಿಳೆ", "ಹಾಡು", "ಅಂಟು",
                   "ಬೇವಿನ ಎಣ್ಣೆ", "ನಿಯಂತ್ರಣ", "ಕಪ್ಪು"],
            "hi": ["कीड़े", "कीट", "कीटों", "मक्खी", "माइट", "थ्रिप्स", "माहू",
                   "मिली बग", "चिपचिपा", "नियंत्रण", "नीम", "काले कीड़े"],
        },
        "suggested_page": "/",
        "questions": {
            "en": [
                "insects are attacking my jasmine plant, what are they?",
                "how do I control whitefly and mites on jasmine?",
                "jasmine pests and their control measures",
                "small black insects and sticky leaves on jasmine",
            ],
            "kn": [
                "ಮಲ್ಲಿಗೆ ಸಸ್ಯವನ್ನು ಕೀಟ ಹಾಡುತ್ತಿದೆ, ಅವು ಯಾವುವು?",
                "ಮಲ್ಲಿಗೆ‌ನಲ್ಲಿ ಬಿಳಿ ನೊಣೆ ಮತ್ತು ಇರುಳೆ ಹೇಗೆ ನಿಯಂತ್ರಿಸುವುದು?",
                "ಮಲ್ಲಿಗೆ ಕೀಟ ಮತ್ತು ಅವುಗಳ ನಿಯಂತ್ರಣ ಕ್ರಮಗಳು",
                "ಎಲೆಗಳ ಮೇಲೆ ಸಣ್ಣ ಕಪ್ಪು ಕೀಟ ಮತ್ತು ಅಂಟು ಎಲೆಗಳಿವೆ",
            ],
            "hi": [
                "जैस्मिन के पौधे पर कीड़े लग रहे हैं, ये कौन से हैं?",
                "जैस्मिन पर सफेद मक्खी और माइट का नियंत्रण कैसे करें?",
                "जैस्मिन के कीट और उनके नियंत्रण के उपाय",
                "पत्तों पर छोटे काले कीड़े और चिपचिपे दाग दिख रहे हैं",
            ],
        },
        "answers": {
            "en": (
                "The most common jasmine pests are the whitefly, thrips, red spider mite and "
                "mealybug. Aphids and whiteflies produce a sticky honeydew that brings black sooty "
                "mould, and mites cause fine yellow stippling on the upper leaf surface. Spray "
                "neem oil emulsion at 5 ml per litre on the underside of the leaves, repeating "
                "every 7 days three times, or use imidacloprid 17.8% SL at 0.3 ml per litre for "
                "heavy infestations. Spray in the evening and never during full sun, because "
                "these sprays scorch leaves in sunlight."
            ),
            "kn": (
                "ಮಲ್ಲಿಗೆ‌ನಲ್ಲಿ ಸಾಮಾನ್ಯವಾಗಿ ಬಿಳಿ ನೊಣೆ, ತೆರಿಳೆ, ಕೆಂಪು ಇರುಳೆ ಮತ್ತು "
                "ಮಿಲಿಬಗ್ಗೆ ಕೀಟಗಳು ಕಾಣುತ್ತಿವೆ. ನೊಣೆ ಮತ್ತು ಬಿಳಿ ನೊಣೆ ಅಂಟು "
                "ರಸ ಬಿಡುವುದರಿಂದ ಕಪ್ಪು ಬಣ್ಣದ ಶಿಲೀಂಧ್ರ ಬರುತ್ತದೆ. ಎಲೆಗಳ ಕೆಳಭಾಗಕ್ಕೆ "
                "ಬೇವಿನ ಎಣ್ಣೆ 5 ಮಿ.ಲೀ ಪ್ರತಿ ಲೀಟರಿಗೆ ಸಿಂಪಡಿಸಿ, 7 ದಿನಗಳ ಅಂತರದಲ್ಲಿ "
                "ಮೂರು ಬಾರಿ ಪುನರಾವರ್ತಿಸಿ; ತೀವ್ರ ಉದ್ಧರಣಿಗೆ ಇಮಿಡಾಕ್ಲೋಪ್ರಿಡ್ 17.8% SL "
                "0.3 ಮಿ.ಲೀ ಪ್ರತಿ ಲೀಟರಿಗೆ ಬಳಸಿ. ಸಂಜೆ ಸಮಯದಲ್ಲಿ ಮಾತ್ರ ಸಿಂಪಡಿಸಿ, "
                "ಬಿಸಿಲಿನಲ್ಲಿ ಎಲೆಗಳು ಸುಡುಗದೆ."
            ),
            "hi": (
                "जैस्मिन के सबसे आम कीट सफेद मक्खी, थ्रिप्स, लाल माइट और मिली बग हैं। "
                "माहू और सफेद मक्खी चिपचिपा मधुस्राव देती हैं जिससे काला पपनी धब्बा लगता "
                "है, और माइट ऊपरी सतह पर पीले बारीक धब्बे बनाते हैं। पत्तियों की निचली "
                "सतह पर नीम तेल 5 मिली प्रति लीटर छिड़काव करें और सात दिन के अंतराल "
                "तीन बार दोहराएं, या अधिक संक्रमण में इमिडाक्लोप्रिड 17.8% SL 0.3 मिली "
                "प्रति लीटर लें। केवल शाम को छिड़कें, धूप में नहीं।"
            ),
        },
    },
    {
        "id": "pruning",
        "keywords": {
            "en": ["prune", "pruning", "trim", "trimming", "cutting", "trellis", "support",
                   "bushy", "tangled", "train", "training", "cut back"],
            "kn": ["ಕೊಳೆ", "ಕೊಳೆಯುವಿಕೆ", "ಕತ್ತರಿಸ", "ತೆರೆ", "ಆಸರಿ", "ಅಂಬಿ", "ದಟ್ಟ",
                   "ಉಲ್ಲಂಭ", "ಬೆಳೆಸುವ", "ಹೊಸ ಕೊಂಡು"],
            "hi": ["छँटाई", "छँट", "काटना", "कटाई", "ट्रेलिस", "सहारा", "घना",
                   "उलझा", "चढ़ाना", "प्रशिक्षण"],
        },
        "suggested_page": "/yield",
        "questions": {
            "en": [
                "when and how should I prune jasmine plants?",
                "how do I train jasmine on a trellis or support?",
                "my jasmine has become too bushy and tangled, what should I do?",
            ],
            "kn": [
                "ಮಲ್ಲಿಗೆ ಸಸ್ಯಗಳನ್ನು ಯಾವಾಗ ಮತ್ತು ಹೇಗೆ ಕೊಳೆಯಬೇಕು?",
                "ಮಲ್ಲಿಗೆ ಅಂಬಿಯಂತಹ ಆಸರಿಗೆ ಹೇಗೆ ಬೆಳೆಸುವುದು?",
                "ನನ್ನ ಮಲ್ಲಿಗೆ ತುಂಬಾ ದಟ್ಟವಾಗಿ ಬಳೆದಿದೆ, ಏನು ಮಾಡಬೇಕು?",
            ],
            "hi": [
                "जैस्मिन के पौधों की छँटाई कब और कैसे करें?",
                "जैस्मिन को ट्रेलिस या सहारे पर कैसे चढ़ाएं?",
                "मेरा जैस्मिन बहुत घना और उलझ गया है, क्या करें?",
            ],
        },
        "answers": {
            "en": (
                "Prune jasmine immediately after the main harvest, which in Karnataka falls in "
                "February and March. Cut back the previous season's growth by about one third and "
                "remove all dead, yellow and crossing stems, keeping the centre open so light and "
                "air reach the inner branches. Avoid pruning during the flowering and rainy "
                "periods, because fresh cuts at that stage are prone to fungal infection. For "
                "climbing types, tie the main stems to a trellis at 20-25 cm spacing and remove "
                "side shoots that grow away from the support."
            ),
            "kn": (
                "ಮಲ್ಲಿಗೆ ಕೊಯ್ಲಿನ ನಂತರವೇ ಕೊಳೆಯಿರಿ, ಅಂದರೆ ಕರ್ನಾಟಕದಲ್ಲಿ ಫೆಬ್ರವರಿ-"
                "ಮಾರ್ಚ್‌ನಲ್ಲಿ. ಮೊದಲ ಋತುದ ಬೆಳವಣಿಗೆಯ ಸುಮಾರು ಮೂರನೇ ಭಾಗ ಕತ್ತರಿಸಿ, "
                "ಒಣ ಎಲೆ, ಹಳದಿ ಎಲೆ ಮತ್ತು ಒಂದರಿಂದ ಮೇಲೆ ಬರುವ ಕೊಂಡು ತೆಗೆದುಹಾಕಿ, "
                "ಮಧ್ಯಭಾಗ ತೆರೆದಿಡಿ ಹಗಲು ಗಾಳಿ ಒಳಗೆ ಬರುವಂತೆ ಮಾಡಿ. ಹೂ ಬಿಡುವ ಮತ್ತು "
                "ಮಳೆಗಾಲಿನಲ್ಲಿ ಕೊಳೆಯಬೇಡಿ, ಆ ಸಮಯದಲ್ಲಿ ಕತ್ತರಿಸಿದ ಗಾಢಗಳು ಶಿಲೀಂಧ್ರ "
                "ಸೋಂಕಿಗೆ ಒಳಗಾಗುತ್ತವೆ. ಹಿಡಿ ಜಾತಿಗೆ ಮುಖ್ಯ ಕೊಂಡುಗಳನ್ನು 20-25 ಸೆ.ಮೀ "
                "ಅಂತರಕ್ಕೆ ಆಸರಿಗೆ ಬಂಧಿಸಿ."
            ),
            "hi": (
                "जैस्मिन की मुख्य कटाई के तुरंत बाद छँटाई करें, जो कर्नाटक में फरवरी-"
                "मार्च में होती है। पिछले मौसम की बढ़वार का लगभग एक तिहाई काटें और सभी "
                "सूखे, पीले तथा एक-दूसरे को चीरने वाली शाखाएं हटाएं, बीच का हिस्सा "
                "खुला रखें ताकि अंदर तक रोशनी और हवा पहुंचे। फूल अवस्था और बारिश के "
                "समय छँटाई न करें क्योंकि ताजी कटी जगह फफूंद संक्रमण के लिए अनुकूल होती "
                "है। लतादार किस्मों की मुख्य शाखाओं को 20-25 सेमी की दूरी पर सहारे से "
                "बांधें।"
            ),
        },
    },
    {
        "id": "app_usage",
        "keywords": {
            "en": ["app", "application", "software", "how to use", "module", "page",
                   "login", "register", "feature", "website"],
            "kn": ["ಆ್ಯಪ್", "ಆ್ಯಪ", "ಬಳಸುವ", "ಮಾಡ್ಯೂಲ್", "ಪುಟ", "ವ್ಯವಸ್ಥೆ", "ಲಾಗಿನ್"],
            "hi": ["ऐप", "एप", "इस्तेमाल", "मॉड्यूल", "पेज", "सिस्टम", "लॉगिन"],
        },
        "suggested_page": "/",
        "questions": {
            "en": [
                "how do I use this PlantVision app?",
                "how do I check my leaf for disease using this app?",
                "how does the yield prediction work?",
                "can I change my language in this app?",
            ],
            "kn": [
                "ಈ ಮಲ್ಲಿಗೆ ವಿಷನ್ ಆ್ಯಪ್ ಹೇಗೆ ಬಳಸುವುದು?",
                "ಈ ಆ್ಯಪ್ ಬಳಸಿ ನನ್ನ ಎಲೆಯಲ್ಲಿ ರೋಗ ಹೇಗೆ ಪರಿಶೀಲಿಸುವುದು?",
                "ಇಳುವರಿ ನಿರ್ಣಯ ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ?",
                "ಈ ಆ್ಯಪ್‌ನಲ್ಲಿ ಭಾಷೆಯನ್ನು ಬದಲಾಯಿಸಬಹುದೇ?",
            ],
            "hi": [
                "यह जैस्मिन विज़न ऐप कैसे इस्तेमाल करें?",
                "इस ऐप से अपनी पत्ती में बीमारी कैसे जांचें?",
                "उपज का अनुमान कैसे लगाया जाता है?",
                "क्या इस ऐप में भाषा बदल सकते हैं?",
            ],
        },
        "answers": {
            "en": (
                "PlantVision has four modules. Disease Detection takes a photo of a single leaf "
                "and tells you whether it is healthy, rust-affected or affected by multiple "
                "disease, together with a fertilizer recommendation. Weather and Soil Advisory "
                "gives a disease-risk score from your location and soil readings. Yield Prediction "
                "combines disease status with weather and soil values to estimate flower yield per "
                "plant. The Chatbot Assistant answers your questions in English, Kannada or Hindi. "
                "Pick your language from the selector at the top of this chat, and note that the "
                "app also works offline for the rule-based risk score apart from live weather data."
            ),
            "kn": (
                "ಮಲ್ಲಿಗೆ ವಿಷನ್‌ನಲ್ಲಿ ನಾಲ್ಕು ಮಾಡ್ಯೂಲ್ ಇವೆ. ರೋಗ ಪತ್ತ ಎಲ್ಗೆ ಸ್ವಚ್ಛ "
                "ಎಲೆಯ ಫೋಟೋ ತೆಗೆದು ಅದು ಆರೋಗ್ಯಕರ, ಗಂಟೆ ರೋಗಪೀಡಿತ ಅಥವಾ ಬಹು ರೋಗಪೀಡಿತ "
                "ಎಂದು ತೋರಿಸಿ, ಗೊಬ್ಬರ ಸಲಹೆಯೂ ನೀಡುತ್ತದೆ. ಹವಾಮಾನ ಮತ್ತು ಮಣ್ಣಿನ "
                "ಸಲಹೆ ನಿಮ್ಮ ಸ್ಥಳ ಮತ್ತು ಮಣ್ಣಿನ ಮಾಪನಿಂದ ರೋಗ ಅಪಾಯ ಅಂಕವನ್ನು "
                "ಕೊಡುತ್ತದೆ. ಇಳುವರಿ ನಿರ್ಣಯ ರೋಗ ಸ್ಥಿತಿಯನ್ನು ಹವಾಮಾನ ಮತ್ತು ಮಣ್ಣಿನ "
                "ಮಾಪಗಳೊಂದಿಗೆ ಸಂಯೋಜಿಸಿ ಪ್ರತಿ ಸಸ್ಯಕ್ಕೆ ಇಳುವರಿ ಅಂದಾಜು ನೀಡುತ್ತದೆ. "
                "ಚಾಟ್ಬಾಟ್ ಸಹಾಯಕ ನಿಮ್ಮ ಪ್ರಶ್ನೆಗಳಿಗೆ ಇಂಗ್ಲಿಷ್, ಕನ್ನಡ ಅಥವಾ ಹಿಂದಿಯಲ್ಲಿ ಉತ್ತರಿಸುತ್ತದೆ. "
                "ಈ ಚಾಟ್‌ನ ಮೇಲೆ ಇರುವ ಭಾಷೆ ಆಯ್ಕೆಯಿಂದ ನಿಮ್ಮ ಭಾಷೆ ಆರಿಸಿ."
            ),
            "hi": (
                "जैस्मिन विज़न में चार मॉड्यूल हैं। रोग पहचान मॉड्यूल एक साफ पत्ती की "
                "फोटो लेकर बताता है कि वह स्वस्थ है, रतुआ से ग्रस्त है या बहु रोग से "
                "ग्रस्त है, साथ में उर्वरक सुझाव भी देता है। मौसम और मिट्टी सलाहकार "
                "आपके स्थान और मिट्टी की माप से रोग जोखिम अंक देता है। उपज अनुमान मॉड्यूल "
                "रोग की स्थिति को मौसम और मिट्टी के माप के साथ जोड़कर प्रति पौधा उपज का "
                "अनुमान लगाता है। चैटबॉट सहायक आपके प्रश्नों का उत्तर अंग्रेज़ी, कन्नड़ या "
                "हिन्दी में देता है। इस चैट के ऊपर भाषा चयनकर्ता से अपनी भाषा चुनें।"
            ),
        },
    },
]

FALLBACK_ANSWERS = {
    "en": (
        "I could not find an exact answer for that question in my jasmine knowledge base. I can "
        "help with rust and multiple disease treatment, disease prevention, soil pH, fertilizer "
        "and watering, harvesting, yield improvement, climate, pest control, pruning, and how to "
        "use this app. Try rephrasing your question with a few of those keywords."
    ),
    "kn": (
        "ಆ ಪ್ರಶ್ನೆಗೆ ನನ್ನ ಮಲ್ಲಿಗೆ ಜ್ಞಾನವಾರ ದಾಖಲೆಯಲ್ಲಿ ನಿಖರ ಉತ್ತರ ಸಿಗಲಿಲ್ಲ. ಗಂಟೆ ಮತ್ತು ಬಹು "
        "ರೋಗಗಳ ಚಿಕಿತ್ಸೆ, ರೋಗ ತಡೆಗಟ್ಟುವಿಕೆ, ಮಣ್ಣಿನ pH, ಗೊಬ್ಬರ ಮತ್ತು ನೀರು, "
        "ಕೊಯ್ಲು, ಇಳುವರಿ ಸುಧಾರ, ಹವಾಮಾನ, ಕೀಟ ನಿಯಂತ್ರಣ, ಕೊಳೆಯುವಿಕೆ ಮತ್ತು ಈ ಆ್ಯಪ್ "
        "ಬಳಕೆಗೆ ನಾನು ಸಹಾಯ ಮಾಡಬಹುದು. ಆ ಪದಗಳನ್ನು ಬಳಸಿದು ಪ್ರಶ್ನೆಯನ್ನು "
        "ಮರುರಚಿಸಿ ಪ್ರಯತ್ನಿಸಿ."
    ),
    "hi": (
        "इस प्रश्न का सीधा उत्तर मेरी जैस्मिन जानकारी में नहीं मिला। मैं रतुआ और बहु रोग "
        "उपचार, रोग से बचाव, मिट्टी का pH, खाद और सिंचाई, तुड़ाई, उपज में सुधार, "
        "जलवायु, कीट नियंत्रण, छँटाई और इस ऐप का उपयोग जैसे विषयों में मदद कर सकता हूं। "
        "कृपया इन शब्दों का उपयोग करके अपना प्रश्न दोबारा लिखें।"
    ),
}

GREETING_KEYWORDS = {
    "en": ["hello", "hi", "hey", "namaste", "good morning", "good evening", "start"],
    "kn": ["ನಮಸ್ಕಾರ", "ಹಲೋ", "ಶುಭೋದಯ", "ಸುತ್ತೋಸರೆ"],
    "hi": ["नमस्ते", "हैलो", "नमस्कार", "सुप्रभात", "शुभ प्रभात"],
}

GREETING_ANSWERS = {
    "en": (
        "Namaste! I am the PlantVision assistant. Ask me about jasmine diseases, fertilizer, "
        "watering, harvesting, pest control or how to use this app, and I will reply in your "
        "language."
    ),
    "kn": (
        "ನಮಸ್ಕಾರ! ನಾನು ಮಲ್ಲಿಗೆ ವಿಷನ್ ಸಹಾಯಕ. ಮಲ್ಲಿಗೆ ರೋಗಗಳು, ಗೊಬ್ಬರ, ನೀರು, "
        "ಕೊಯ್ಲು, ಕೀಟ ನಿಯಂತ್ರಣ ಅಥವಾ ಈ ಆ್ಯಪ್ ಬಳಕೆ ಬಗ್ಗೆ ಕೇಳಿ, ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲಿಯೇ "
        "ಉತ್ತರಿಸುತ್ತೇನೆ."
    ),
    "hi": (
        "नमस्ते! मैं जैस्मिन विज़न सहायक हूं। जैस्मिन के रोग, खाद, सिंचाई, तुड़ाई, कीट "
        "नियंत्रण या इस ऐप के उपयोग के बारे में पूछिए, मैं आपकी भाषा में ही उत्तर दूंगा।"
    ),
}