"""@alvax.in: how many sarees to reach the height of Mount Everest? vo = spoken Hindi, cap = on-screen Hinglish, same word count. *word* = yellow.
Facts: Everest 8,848.86 m (Nepal + China, Dec 2020); saree length 5.5 m (product page); 8848.86 / 5.5 = 1608.9 -> 1,609; 1,609 days = 4.4 years.
Product: https://alvax.in/product/kanchi-cotton-zari-border-saree (100% cotton, zari border, 5.5 m, 30 photos of different sarees)."""
VOICE, RATE = "hi-IN-SwaraNeural", "+14%"
LINES = [
    ("a", "अगर साड़ियां जोड़ जोड़ कर,", "Agar *SAREES* jod jod kar,"),
    ("b", "माउंट एवरेस्ट जितना ऊंचा पहुंचना हो,", "Mount Everest jitna ooncha pahunchna ho,"),
    ("c", "तो कितनी साड़ियां लगेंगी?", "to kitni sarees lagengi?"),
    ("d", "एक साड़ी होती है, साढ़े पांच मीटर लंबी।", "Ek saree hoti hai, saadhe 5 metre lambi."),
    ("e", "और एवरेस्ट, आठ हज़ार आठ सौ उनचास मीटर ऊंचा!", "Aur Everest, 8 hazaar 8 sau 49 metre ooncha!"),
    ("f", "यानी पूरी, एक हज़ार छह सौ नौ साड़ियां!", "Yaani poori, 1 hazaar 6 sau 9 sarees!"),
    ("g", "रोज़ एक नई पहनो, तो चार साल से ज़्यादा, कोई साड़ी दोबारा नहीं!", "Roz ek nayi pehno, to 4 saal se zyada, koi saree dobara nahi!"),
    ("h", "फिर भी अलमारी खोल कर, हम यही बोलेंगे,", "Phir bhi almari khol kar, hum yahi bolenge,"),
    ("i", "मेरे पास पहनने को कुछ नहीं है!", "mere paas pehenne ko *KUCH* nahi hai!"),
    ("j", "तो पहली साड़ी, यहां से चुनो!", "To pehli saree, yahan se chuno!"),
    ("k", "कांची कॉटन, चमकता ज़री बॉर्डर, और तीस अलग अलग डिज़ाइन।", "Kanchi cotton, chamakta zari border, aur 30 alag alag design."),
    ("l", "शुद्ध सूती, रोज़ भी पहनो, त्योहार में भी।", "Shuddh sooti, roz bhi pehno, tyohaar mein bhi."),
    ("m", "आपकी अलमारी में कितनी हैं? कमेंट में बताओ!", "Aapki almari mein kitni hain? Comment mein batao!"),
    ("n", "और फॉलो करो, एलवैक्स डॉट इन!", "Aur follow karo, Alvax Dot In!"),
]
for _i, _v, _c in LINES:
    assert len(_v.split()) == len(_c.split()), _i
