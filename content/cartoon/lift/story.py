"""Lift reel: spoken Hindi (vo) and on-screen Hinglish (cap), same word count on each line. *word* = yellow."""
VOICE, RATE = "hi-IN-MadhurNeural", "+14%"
LINES = [
    ("a", "अगर लिफ्ट की रस्सी टूट जाए,", "Agar *LIFT* ki rassi toot jaye,"),
    ("b", "और टकराने से ठीक पहले आप उछल जाओ,", "aur takrane se theek pehle aap uchhal jao,"),
    ("c", "तो क्या बच जाओगे?", "to kya bach jaoge?"),
    ("d", "दसवीं मंज़िल से गिरती लिफ्ट की रफ़्तार होगी, करीब पचासी किलोमीटर प्रति घंटा।", "Dasvi manzil se girti lift ki raftaar hogi, kareeb 85 kilometre prati ghanta."),
    ("e", "और आपकी छलांग घटाएगी, सिर्फ़ दस!", "Aur aapki chhalaang ghatayegi, sirf 10!"),
    ("f", "यानी टक्कर फिर भी, पचहत्तर की रफ़्तार से!", "Yaani takkar phir bhi, 75 ki raftaar se!"),
    ("g", "पर डरो मत! लिफ्ट एक नहीं, चार से आठ स्टील की रस्सियों पर लटकती है।", "Par daro mat! Lift ek nahi, 4 se 8 steel ki rassiyon par latakti hai."),
    ("h", "और अकेली एक रस्सी भी, पूरी लिफ्ट को थाम सकती है।", "Aur akeli ek rassi bhi, poori lift ko thaam sakti hai."),
    ("i", "मान लो सारी टूट गईं, तो लिफ्ट के नीचे लगे ब्रेक, पटरी को जकड़ लेते हैं।", "Maan lo saari toot gayi, to lift ke neeche lage BRAKE, patri ko jakad lete hain."),
    ("j", "और लिफ्ट वहीं रुक जाती है!", "Aur lift wahin ruk jaati hai!"),
    ("k", "फिर भी कभी गिरो, तो उछलो मत, पीठ के बल लेट जाओ।", "Phir bhi kabhi giro, to uchhlo mat, peeth ke bal let jao."),
    ("l", "कई एक्सपर्ट कहते हैं, इससे झटका पूरे शरीर में बंट जाता है।", "Kai expert kehte hain, isse jhatka poore shareer mein bant jaata hai."),
    ("m", "और ऐसे ही मज़ेदार फैक्ट्स के लिए, ये बटन दबाओ!", "Aur aise hi mazedaar facts ke liye, ye button dabao!"),
]
for _i, _v, _c in LINES:
    assert len(_v.split()) == len(_c.split()), _i
